"""The small launcher and the packs it fetches.  python -I game/tools/launcher/build.py android|windows|linux OUT [--linux SERVER] [--url URL] [--launcher-only]
OUT/launcher: what people install once. OUT/data: what is put on the release `data`; a pack's name holds its checksum, so only what changed is new, and the list (PLATFORM.json) goes up last.
The launcher can only start packs made with the same project settings and Godot version (`shell`); when those change the launcher first replaces itself.
A launcher is only made anew when something in it changed (--fresh: always). The list names the newest one, and from 2026-12-26 on every launcher fetches it by itself."""
import gzip, hashlib, json, os, shutil, subprocess, sys, tarfile, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
L = Path(__file__).resolve().parent; G = L.parents[1] / 'godot'; T = Path(os.environ.get('ANDROID_TOOLS', Path.home() / 'godot-android')); K = sys.argv[1]; OUT = Path(sys.argv[2]).resolve(); assert K in ('android', 'windows', 'linux')
opt = lambda k, d='': sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ver = int(time.time() // 60 - 29_000_000); REPO = 'https://github.com/gamparda/space-warship/releases/'; URL = opt('--url', REPO + 'download/data/'); godot = shutil.which('godot'); CONTRACT = 1; t = time.time()
def wipe(p):          # the names of baked shaders are longer than Windows takes without this prefix
    if p.exists(): shutil.rmtree(('\\\\?\\' if os.name == 'nt' else '') + str(p.resolve()))
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8', errors='replace')          # a Korean console cannot show everything a tool says
def run(*c, **k):
    p = subprocess.run([str(x) for x in c], text=True, encoding='utf8', errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **k)
    if p.returncode: print(p.stdout[-5000:]); sys.exit(f'failed: {c[0]}')
    return p.stdout
W = T / ('launch-' + K); W.mkdir(parents=True, exist_ok=True); full = W / 'full.zip'; full.unlink(missing_ok=True)
SHELL = hashlib.sha256((G / 'project.godot').read_bytes().replace(b'\r', b'') + run(godot, '--version').strip().encode() + bytes([CONTRACT])).hexdigest()[:12]
if '--launcher-only' not in sys.argv:
    print(run(sys.executable, '-I', L.parent / ('android' if K == 'android' else 'windows') / 'build.py', *(['--linux', opt('--linux')] if K == 'linux' else []), env=dict(os.environ, PACK=str(full))).strip()); print('exported %.0f s' % (time.time() - t))

    # ---- which file goes into which pack: always the same one, so that a change touches few of them
    def group(n):
        b = n.rsplit('/', 1)[-1]; h = int(hashlib.md5(b.split('-')[0].split('.')[0].encode()).hexdigest(), 16)
        if b.startswith('interior_') and n.startswith('.godot/imported/'): return 'rooms%02d' % (h % 24)
        if n.startswith('models/lod/') or n.startswith('.godot/imported/') and '.glb-' in b: return 'ships'
        if n.startswith('.godot/imported/') and b.split('.')[0] in PLANETS: return 'sky'
        if n.startswith('.godot/imported/') and '.ctex' in b: return 'surfaces%d' % (h % 4)
        return 'core'
    PLANETS = {p.name.split('.')[0] for p in (G / 'textures/planets').rglob('*') if p.suffix in ('.jpg', '.png')}
    X = W / 'files'; wipe(X); X.mkdir(); D = OUT / 'data'; D.mkdir(parents=True, exist_ok=True); plan = {}
    with zipfile.ZipFile(full) as z:
        for i in z.infolist():
            if i.is_dir() or i.filename == 'project.binary': continue          # the launcher's own
            plan.setdefault(group(i.filename), []).append(i.filename); z.extract(i, X)
    full.unlink(); order = sorted(plan, key=lambda g: g == 'core')          # core last
    (W / 'plan.json').write_text(json.dumps([dict(out=(W / (g + '.pck')).as_posix(), files=[[n, (X / n).as_posix()] for n in sorted(plan[g])]) for g in order]), 'utf8')
    if 'PACKED' not in (log := run(godot, '--headless', '--script', L / 'pack.gd', '--', W / 'plan.json', cwd=W)): sys.exit(log[-2000:])
    if K != 'android':
        V = T / ('linux' if K == 'linux' else 'win') / 'SpaceWarship/server'
        with zipfile.ZipFile(W / 'server.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            for f in sorted(V.rglob('*')):
                if f.is_file(): z.writestr(zipfile.ZipInfo(f.relative_to(V).as_posix()), f.read_bytes(), zipfile.ZIP_DEFLATED)          # no dates: the same files give the same pack
        order.append('server')
    def ship(g):
        f = W / (g + ('.zip' if g == 'server' else '.pck')); b = f.read_bytes(); s = hashlib.sha256(b).hexdigest(); name = f'{g}-{s[:12]}{f.suffix}'; o = D / (name + '.gz')
        if not o.exists(): o.with_suffix('.tmp').write_bytes(gzip.compress(b, 6, mtime=0)); o.with_suffix('.tmp').rename(o)
        f.unlink(); return dict(file=name, sha=s, size=len(b), gz=o.stat().st_size)
    with ThreadPoolExecutor(4) as e: packs = list(e.map(ship, order))
    (D / (K + '.json')).write_text(json.dumps(dict(name=time.strftime('%Y.%m.%d %H:%M'), shell=SHELL, packs=packs), indent=1), 'utf8'); wipe(X)
    print('packs %d, %.0f MB on the disk, %.0f MB to fetch, %.0f s' % (len(packs), sum(p['size'] for p in packs) / 1e6, sum(p['gz'] for p in packs) / 1e6, time.time() - t))

# ---- the launcher itself: a tiny project with the game's settings
P = W / 'shell'; H = L.parent / K; A = L.parent / 'android'; R = OUT / 'launcher'; R.mkdir(parents=True, exist_ok=True); D = OUT / 'data'; D.mkdir(parents=True, exist_ok=True); note = R / (K + '.json')
parts = [L / 'launcher.gd', L / 'launcher.tscn', L / 'back.jpg', L / 'build.py', G / 'self_up.gd', H / 'presets.cfg', *sorted(A.glob('icon_*.png'))] + ([L / 'setup.cs', L / 'setup.py'] if K == 'windows' else [L / 'deb.py'] if K == 'linux' else [])
KEY = hashlib.sha256(b''.join(f.read_bytes().replace(b'\r', b'') for f in parts) + (SHELL + URL).encode()).hexdigest()[:16]
def tell():          # the list names the newest launcher
    f = D / (K + '.json')
    if f.exists(): j = json.loads(f.read_text('utf8')); j['launcher'] = json.loads(note.read_text('utf8'))['is']; f.write_text(json.dumps(j, indent=1), 'utf8')
if note.exists() and '--fresh' not in sys.argv:
    q = json.loads(note.read_text('utf8'))
    if q['key'] == KEY and (D / (q['is']['file'] + '.gz')).exists(): tell(); print('the launcher has not changed since', q['is']['ver']); sys.exit()
wipe(P); P.mkdir()
for f in (L / 'launcher.gd', L / 'launcher.tscn', L / 'back.jpg', G / 'self_up.gd', G / 'fonts/NotoSansKR.ttf', *A.glob('icon_*.png')): shutil.copy(f, P)
s = (G / 'project.godot').read_text('utf8').replace('res://main.tscn', 'res://launcher.tscn').replace('[display]', 'config/icon="res://icon_192.png"\n\n[display]', 1); assert 'launcher.tscn' in s
if K == 'android': s = s.replace('import_etc2_astc=true', 'import_etc2_astc=true\ntextures/vram_compression/import_s3tc_bptc=false')
else: s = s.replace('import_etc2_astc=true', 'import_etc2_astc=false')
(P / 'project.godot').write_text(s, 'utf8'); (P / 'launcher.json').write_text(json.dumps(dict(url=URL, list=K + '.json', shell=SHELL, page=REPO, ver=ver)), 'utf8')
name = time.strftime('%Y.%m.%d'); num = '.'.join(str(int(x)) for x in name.split('.')); key = T / 'test.keystore'; env = dict(os.environ, APPDATA=str(T / 'appdata'))
env |= {f'GODOT_ANDROID_KEYSTORE_{k}_{n}': v for k in ('DEBUG', 'RELEASE') for n, v in (('PATH', key.as_posix()), ('USER', 'androiddebugkey'), ('PASSWORD', 'android'))}
tpl = T / 'templates' / ('linux_release.x86_64' if K == 'linux' else 'windows_release_x86_64.exe')
c = (H / 'presets.cfg').read_text('utf8').replace('@TEMPLATE@', tpl.as_posix()).replace('@TOOLS@', T.as_posix()).replace('@CODE@', str(ver)).replace('@NAME@', name if K == 'android' else num).replace('@SKIP@', '')
if K == 'android': c = c.replace('permissions/internet=true', 'permissions/internet=true\npermissions/access_network_state=true\npermissions/custom_permissions=PackedStringArray("android.permission.REQUEST_INSTALL_PACKAGES")')          # to know a paid line, and to hand the new launcher to the system
(P / 'export_presets.cfg').write_text(c, 'utf8'); run(godot, '--headless', '--path', P, '--import', env=env)
def readme():
    o = []
    for l in (H / 'README.txt').read_text('utf8').splitlines():
        if 'server 폴더가 옆에' in l: l = l[:len(l) - len(l.lstrip())] + '처음 켤 때 게임 데이터를 내려받습니다. 다음부터는 바뀐 것만 알아서 받고, 이 실행기도 스스로 새 버전으로 바뀝니다.'
        if l.startswith('저장:'): l = '저장: 여행 기록은 이 폴더가 아니라 사용자 폴더에 남아서 새 버전으로 바꿔도 그대로입니다.\n      예전 판의 server/save 폴더를 이 실행기 옆에 server/save 로 두면 처음 켤 때 옮겨 옵니다.'
        o.append(l)
    return '\n'.join(o) + '\n'
B = W / 'SpaceWarship'; wipe(B); B.mkdir(); exe = {'android': R / 'SpaceWarship_Android.apk', 'windows': B / 'SpaceWarship.exe', 'linux': B / 'SpaceWarship.x86_64'}[K]
log = run(godot, '--position', '6000,6000', '--path', P, '--export-release', {'android': 'Android', 'windows': 'Windows', 'linux': 'Linux'}[K], exe, env=env); print('\n'.join(x for x in log.splitlines() if 'ERROR' in x)[:1500]); out = exe
if K != 'android':
    shutil.copy(L.parent / 'windows/GODOT_LICENSE.txt', B); (B / '읽어주세요.txt').write_text(readme(), 'utf8')
    if K == 'windows':
        out = R / 'SpaceWarship_Windows.zip'
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z: [z.write(f, Path('SpaceWarship') / f.name) for f in sorted(B.iterdir())]
    else:
        shutil.copy(A / 'icon_192.png', B / 'icon.png'); (B / 'install.sh').write_bytes((H / 'install.sh').read_bytes()); out = R / 'SpaceWarship_Linux.tar.gz'
        with tarfile.open(out, 'w:gz') as z:
            for f in sorted(B.iterdir()): i = z.gettarinfo(f, 'SpaceWarship/' + f.name); i.mode = 0o755 if f.name in (exe.name, 'install.sh') else 0o644; i.uid = i.gid = 0; i.uname = i.gname = ''; z.addfile(i, open(f, 'rb'))
print(out, '%.0f MB' % (out.stat().st_size / 1e6), 'shell', SHELL, '%.0f s' % (time.time() - t))
if K != 'android': subprocess.run([sys.executable, L / ('setup.py' if K == 'windows' else 'deb.py'), R], check=True)          # the installers
b = exe.read_bytes(); h = hashlib.sha256(b).hexdigest(); z = D / f'self-{h[:12]}.bin.gz'; z.write_bytes(gzip.compress(b, 6, mtime=0))
note.write_text(json.dumps({'key': KEY, 'is': dict(ver=ver, file=z.name[:-3], sha=h, size=len(b), gz=z.stat().st_size)}), 'utf8'); tell()
