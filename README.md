# 함선 전투

실제 크기의 우주에서 거대한 함선을 모는 전술 전투와 항성계 여행. C++ 서버와 Godot 4.7 클라이언트.

- 실행: 서버를 빌드한 뒤 `SpaceWarship_DEBUG.exe` (Godot이 PATH에 있어야 한다)
- 빌드: `cmake -S game -B game/dbg -G Ninja && cmake --build game/dbg`
- Windows 배포판: `python -I game/tools/windows/build.py` → `SpaceWarship_Windows.zip` (게임과 서버가 함께 들어 있어 Godot 없이 실행된다)
- 우분투 배포판: 리눅스에서 `game/CMakeLists.txt`로 서버를 빌드한 뒤 `python -I game/tools/windows/build.py --linux 서버파일` → `SpaceWarship_Linux.tar.gz`. 서버는 필요한 라이브러리를 안에 담아 우분투 버전을 가리지 않는다. 설명은 `game/tools/linux/README.txt`
- 문서: [여행 구현](docs/항성계_여행_구현.md), [여행 계획](docs/항성계_여행_계획.md), [개조 기획](docs/개조_기획.md)

## git에 없는 것
구운 방 모델과 그림(약 2.3 GB)은 git에 넣지 않는다. 그래서 저장소만 복제해서는 게임이 실행되지 않는다. 플레이는 릴리스의 런처로 한다. 원본은 `ship/`의 스크립트로 다시 구울 수 있다.

## 밖에서 접속하는 서버

우분투에서 `~/space-warship`에 두고 사용자 서비스 `space-warship`으로 돌린다. 서버는 127.0.0.1:8095에서만 듣고, Caddy가 `wss://gampa.xyz/warship/ws`로 이어 준다(`game/deploy/caddy-apply.sh`). 게임 메뉴의 멀티플레이 버튼(함께 여행, 함께 전투)이 이 주소로 바로 접속한다. 암호는 없고, 한 인터넷 주소에서 6명, 모두 24명까지 들어온다. 다른 서버로 바꾸려면 `user://captain.cfg`의 `[server]`에 `host`를 적는다. 환경 변수 `SHIP_PASS`를 주면 암호를 요구한다.

## 화면과 화질
PC와 태블릿·휴대폰은 화면이 따로다. PC는 키와 버튼 줄(`hud.gd`), 터치는 조종간과 둥근 버튼(`touch.gd`)을 쓴다. PC에서 터치 화면을 보려면 `godot --path game/godot -- --touch 800`(태블릿), `--touch 430`(휴대폰)으로 켠다.

화질은 시작 화면과 게임 중 Esc 메뉴의 설정에서 바꾼다(`gfx.gd`). 감도, 시야각, 해상도 배율, 주포 키, 소리 등은 `opt.gd`와 `settings.gd`에 있다. 마우스를 가둘지는 `main.gd`의 `mouse()` 한 곳에서만 정한다.

| | 단계 |
|---|---|
| PC | 높음(1.5배로 그려 줄임, MSAA 4x, SMAA), 보통(MSAA 2x, FXAA), 성능(밖은 FSR2, 안은 원래 크기. 내장 그래픽에서는 FSR2 없이) |
| 터치 | 선명하게, 보통, 가볍게(갤탭 S9 FE급), 절전(30fps). 기기가 느려지면 해상도를 조금씩 낮춘다 |

해상도를 낮춰도 빨라지지 않으면 원래대로 되돌리고 40초 동안 다시 낮추지 않는다. 대신 번짐 효과를 끄고 초당 장수를 줄인다. 함교 안은 정한 값의 75% 아래로 낮추지 않는다. 태블릿에서 허상과 함교 홀로그램은 간략한 모양(`game/tools/ghost_mesh.gd`로 만든 `models/lod/*_far.res`)으로 그린다. 측정: `tests/load.gd`(`--load 포트 titan inside rooms`).

보통 이하에서는 셰이더 앞에 `LITE`를 붙여 다시 만든다. 표면을 세 방향이 아니라 한 방향 그림으로 그려 무게가 크게 준다. 중급 이하 GPU(Mali-G68 등)는 처음부터 "가볍게"로 켜진다.

실내에서는 FSR2를 쓰지 않는다. 창밖이 검게 나온다.

태블릿에는 서버 프로그램이 없어서 개조한 배의 성능은 접속할 서버에 `show 조합번호`로 물어본다.

시험: `tests/keys.gd`(`--keys`, Esc·Tab·Space·마우스·설정), `tests/touch.gd`(`--hands`), `tests/screens.gd`(`--screens`), `game/tests/test_show.mjs`.

## 안드로이드 앱
`python -I game/tools/android/build.py SpaceWarship_Android.apk`

복사본(`~/godot-android/stage`)에서 행성 그림을 4096으로 줄이고 APK를 만든다. Godot 내보내기 틀, build-tools 35.0.1, platform-tools, 서명 키(`test.keystore`)도 `~/godot-android`에 있다. 이 키가 바뀌면 앱을 지우고 다시 설치해야 한다. 앱은 멀티플레이 서버로만 접속한다.

절반 크기 그림(`textures/half`, `textures/room/half`)이 있으면 원본은 앱에 넣지 않는다. 태블릿은 어느 화질에서도 절반 것만 읽는다.

## 런처와 나눠 받는 데이터
`python -I game/tools/launcher/build.py android|windows|linux 폴더 [--linux 서버파일]`

- `폴더/launcher`: 사람들이 한 번 설치하는 작은 실행기. `폴더/data`: 릴리스 태그 `data`에 올리는 묶음 30여 개와 목록(`android.json` 등). 묶음을 먼저 올리고 **목록은 마지막에** 올린다.
- 설치 파일도 함께 나온다. 윈도우 `SpaceWarship_Setup.exe`(`setup.py`, 관리자 권한 없이 사용자별 설치, 설정의 앱 목록에서 제거), 우분투 `SpaceWarship_Ubuntu.deb`(`deb.py`, `sudo apt install ./SpaceWarship_Ubuntu.deb`로 설치, `sudo apt remove space-warship`으로 제거). 제거해도 여행 기록은 남는다.
- 묶음 이름에 내용의 지문이 들어 있어서 바뀐 묶음만 새로 받는다. 받은 뒤 SHA-256이 맞아야 제 이름을 준다. 끊기면 받은 데부터 이어 받고, 깨졌으면 그 묶음만 처음부터 받는다.
- 인터넷이 없으면 받아 둔 게임으로 시작한다. 여행 기록은 `user://save`에 있어서 업데이트해도 남는다.
- `project.godot`이나 Godot 버전이 바뀌면 실행기도 새로 받아야 한다(목록의 `shell` 값). 런처가 알려 준다.
- 시험할 때는 `SHIP_DATA_URL`로 다른 주소를, `SHIP_YES=1`로 버튼 자동 누름을 쓴다.

## 자료 출처

- 별: HYG v4.4, David Nash (astronexus), CC BY-SA 4.0. 고쳐 만든 `game/godot/data/galaxy.txt`, `stars.bin`도 같은 조건으로 쓴다.
- 먼 천체: OpenNGC(Mattia Verga, CC BY-SA 4.0), BlackCAT(Corral-Santana 외 2016), ATNF Pulsar Catalogue v2.9.0(CSIRO, Manchester 외 2005), Milliquas v8(Flesch 2023). BlackCAT과 ATNF 자료는 개인·연구용으로만 썼다. 게임을 팔거나 널리 배포하려면 먼저 허락을 받아야 한다.
- 외계 행성: NASA Exoplanet Archive, Planetary Systems Composite Parameters, 2026-12-23.
- 행성과 은하수 그림: Solar System Scope, CC BY 4.0. 크기와 밝기를 고쳤다.
- 태양계 위치 NASA/JPL, 지구 NASA Blue Marble, 달 높이 NASA SVS CGI Moon Kit.
