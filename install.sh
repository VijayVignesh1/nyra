#!/usr/bin/env bash

set -e

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"

VENV_DIR="$VIRTUAL_ENV"
PYTHON="$VIRTUAL_ENV/bin/python"

echo "=================================="
echo " Personal Assistant Installation"
echo "=================================="

# Ensure pip is available
echo "Checking pip..."

if ! "$PYTHON" -m pip --version >/dev/null 2>&1; then
    echo "Installing pip..."
    "$PYTHON" -m ensurepip --upgrade
fi

# Upgrade pip
echo "Upgrading pip..."
"$PYTHON" -m pip install --upgrade pip

# Install UV inside virtual environment
echo "Installing UV..."
"$PYTHON" -m pip install uv


# Install Node.js if missing
echo "Checking Node.js..."

echo "Installing nodeenv..."

"$PYTHON" -m pip install nodeenv

NODE_ENV_DIR="$VENV_DIR/node_env"

if [ ! -x "$NODE_ENV_DIR/bin/node" ]; then
    echo "Installing Node.js 22..."

    "$PYTHON" -m nodeenv \
        --node=22.12.0 \
        "$NODE_ENV_DIR"
else
    echo "Node.js environment already exists. Skipping installation."
fi

export PATH="$NODE_ENV_DIR/bin:$PATH"

echo "Node.js: $(node --version)"
echo "npm: $(npm --version)"

# Install frontend dependencies
echo "Installing frontend dependencies..."

FRONTEND_DIR="$PROJECT_ROOT/src/personal_assistant/frontend"

cd "$FRONTEND_DIR"
npm ci --include=dev --include=optional
cd "$PROJECT_ROOT"

# Install Personal Assistant
echo "Installing Personal Assistant..."
"$VENV_DIR/bin/uv" pip install \
    --python "$PYTHON" \
    $PROJECT_ROOT --no-deps

# Set the personal assistant home directory for frontend in the virtual environment
echo "$PROJECT_ROOT/src/personal_assistant/frontend" \
    > "$VENV_DIR/frontend_path"

# Install additional dependencies
echo "Installing additional dependencies..."
"$PYTHON" -m pip install psutil py-cpuinfo pyyaml --no-deps


echo "=================================="
echo " Installation completed!"
echo "=================================="

echo ""
echo "To install Personal Assistant, run:"
echo "personal-assistant-install"

echo ""
echo "To install Personal Assistant in developer mode, run:"
echo "personal-assistant-install --dev"