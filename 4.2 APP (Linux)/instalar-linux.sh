#!/usr/bin/env bash
# Instala o Akme-Agon no seu usuário e cria o atalho no menu de aplicativos.
set -e
cd "$(dirname "$0")"
DEST="$HOME/.local/opt/akme-agon"
APPS="$HOME/.local/share/applications"
mkdir -p "$DEST" "$APPS"

if [ -f Akme-Agon ] && chmod +x Akme-Agon 2>/dev/null && ./Akme-Agon --versao >/dev/null 2>&1; then
    cp Akme-Agon "$DEST/"
    EXEC="\"$DEST/Akme-Agon\""
    echo "Usando o programa pronto (binário)."
elif command -v python3 >/dev/null 2>&1 && [ -d fonte ]; then
    rm -rf "$DEST/app"
    mkdir -p "$DEST/app"
    cp fonte/app.py fonte/server.py fonte/index.html "$DEST/app/"
    EXEC="python3 \"$DEST/app/app.py\""
    echo "O binário não roda neste sistema. Usando o Python 3 instalado."
else
    echo "Não foi possível instalar: o programa pronto não roda aqui e o Python 3 não foi encontrado."
    echo "Instale o python3 pelo gerenciador de pacotes da sua distribuição e rode este script de novo."
    exit 1
fi

cp icon.png "$DEST/"
cat > "$APPS/akme-agon.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Akme-Agon
Comment=Controle suas horas de estudo
Exec=$EXEC
Icon=$DEST/icon.png
Terminal=false
Categories=Education;Utility;
DESKTOP
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" 2>/dev/null || true
echo "Instalado! Procure por Akme-Agon no menu de aplicativos."
echo "Seus dados ficam em ~/.local/share/Akme-Agon/estudo.db"
