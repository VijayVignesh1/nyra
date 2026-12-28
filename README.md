<p align="center">
  <img src="docs/assets/nyra_logo.jpg" width="50%" alt="Nyra">
</p>

<div align="center">


## Your Personal Brain -  Remember. Connect. Understand. Evolve.

A personal intelligence system that remembers what matters, connects what you know, and helps you think, learn, and do more.

<br/>



![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776AB?style=plastic&logo=python&logoColor=white)
[![codecov](https://codecov.io/github/VijayVignesh1/nyra/graph/badge.svg?token=0O7YQFLO46)](https://codecov.io/github/VijayVignesh1/nyra)
[![Pre-merge checks](https://github.com/VijayVignesh1/nyra/actions/workflows/pre-merge.yml/badge.svg)](https://github.com/VijayVignesh1/nyra/actions/workflows/pre-merge.yml)
![GitHub Stars](https://img.shields.io/github/stars/VijayVignesh1/nyra?style=plastic) </br>
![GitHub Issues](https://img.shields.io/github/issues/VijayVignesh1/nyra?style=plastic)
![Pull Requests](https://img.shields.io/github/issues-pr/VijayVignesh1/nyra?style=plastic)
![GitHub License](https://img.shields.io/github/license/VijayVignesh1/nyra?style=plastic)

</div>

## Table of Contents

- [Preview](#preview)
- [Demo](#1-preview)
- [Prequisites](#prequisites)
- [PreInstallation](#pre-installation)
- [Installation](#installation)
- [Contributing](#contributing)
- [Support](#show-your-support)

## 🎬 Demos

### 1. Preview

![Nyra UI](docs/assets/nyra_screenshot.png)

### 2. Memory Recall
![Memory Recall](docs/assets/nyra_demo_memory_recall.gif)

### 3. Contextual Understanding
![Contextual Understanding](docs/assets/nyra_demo_contextual_understanding.gif)

## ✨ Features

🧠 Persistent Memory — Remembers what matters across sessions, continuously adding new memories, updating existing information, and deleting redundant or outdated memories to keep knowledge accurate, relevant, and up to date.

🔒 Local Execution — Runs locally, keeping your data private, secure, and firmly under your control.

🌐 Real-Time Web Connectivity — Searches the web, retrieves relevant information, and delivers up-to-date answers when you need them.

🧩 Extensible Architecture — Easily integrate new tools and capabilities to expand what your assistant can do.

⚡ Quickfire Setup — Get up and running with automated installation, designed to work across a wide range of hardware configurations.

## Prequisites
- Python 3.11–3.13
- Node.js: 22.x (Auto installed using install.sh)
- npm: 10.8.2 (Auto installed using install.sh)
- Rust + Cargo
- Operating System
  - macOS 14 (Sonoma) or later
  - Linux

## Pre Installation
You need Python 3.11-3.13 and Rust + cargo before moving to the installation section.

### Install Python
Here's an example to install Python 3.11 if it's not available:
```
sudo apt update

sudo apt install -y software-properties-common

# Add deadsnakes repository
sudo add-apt-repository ppa:deadsnakes/ppa

# Update package information
sudo apt update

# Install Python 3.11 pip and virtual env support
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# verify
python3.11 --version
```

### Install Rust + Cargo
#### Linux
```
# Linux Binaries
sudo apt update

sudo apt install \
  libwebkit2gtk-4.1-dev \
  build-essential \
  curl \
  wget \
  file \
  libxdo-dev \
  libssl-dev \
  libayatana-appindicator3-dev \
  librsvg2-dev \
  pkg-config \
  libdbus-1-dev \
  libgtk-3-dev

curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Follow the prompts for installations

# Reload terminal environment
source "$HOME/.cargo/env"

# Verify 
rustc --version
cargo --version
```

#### MacOS
```
# Linux Binaries
brew update

brew install \
  libwebkit2gtk-4.1-dev \
  build-essential \
  curl \
  wget \
  file \
  libxdo-dev \
  libssl-dev \
  libayatana-appindicator3-dev \
  librsvg2-dev \
  pkg-config \
  libdbus-1-dev \
  libgtk-3-dev

curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Follow the prompts for installations

# Reload terminal environment
source "$HOME/.cargo/env"

# Verify 
rustc --version
cargo --version
```


## Installation

The installation is a Three step process:
1. Clone the repo
2. Setup Searcxng
3. Install FastAPI and it's dependencies and start the servers.

### Step 1: Git clone (One time process)
Searcxng is maintained as a submodule. Hence, recursive cloning is required to pull in all the required modules.
```
git clone --recurse-submodules <repository-url>
```

### Step 2: Setup Searcxng (One time process)

#### Install the packages
```
cd services/searcxng

# create virtual environment
python3 -m venv .venv

# install the required packages
cd source
pip install -r requirements.txt

```

#### Create the config file

```
cd services/searcxng/
mkdir -p config

# Create the settings.yml file
touch config/settings.yml

# Create a secret key
python -c "import secrets; print(secrets.token_hex(32))"

```

Add the following lines to the settings.yml file along with the generated secret key
```
use_default_settings: true
server:
  secret_key: <secret-key>
  limiter: false
  image_proxy: true
search:
  formats:
  - html
  - json
```

Add the config file to the env variable and start the server. NOTE: This is only for verifying searcxng, tauri takes care of starting and stopping the server:

```
export SEARXNG_SETTINGS_PATH="$PWD/config/settings.yml"

cd source

python -m searx.webapp
```

Verify it by going to:
```
http://127.0.0.1:8888
```

### Step 3: Setup and start Nyra
```bash

# Create virtual environment
# NOTE: This is different from the venv used for searcxng
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install the cli
./install-dev.sh

# Install the packages
# NOTE: You need to be inside this venv to run this
nyra-install

# Start the assistant
nyra
```

## Contributing

Contributions are welcome! If you'd like to improve the project, fix bugs, or suggest new features, feel free to contribute.

1. **Install in development mode:**
   ```bash
   nyra-install --dev
   ```

2. **Run checks before submitting a PR:**
   ```bash
   uv run --no-sync pytest              # Run test suite
   uv run --no-sync ruff check . --fix  # Lint and auto-fix
   uv run --no-sync mypy src            # Static type checking
   ```

## Show Your Support

If you find this project useful, please consider giving it a star on GitHub. It helps increase the project's visibility and motivates further development.

If you have suggestions, encounter bugs, or want to contribute, feel free to open an issue or submit a pull request.

Thank you for your support!
