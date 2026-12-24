#!/bin/sh
# Puts the game into the list of applications of this user. Nothing else is changed.
D=$(cd "$(dirname "$0")" && pwd) || exit 1
A=${XDG_DATA_HOME:-$HOME/.local/share}/applications; mkdir -p "$A"
chmod +x "$D/SpaceWarship.x86_64"; [ ! -f "$D/server/server" ] || chmod +x "$D/server/server"
cat > "$A/space-warship.desktop" <<X
[Desktop Entry]
Type=Application
Name=함선 전투
Name[en]=Space Warship
Exec="$D/SpaceWarship.x86_64"
Path=$D
Icon=$D/icon.png
Categories=Game;
Terminal=false
X
echo "앱 목록에 넣었습니다: 함선 전투"
