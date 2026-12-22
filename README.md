# 함선 전투

실제 크기의 우주에서 거대한 함선을 모는 전술 전투와 항성계 여행. C++ 서버와 Godot 4.7 클라이언트.

- 실행: 서버를 빌드한 뒤 `SpaceWarship_DEBUG.exe` (Godot이 PATH에 있어야 한다)
- 빌드: `cmake -S game -B game/dbg -G Ninja && cmake --build game/dbg`
- 문서: [여행 구현](docs/항성계_여행_구현.md), [여행 계획](docs/항성계_여행_계획.md), [개조 기획](docs/개조_기획.md)

## 밖에서 접속하는 서버

우분투에서 `~/space-warship`에 두고 사용자 서비스 `space-warship`으로 돌린다. 서버는 127.0.0.1:8095에서만 듣고, Caddy가 `wss://gampa.xyz/warship/ws`로 이어 준다(`game/deploy/caddy-apply.sh`). 게임 메뉴의 멀티플레이 버튼(함께 여행, 함께 전투)이 이 주소로 바로 접속한다. 암호는 없고, 한 인터넷 주소에서 6명, 모두 24명까지 들어온다. 다른 서버로 바꾸려면 `user://captain.cfg`의 `[server]`에 `host`를 적는다. 환경 변수 `SHIP_PASS`를 주면 암호를 요구한다.

## 자료 출처

- 별: HYG v4.4, David Nash (astronexus), CC BY-SA 4.0. 고쳐 만든 `game/godot/data/galaxy.txt`, `stars.bin`도 같은 조건으로 쓴다.
- 외계 행성: NASA Exoplanet Archive, Planetary Systems Composite Parameters, 2026-12-23.
- 행성과 은하수 그림: Solar System Scope, CC BY 4.0. 크기와 밝기를 고쳤다.
- 태양계 위치 NASA/JPL, 지구 NASA Blue Marble, 달 높이 NASA SVS CGI Moon Kit.
