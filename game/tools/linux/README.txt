함선 전투 (Linux, 우분투)

설치:  tar xzf SpaceWarship_Linux.tar.gz
실행:  cd SpaceWarship
       ./SpaceWarship.x86_64
       server 폴더가 옆에 있어야 혼자 하는 전투와 여행이 됩니다.

앱 목록에 넣기: ./install.sh 를 한 번 실행하면 앱 목록에서 "함선 전투"로 켤 수 있습니다.
                (폴더를 옮겼으면 다시 실행하세요. 관리자 암호는 필요 없습니다.)

필요한 것: 64비트 우분투 22.04 이상, Vulkan을 지원하는 그래픽카드
  NVIDIA        "소프트웨어 및 업데이트 > 추가 드라이버"에서 NVIDIA 전용 드라이버를 고르세요.
  AMD, 인텔     화면이 안 뜨면: sudo apt install mesa-vulkan-drivers

저장: 여행 기록은 server/save 폴더에 남습니다. 새 버전으로 옮길 때 이 폴더를 복사하세요.
멀티플레이: 게임 메뉴의 멀티플레이 버튼을 누르면 바로 접속합니다.

자료 출처는 게임 메뉴와 https://github.com/gamparda/space-warship 에 있습니다.
Godot Engine 사용 조건은 GODOT_LICENSE.txt 에 있습니다.
