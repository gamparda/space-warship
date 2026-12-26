"""Builds the Windows or the Linux version: one folder with the game and the combat server, packed.  python -I game/tools/windows/build.py [OUT] [--linux SERVER] [--tests]
SERVER: the server program built on Linux (game/CMakeLists.txt). Needs game/build (cmake) and the Godot export templates (.tpz) in TOOLS/dl. Works on a copy."""
import os, shutil, subprocess, sys, tarfile, time, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[2]; G = R / 'godot'; T = Path(os.environ.get('ANDROID_TOOLS', Path.home() / 'godot-android')); S = T / 'stage-win'; tests = '--tests' in sys.argv; linux = sys.argv.pop(sys.argv.index('--linux') + 1) if '--linux' in sys.argv else ''
H = Path(__file__).parent; H = H.parent / 'linux' if linux else H
SKIP = {'.godot', 'shots', 'tools'} | (set() if tests else {'tests'}); a = [x for x in sys.argv[1:] if not x.startswith('--')]; out = Path(a[0] if a else R.parent / ('SpaceWarship_Linux.tar.gz' if linux else 'SpaceWarship_Windows.zip')).resolve()

def run(*c, **k):
    p = subprocess.run([str(x) for x in c], text=True, encoding='utf8', errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **k)
    if p.returncode: print(p.stdout[-5000:]); sys.exit(f'failed: {c[0]}')
    return p.stdout

TPL = 'templates/' + ('linux_release.x86_64' if linux else 'windows_release_x86_64.exe'); exe = T / TPL; exe.parent.mkdir(parents=True, exist_ok=True)
if not exe.exists():
    with zipfile.ZipFile(next((T / 'dl').glob('Godot_*_export_templates.tpz'))) as z: exe.write_bytes(z.read(TPL))
S.mkdir(parents=True, exist_ok=True); want = set()
for d, ds, fs in os.walk(G):
    ds[:] = [x for x in ds if x not in SKIP]
    for f in fs:
        p = Path(d) / f; r = p.relative_to(G); b = S / r; want.add(r); data = p.read_bytes()
        if f == 'project.godot': data = data.replace(b'[display]', b'config/icon="res://icon_192.png"\n\n[display]', 1).replace(b'import_etc2_astc=true', b'import_etc2_astc=false')
        src = b.with_name(b.name + '.src'); old = src if f.endswith('.import') else b          # Godot rewrites its .import files: compare with what was copied
        if old.exists() and old.read_bytes() == data and b.exists(): continue
        b.parent.mkdir(parents=True, exist_ok=True); b.write_bytes(data)
        if f.endswith('.import'): src.write_bytes(data)
for b in [x for x in S.rglob('*') if x.is_file() and '.godot' not in x.parts]:
    if b.relative_to(S) not in want and b.suffix != '.src' and b.name != 'export_presets.cfg' and not b.name.startswith('icon_'): b.unlink()
shutil.copy(R / 'tools/android/icon_192.png', S)
name = time.strftime('%Y.%m.%d'); num = '.'.join(str(int(x)) for x in name.split('.'))
(S / 'export_presets.cfg').write_text((H / 'presets.cfg').read_text('utf8').replace('@TEMPLATE@', exe.as_posix()).replace('@NAME@', num).replace('@SKIP@', 'tools/*,shots/*' + ('' if tests else ',tests/*')), 'utf8')
D = T / ('linux' if linux else 'win') / 'SpaceWarship'; NAME = 'SpaceWarship.x86_64' if linux else 'SpaceWarship.exe'; shutil.rmtree(D, ignore_errors=True); D.mkdir(parents=True)
A = T / 'appdata'; A.mkdir(exist_ok=True); env = dict(os.environ, APPDATA=str(A)); godot = shutil.which('godot'); show = lambda log: print('\n'.join(x for x in log.splitlines() if 'ERROR' in x)[:2500])
t = time.time(); show(run(godot, '--headless', '--path', S, '--import', env=env)); print('import %.0f s' % (time.time() - t)); t = time.time()
if os.environ.get('PACK'): show(run(godot, '--position', '6000,6000', '--path', S, '--export-pack', 'Linux' if linux else 'Windows', os.environ['PACK'], env=env))          # for tools/launcher
else: show(run(godot, '--position', '6000,6000', '--path', S, '--export-release', 'Linux' if linux else 'Windows', D / NAME, env=env)); print('export %.0f s' % (time.time() - t))
V = D / 'server'; (V / 'data').mkdir(parents=True); (V / 'godot/data').mkdir(parents=True); shutil.copy(linux or R / 'build/server.exe', V / ('server' if linux else 'server.exe')); shutil.copy(G / 'data/galaxy.txt', V / 'godot/data')
for f in ['spine.ship', 'titan.ship', 'destroyer.ship', 'sniper.ship', 'carrier.ship', 'cruiser.refit', 'cruiser.ups', 'titan.refit', 'common.ups', 'patrol.ship', 'tug.ship', 'freighter.ship', 'frigate.ship', 'survey.ship', 'interceptor.ship', 'smuggler.ship', 'gunboat.ship', 'ram.ship', 'missile.ship', 'courier.ship', 'jammer.ship', 'armored.ship', 'privateer.ship', 'greyhound.ship', 'wolfhound.ship', 'hermit.ship', 'mammoth.ship', 'crane.ship', 'tortoise.ship', 'mastiff.ship', 'hyena.ship', 'dispatch.ship', 'reaver.ship', 'fast.ship']: shutil.copy(R / 'data' / f, V / 'data')
if os.environ.get('PACK'): sys.exit()
shutil.copy(H / 'README.txt', D / '읽어주세요.txt'); shutil.copy(Path(__file__).with_name('GODOT_LICENSE.txt'), D)
out.unlink(missing_ok=True)
if linux:
    shutil.copy(R / 'tools/android/icon_192.png', D / 'icon.png'); (D / 'install.sh').write_bytes((H / 'install.sh').read_bytes())
    with tarfile.open(out, 'w:gz', compresslevel=5) as z:
        for f in sorted(D.rglob('*')):
            i = z.gettarinfo(f, (Path('SpaceWarship') / f.relative_to(D)).as_posix()); i.mode = 0o755 if f.is_dir() or f.name in (NAME, 'server', 'install.sh') else 0o644; i.uid = i.gid = 0; i.uname = i.gname = ''
            z.addfile(i, open(f, 'rb') if f.is_file() else None)
else:
  with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=5) as z:
    for f in sorted(D.rglob('*')):
        if f.is_file(): z.write(f, Path('SpaceWarship') / f.relative_to(D))
print(out, out.stat().st_size >> 20, 'MB, exe', (D / NAME).stat().st_size >> 20, 'MB')
