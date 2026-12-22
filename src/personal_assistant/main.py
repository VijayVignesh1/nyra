import subprocess
import sys
import time
from pathlib import Path


def get_frontend_dir() -> Path:
    venv_dir = Path(sys.executable).parent.parent

    frontend_path = venv_dir / "frontend_path"

    if not frontend_path.exists():
        raise FileNotFoundError("Frontend configuration not found.")

    return Path(frontend_path.read_text().strip()).resolve()


def main() -> None:
    """Launch the personal assistant application."""

    project_dir = Path(__file__).parent
    frontend_dir = get_frontend_dir()

    processes = []

    try:
        # Start FastAPI backend
        backend = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "chat_api:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
                "--reload",
            ],
            cwd=project_dir,
        )
        processes.append(backend)

        # Start Tauri desktop application
        frontend = subprocess.Popen(
            ["npm", "run", "tauri", "dev"],
            cwd=frontend_dir,
        )
        processes.append(frontend)

        print("FastAPI: http://localhost:8000")
        print("Assistant UI: Desktop Application")

        # Monitor processes
        while True:
            time.sleep(1)

            # If Tauri closes, shut down the backend normally.
            if frontend.poll() is not None:
                print("\nDesktop application closed.")
                break

            # If FastAPI exits unexpectedly, shut down the application.
            if backend.poll() is not None:
                raise RuntimeError(
                    f"FastAPI exited unexpectedly with code {backend.returncode}."
                )

    except KeyboardInterrupt:
        print("\nShutting down personal assistant...")

    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()

        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

        print("Personal assistant shut down successfully.")