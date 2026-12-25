#!/usr/bin/env bash
# One-time setup (Linux): adds Baobao to your app grid and desktop.
# Run from anywhere:  bash install_linux_launcher.sh
set -e
APP_DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
chmod +x "$APP_DIR/launch_baobao.sh"

ENTRY="$HOME/.local/share/applications/baobao.desktop"
mkdir -p "$(dirname "$ENTRY")"
cat > "$ENTRY" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Baobao the Taskagotchi
Comment=Task app with a bao bun pet
Exec="$APP_DIR/launch_baobao.sh"
Icon=$APP_DIR/assets/aeris_excited.png
Terminal=true
Categories=Utility;
DESKTOP
chmod +x "$ENTRY"
echo "Added to your app grid: press Super and type Baobao."

if [ -d "$HOME/Desktop" ]; then
    cp "$ENTRY" "$HOME/Desktop/baobao.desktop"
    chmod +x "$HOME/Desktop/baobao.desktop"
    gio set "$HOME/Desktop/baobao.desktop" metadata::trusted true 2>/dev/null || true
    echo "Added to your desktop. If it shows a warning, right-click it > Allow Launching."
fi
