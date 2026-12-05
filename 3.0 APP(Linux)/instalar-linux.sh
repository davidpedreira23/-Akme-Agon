#!/usr/bin/env bash
# Instala o Akme-Agon no seu usuário e cria o atalho no menu de aplicativos.
set -e
cd "$(dirname "$0")"
DEST="$HOME/.local/opt/akme-agon"
mkdir -p "$DEST" "$HOME/.local/share/applications"
cp Akme-Agon icon.png "$DEST/"
chmod +x "$DEST/Akme-Agon"
cat > "$HOME/.local/share/applications/akme-agon.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Akme-Agon
Comment=Controle suas horas de estudo
Exec=$DEST/Akme-Agon
Icon=$DEST/icon.png
Terminal=false
Categories=Education;Utility;
DESKTOP
echo "Instalado! Procure por Akme-Agon no menu de aplicativos."
echo "Seus dados ficam em ~/.local/share/Akme-Agon/estudo.db"
