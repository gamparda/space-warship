#!/bin/bash
# Opens https://gampa.xyz/warship/ws for the game server on 127.0.0.1:8095. Run once with sudo. Undone completely if anything is wrong.
set -e
F=${1:-/etc/caddy/Caddyfile}; [ -n "$1" ] || B="$F.bak-warship-$(date +%Y%m%dT%H%M%S)"
grep -q "/warship/ws" "$F" && { echo "이미 들어 있습니다"; exit 0; }
T=$(mktemp); trap 'rm -f "$T"' EXIT
awk '/^gampa\.xyz \{/ {s=1} s && /^\t@club path/ {print "\t# space-warship 게임 서버 (암호는 서버가 확인)"; print "\thandle /warship/ws {"; print "\t\trewrite * /ws"; print "\t\treverse_proxy 127.0.0.1:8095"; print "\t}"; s=0; n=1} {print} END {exit !n}' "$F" > "$T" || { echo "gampa.xyz 설정을 찾지 못해 아무것도 바꾸지 않았습니다"; exit 1; }
caddy validate --config "$T" --adapter caddyfile >/dev/null 2>&1 || { echo "새 설정이 검사를 통과하지 못해 아무것도 바꾸지 않았습니다"; exit 1; }
[ -n "$B" ] && cp -p "$F" "$B"
cat "$T" > "$F"
[ -z "$B" ] && exit 0
systemctl reload caddy || { cat "$B" > "$F"; systemctl reload caddy; echo "되돌렸습니다"; exit 1; }
echo "완료. 원래 설정: $B"
