#!/bin/bash
# Install (or update) the test extension for the current user.
set -e
DEST="$HOME/.local/share/cinnamon/extensions/hover-zoom-extension-test@local"
mkdir -p "$DEST"
cd "$(dirname "$0")"
cp extension.js metadata.json settings-schema.json style_picker.py "$DEST/"
[ -f icon.png ] && cp icon.png "$DEST/"
echo "Installed to $DEST"
echo "Enable it in System Settings > Extensions, or restart Cinnamon (Ctrl+Alt+Esc) if it was already enabled."
