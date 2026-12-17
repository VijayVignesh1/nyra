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

        # Start assistant-ui frontend
        frontend = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=frontend_dir,
        )
        processes.append(frontend)

        print("FastAPI: http://localhost:8000")
        print("Assistant UI: http://localhost:3000")

        # Keep the main process alive
        while True:
            for process in processes:
                if process.poll() is not None:
                    raise RuntimeError(
                        f"Process {process.args!r} exited unexpectedly."
                    )

            time.sleep(1)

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
        print("Personal assistant shut down successfully.")