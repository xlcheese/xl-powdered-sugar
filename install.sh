#!/bin/bash
# Install (or update) xl-Powdered Sugar for the current user.
# Run it from a folder holding the extension's files, or from the repository
# (it then uses xl-powdered-sugar@xlcheese/files/xl-powdered-sugar@xlcheese).
set -e
UUID="xl-powdered-sugar@xlcheese"
DEST="$HOME/.local/share/cinnamon/extensions/$UUID"
SRC="$(cd "$(dirname "$0")" && pwd)"
[ -d "$SRC/$UUID/files/$UUID" ] && SRC="$SRC/$UUID/files/$UUID"
cd "$SRC"
mkdir -p "$DEST"
cp extension.js metadata.json settings-schema.json style_picker.py "$DEST/"
[ -f icon.png ] && cp icon.png "$DEST/"
[ -d po ] && cp -r po "$DEST/"
# Translations: compile each po/<language>.po where Cinnamon looks for them
# (the Spices installer does this itself).
if [ -d po ] && command -v msgfmt >/dev/null; then
    for po in po/*.po; do
        [ -f "$po" ] || continue
        lang=$(basename "$po" .po)
        mkdir -p "$HOME/.local/share/locale/$lang/LC_MESSAGES"
        msgfmt -o "$HOME/.local/share/locale/$lang/LC_MESSAGES/$UUID.mo" "$po"
    done
fi
VERSION=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$DEST/metadata.json")
echo "Installed xl-Powdered Sugar $VERSION to $DEST"
OLD="$HOME/.local/share/cinnamon/extensions/hover-zoom-extension-test@local"
if [ -d "$OLD" ]; then
    echo "Note: the old test extension is still installed ($OLD)."
    echo "Turn it off in System Settings > Extensions before turning this one on, then remove that folder."
fi
echo "Enable it in System Settings > Extensions, or restart Cinnamon (Ctrl+Alt+Esc) if it was already enabled."
