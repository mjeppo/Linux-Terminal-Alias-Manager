#!/usr/bin/env bash
# Installeert Alias Manager als systeemapp (desktop entry + uitvoerbaar script)
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
DEST="/usr/local/bin/alias-manager"
DESKTOP="$HOME/.local/share/applications/alias-manager.desktop"

# ── Afhankelijkheden controleren ──────────────────────────────────
echo "→ Controleer afhankelijkheden..."
if ! python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk" 2>/dev/null; then
	echo "  PyGObject niet gevonden. Installeren..."
	sudo apt-get install -y python3-gi python3-gi-cairo gir1.2-gtk-3.0
fi
echo "  ✓ PyGObject beschikbaar."

# ── Script kopiëren ───────────────────────────────────────────────
echo "→ Installeer naar $DEST..."
sudo cp "$APP_DIR/alias_manager.py" "$DEST"
sudo chmod +x "$DEST"

# ── Desktop entry aanmaken ────────────────────────────────────────
echo "→ Desktop entry aanmaken..."
mkdir -p "$(dirname "$DESKTOP")"
cat > "$DESKTOP" <<EOF
[Desktop Entry]
Type=Application
Name=Alias Manager
GenericName=Terminal Alias Beheer
Comment=Beheer je terminal aliassen
Exec=python3 $DEST
Icon=utilities-terminal
Terminal=false
Categories=Utility;System;
Keywords=alias;terminal;bash;shell;
StartupNotify=true
EOF

update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
echo "  ✓ Desktop entry aangemaakt."

echo ""
echo "✓ Installatie voltooid!"
echo "  • Start via: alias-manager"
echo "  • Of zoek op 'Alias Manager' in je app-launcher."
