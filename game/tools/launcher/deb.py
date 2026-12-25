"""Makes SpaceWarship_Ubuntu.deb out of SpaceWarship_Linux.tar.gz; needs no Linux.   python deb.py LAUNCHER_FOLDER"""
import hashlib, io, sys, tarfile, time
from pathlib import Path
R = Path(sys.argv[1]).resolve(); src = tarfile.open(R / 'SpaceWarship_Linux.tar.gz'); get = lambda n: src.extractfile('SpaceWarship/' + n).read()
at = src.getmember('SpaceWarship/SpaceWarship.x86_64').mtime; VER = time.strftime('%Y.%m.%d.%H%M', time.localtime(at)); O = 'opt/space-warship/'
DESKTOP = '''[Desktop Entry]
Type=Application
Name=함선 전투
Name[en]=Space Warship
Comment=거대한 함선을 모는 우주 전투와 여행
Exec=/opt/space-warship/SpaceWarship.x86_64
Icon=space-warship
Categories=Game;
Terminal=false
'''
README = '''함선 전투 (우분투)

앱 목록에서 "함선 전투"를 켭니다. 처음 켤 때 게임 데이터 1.6 GB를 받고, 다음부터는 바뀐 것만 알아서 받습니다.
실행기의 새 버전은 사용자 폴더(~/.local/share/godot/app_userdata/"함선 전투"/launcher)에 받아 그것으로 켭니다.
제거: sudo apt remove space-warship
      내려받은 데이터와 여행 기록은 사용자 폴더에 남습니다. 데이터만 지우려면
      rm -r ~/.local/share/godot/app_userdata/"함선 전투"/data
화면이 안 뜨면: NVIDIA는 "추가 드라이버"에서 전용 드라이버를, AMD와 인텔은 sudo apt install mesa-vulkan-drivers

Godot Engine 사용 조건은 GODOT_LICENSE.txt 에 있습니다.
'''
F = {O + 'SpaceWarship.x86_64': (get('SpaceWarship.x86_64'), 0o755), O + 'GODOT_LICENSE.txt': (get('GODOT_LICENSE.txt'), 0o644), O + '읽어주세요.txt': (README.encode(), 0o644), 'usr/share/applications/space-warship.desktop': (DESKTOP.encode(), 0o644), 'usr/share/icons/hicolor/192x192/apps/space-warship.png': (get('icon.png'), 0o644)}
CONTROL = f'''Package: space-warship
Version: {VER}
Architecture: amd64
Maintainer: gamparda <gamparda@users.noreply.github.com>
Installed-Size: {sum(len(b) for b, _ in F.values()) // 1024}
Depends: libc6 (>= 2.35), libvulkan1, libx11-6, libxcursor1, libxinerama1, libxrandr2, libxi6, libgl1, libfontconfig1
Recommends: mesa-vulkan-drivers
Section: games
Priority: optional
Homepage: https://github.com/gamparda/space-warship
Description: 함선 전투 (Space Warship)
 거대한 함선을 모는 우주 전투와 항성계 여행.
 처음 켤 때 게임 데이터 1.6 GB를 내려받습니다.
'''
def pack(files):
    b = io.BytesIO(); seen = set()
    with tarfile.open(fileobj=b, mode='w:xz', format=tarfile.GNU_FORMAT) as z:
        def add(n, kind, mode, data=b''): i = tarfile.TarInfo('./' + n); i.type = kind; i.mode = mode; i.mtime = int(at); i.size = len(data); i.uname = i.gname = 'root'; z.addfile(i, io.BytesIO(data))
        add('', tarfile.DIRTYPE, 0o755)
        for n, (d, m) in sorted(files.items()):
            for p in list(Path(n).parents)[-2::-1]:
                if p not in seen: seen.add(p); add(p.as_posix() + '/', tarfile.DIRTYPE, 0o755)
            add(n, tarfile.REGTYPE, m, d)
    return b.getvalue()
sums = ''.join(f'{hashlib.md5(d).hexdigest()}  {n}\n' for n, (d, _) in sorted(F.items())); out = R / 'SpaceWarship_Ubuntu.deb'
with open(out, 'wb') as f:
    f.write(b'!<arch>\n')
    for n, d in (('debian-binary', b'2.0\n'), ('control.tar.xz', pack({'control': (CONTROL.encode(), 0o644), 'md5sums': (sums.encode(), 0o644)})), ('data.tar.xz', pack(F))): f.write(f'{n:<16}{int(at):<12}{0:<6}{0:<6}{"100644":<8}{len(d):<10}`\n'.encode() + d + b'\n' * (len(d) % 2))
print(out, '%.0f MB' % (out.stat().st_size / 1e6), VER)
