import platform
import shutil
import subprocess
import urllib.request

from personal_assistant.logging_config import setup_logger

logger = setup_logger()

def install_ollama() -> bool:
    system = platform.system()

    if system not in ("Darwin", "Linux"):
        raise OSError(f"Unsupported OS: {system}")

    # Check whether Ollama is already installed
    if shutil.which("ollama"):
        logger.info("Ollama is already installed.")
        
        # Start Ollama only if the daemon isn't running
        try:
            subprocess.run(
                ["ollama", "list"],
                capture_output=True,
                check=True,
                timeout=5
            )
            logger.info("Ollama daemon is already running.")
            return True
        except (subprocess.CalledProcessError,
                subprocess.TimeoutExpired,
                OSError):
            logger.info("Starting Ollama daemon...")
            subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            return True

    logger.info("Installing Ollama on %s...", system)

    if system == "Darwin":
        # macOS: Install through Homebrew
        if not shutil.which("brew"):
            raise RuntimeError(
                "Homebrew is not installed. "
                "Install it from https://brew.sh"
            )

        subprocess.run(
            ["brew", "install", "ollama"],
            check=True
        )

        # Start Ollama as a background service
        subprocess.run(
            ["brew", "services", "start", "ollama"],
            check=True
        )

    elif system == "Linux":
        # Linux: Use official Ollama installer
        url = "https://ollama.com/install.sh"

        with urllib.request.urlopen(url) as response:
            install_script = response.read().decode("utf-8")

        subprocess.run(
            ["sh"],
            input=install_script,
            text=True,
            check=True
        )

    if not shutil.which("ollama"):
        raise RuntimeError("Ollama installation failed.")

    logger.info("Ollama installed successfully.")
    return True
