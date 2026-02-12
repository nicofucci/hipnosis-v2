#!/bin/bash

# Define variables
SERVICE_NAME="hipnosis.service"
SERVICE_FILE="$(pwd)/$SERVICE_NAME"
SYSTEMD_DIR="$HOME/.config/systemd/user"
TARGET_FILE="$SYSTEMD_DIR/$SERVICE_NAME"

echo "🔧 Installing Hipnosis Autostart Service..."

# Ensure systemd user directory exists
if [ ! -d "$SYSTEMD_DIR" ]; then
    mkdir -p "$SYSTEMD_DIR"
    echo "Created directory: $SYSTEMD_DIR"
fi

# Link or copy the service file
# We use a symlink so updates to the file in the repo are reflected immediately
if [ -L "$TARGET_FILE" ] || [ -f "$TARGET_FILE" ]; then
    rm "$TARGET_FILE"
fi

ln -s "$SERVICE_FILE" "$TARGET_FILE"
echo "Linked service file to: $TARGET_FILE"

# Reload systemd to recognize the new service
systemctl --user daemon-reload
echo "Reloaded systemd user daemon."

# Enable the service
systemctl --user enable $SERVICE_NAME
echo "Enabled $SERVICE_NAME."

# Enable linger so it starts on boot even without login (optional, but good for "system startup")
loginctl enable-linger $USER
echo "Enabled linger for user $USER (starts on boot)."

# Start the service immediately to test
echo "Starting service now..."
systemctl --user start $SERVICE_NAME

# Check status
echo "Checking status..."
sleep 2
systemctl --user status $SERVICE_NAME --no-pager

echo "✅ Hipnosis autostart installation complete."
