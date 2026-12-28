use std::{
    fs::{self, File, OpenOptions},
    path::PathBuf,
    process::{Child, Command, Stdio},
    thread,
    time::{Duration, Instant},
};
use std::sync::Mutex;
use tauri::Manager;

struct SearxngProcess {
    child: Child,
    pid_file: PathBuf,
}

struct FastApiProcess {
    backend: Child,
    pid_file: PathBuf,
}

struct AppProcesses {
    searxng: Mutex<Option<SearxngProcess>>,
    fastapi: Mutex<Option<FastApiProcess>>,
}

impl Drop for SearxngProcess {
    fn drop(&mut self) {
        println!("Stopping SearxNG (PID: {})...", self.child.id());

        let _ = self.child.kill();
        let _ = self.child.wait();

        let _ = fs::remove_file(&self.pid_file);

        println!("SearxNG stopped.");
    }
}

impl Drop for FastApiProcess {
    fn drop(&mut self) {
        println!("Stopping FastAPI (PID: {})...", self.backend.id());

        let _ = self.backend.kill();
        let _ = self.backend.wait();

        let _ = fs::remove_file(&self.pid_file);

        println!("FastAPI stopped.");
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let app = tauri::Builder::default()
        .setup(|app| {
            if cfg!(debug_assertions) {
                app.handle().plugin(
                    tauri_plugin_log::Builder::default()
                        .level(log::LevelFilter::Info)
                        .build(),
                )?;
            }

            // Start SearxNG
            let searxng = start_searxng()
                .map_err(std::io::Error::other)?;

            // Start FastAPI
            let fastapi = start_fastapi()
                .map_err(std::io::Error::other)?;

            // Register both processes
            app.manage(AppProcesses {
                searxng: Mutex::new(Some(searxng)),
                fastapi: Mutex::new(Some(fastapi)),
            });

            println!("All Nyra services started!");

            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("Error while building Tauri application");

    // Explicit shutdown handler
    app.run(|handle, event| {
        if let tauri::RunEvent::Exit = event {
            println!("Shutting down Nyra services...");

            if let Some(processes) = handle.try_state::<AppProcesses>() {
                // Stop FastAPI
                if let Ok(mut fastapi) = processes.fastapi.lock() {
                    fastapi.take();
                }

                // Stop SearxNG
                if let Ok(mut searxng) = processes.searxng.lock() {
                    searxng.take();
                }
            }

            println!("All Nyra services stopped.");
        }
    });
}

fn find_python(service: &str) -> Result<PathBuf, String> {
    let project_root = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .to_path_buf();

    let venv_path;
    if service == "." {
        venv_path = project_root
        .join(".venv");
    }
    else {
      venv_path = project_root
        .join("services")
        .join(service)
        .join(".venv");
    }


    #[cfg(target_os = "windows")]
    let python = venv_path.join("Scripts").join("python.exe");

    #[cfg(not(target_os = "windows"))]
    let python = venv_path.join("bin").join("python");

    if python.exists() {
        Ok(python)
    } else {
        Err(format!(
            "Python environment not found: {}",
            python.display()
        ))
    }
}

fn stop_existing_searxng(pid_file: &PathBuf) -> Result<(), String> {
    if !pid_file.exists() {
        return Ok(());
    }

    let pid_content = fs::read_to_string(pid_file)
        .map_err(|e| format!("Failed to read PID file: {}", e))?;

    let pid: i32 = match pid_content.trim().parse() {
        Ok(pid) => pid,
        Err(_) => {
            fs::remove_file(pid_file).ok();
            return Ok(());
        }
    };

    // Verify this PID belongs to SearxNG.
    let cmdline = PathBuf::from(format!("/proc/{}/cmdline", pid));

    if !cmdline.exists() {
        fs::remove_file(pid_file).ok();
        return Ok(());
    }

    let command = fs::read(&cmdline)
        .map_err(|e| format!("Failed to inspect process: {}", e))?;

    let command = String::from_utf8_lossy(&command);

    if !command.contains("searx.webapp") {
        println!("PID {} does not belong to SearxNG.", pid);
        fs::remove_file(pid_file).ok();
        return Ok(());
    }

    println!("Stopping existing SearxNG process: {}", pid);

    // Send SIGTERM.
    let result = unsafe {
        libc::kill(pid, libc::SIGTERM)
    };

    if result != 0 {
        fs::remove_file(pid_file).ok();
        return Ok(());
    }

    // Wait up to 5 seconds.
    let start = Instant::now();

    while start.elapsed() < Duration::from_secs(5) {
        if !cmdline.exists() {
            break;
        }

        thread::sleep(Duration::from_millis(200));
    }

    // Remove old PID file.
    fs::remove_file(pid_file).ok();

    Ok(())
}

fn start_searxng() -> Result<SearxngProcess, String> {
    // 1. Find Python interpreter
    let python = find_python("searxng")?;

    // 2. Find project directory
    let project_root = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .to_path_buf();

    // 3. SearxNG source directory
    let searx_dir = project_root
        .join("services")
        .join("searxng")
        .join("source");

    if !searx_dir.exists() {
        return Err(format!(
            "SearxNG source directory not found: {}",
            searx_dir.display()
        ));
    }

    // 4. Create log directory
    let home = std::env::var("HOME")
        .map_err(|_| "HOME environment variable not found")?;

    let data_dir = PathBuf::from(home)
        .join(".local")
        .join("share")
        .join("searxng");

    fs::create_dir_all(&data_dir)
        .map_err(|e| format!("Failed to create log directory: {}", e))?;

    let log_file = data_dir.join("searx.log");
    let pid_file = data_dir.join("searx.pid");

    // 5. Remove previous process if running
    stop_existing_searxng(&pid_file)?;

    // 6. Open log file
    let log = File::create(&log_file)
        .map_err(|e| format!("Failed to open log file: {}", e))?;

    let stderr = log.try_clone()
        .map_err(|e| e.to_string())?;

    let settings_path = project_root
      .join("services")
      .join("searxng")
      .join("config")
      .join("settings.yml")
      .canonicalize()
      .map_err(|e| format!("Failed to resolve settings path: {}", e))?;
        
    println!("Settings path: {}", settings_path.display());

    if !settings_path.exists() {
        return Err(format!(
            "SearxNG settings file not found: {}",
            settings_path.display()
        ));
    }

    // 7. Start SearxNG
    let child = Command::new(&python)
        .arg("-m")
        .arg("searx.webapp")
        .current_dir(&searx_dir)
        .env("SEARXNG_SETTINGS_PATH", settings_path.as_os_str())
        .env("SEARX_DEBUG", "1")
        .stdout(Stdio::from(log))
        .stderr(Stdio::from(stderr))
        .spawn()
        .map_err(|e| format!("Failed to start SearxNG: {}", e))?;



    // 8. Get process ID
    let pid = child.id();

    // 9. Save PID
    fs::write(&pid_file, pid.to_string())
        .map_err(|e| format!("Failed to save PID: {}", e))?;

    println!("SearxNG started!");
    println!("PID: {}", pid);
    println!("Python: {}", python.display());
    println!("Logs: {}", log_file.display());

    Ok(SearxngProcess {
        child,
        pid_file,
    })
}


fn start_fastapi() -> Result<FastApiProcess, String> {
    // 1. Find Python interpreter
    let python = find_python(".")?;

    // 2. Find project directory
    let project_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .ok_or("Cannot find project directory")?
        .parent()
        .ok_or("Cannot find project root")?
        .to_path_buf();

    // 3. Create log directory
    let log_dir = dirs::home_dir()
        .ok_or("Cannot find home directory")?
        .join(".local/share/nyra");

    std::fs::create_dir_all(&log_dir)
        .map_err(|e| format!("Failed to create log directory: {}", e))?;

    // 4. Open log files
    let backend_log = OpenOptions::new()
        .create(true)
        .append(true)
        .open(log_dir.join("backend.log"))
        .map_err(|e| format!("Failed to open backend log: {}", e))?;

    let backend_error_log = OpenOptions::new()
        .create(true)
        .append(true)
        .open(log_dir.join("backend_error.log"))
        .map_err(|e| format!("Failed to open backend error log: {}", e))?;

    // 5. Start FastAPI
    let backend = Command::new(&python)
        .args([
            "-m", "uvicorn",
            "chat_api:app",
            "--host", "127.0.0.1",
            "--port", "8000",
        ])
        .current_dir(&project_dir)
        .stdout(Stdio::from(backend_log))
        .stderr(Stdio::from(backend_error_log))
        .spawn()
        .map_err(|e| format!("Failed to start FastAPI: {}", e))?;

    let pid_file = log_dir.join("fastapi.pid");

    fs::write(&pid_file, backend.id().to_string())
        .map_err(|e| format!("Failed to write PID file: {}", e))?;

    println!("FastAPI started! PID: {}", backend.id());

    Ok(FastApiProcess {
        backend: backend,
        pid_file,
    })
}

#[test]
fn test_all_python_environments() {
    let venvs = [
        "searxng",
        ".",
    ];

    for venv in venvs {
        let python = find_python(venv)
            .unwrap_or_else(|e| panic!("{}: {}", venv, e));

        println!("{}: {}", venv, python.display());

        assert!(python.exists());
    }
}

#[test]
fn test_python_execution() {
    use std::process::Command;
    let venvs = [
        "searxng",
        ".",
    ];
    for venv in venvs {

      let python = find_python(venv).unwrap();

      let output = Command::new(python)
          .arg("--version")
          .output()
          .expect("Failed to execute Python");

      assert!(output.status.success());

      println!(
          "Python version: {}",
          String::from_utf8_lossy(&output.stdout)
      );
    }
}