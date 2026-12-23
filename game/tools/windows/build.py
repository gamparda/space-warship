"""Builds the Windows version: one folder with the game and the combat server, zipped.  python -I game/tools/windows/build.py [OUT.zip] [--tests]
Needs game/build (cmake) and the Godot export templates (.tpz) in TOOLS/dl. Works on a copy."""
import os, shutil, subprocess, sys, time, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[2]; G = R / 'godot'; T = Path(os.environ.get('ANDROID_TOOLS', Path.home() / 'godot-android')); S = T / 'stage-win'; tests = '--tests' in sys.argv
SKIP = {'.godot', 'shots', 'tools'} | (set() if tests else {'tests'}); a = [x for x in sys.argv[1:] if not x.startswith('--')]; out = Path(a[0] if a else R.parent / 'SpaceWarship_Windows.zip').resolve()

def run(*c, **k):
    p = subprocess.run([str(x) for x in c], text=True, encoding='utf8', errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **k)
    if p.returncode: print(p.stdout[-5000:]); sys.exit(f'failed: {c[0]}')
    return p.stdout

exe = T / 'templates/windows_release_x86_64.exe'
if not exe.exists():
    with zipfile.ZipFile(next((T / 'dl').glob('Godot_*_export_templates.tpz'))) as z: exe.write_bytes(z.read('templates/windows_release_x86_64.exe'))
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
(S / 'export_presets.cfg').write_text(Path(__file__).with_name('presets.cfg').read_text('utf8').replace('@TEMPLATE@', exe.as_posix()).replace('@NAME@', num).replace('@SKIP@', 'tools/*,shots/*' + ('' if tests else ',tests/*')), 'utf8')
D = T / 'win' / 'SpaceWarship'; shutil.rmtree(D, ignore_errors=True); D.mkdir(parents=True)
A = T / 'appdata'; A.mkdir(exist_ok=True); env = dict(os.environ, APPDATA=str(A)); godot = shutil.which('godot'); show = lambda log: print('\n'.join(x for x in log.splitlines() if 'ERROR' in x)[:2500])
t = time.time(); show(run(godot, '--headless', '--path', S, '--import', env=env)); print('import %.0f s' % (time.time() - t)); t = time.time()
show(run(godot, '--position', '6000,6000', '--path', S, '--export-release', 'Windows', D / 'SpaceWarship.exe', env=env)); print('export %.0f s' % (time.time() - t))
V = D / 'server'; (V / 'data').mkdir(parents=True); (V / 'godot/data').mkdir(parents=True); shutil.copy(R / 'build/server.exe', V); shutil.copy(G / 'data/galaxy.txt', V / 'godot/data')
for f in ['spine.ship', 'titan.ship', 'raider.ship', 'lancer.ship', 'cruiser.refit', 'titan.refit']: shutil.copy(R / 'data' / f, V / 'data')
shutil.copy(Path(__file__).with_name('README.txt'), D / '읽어주세요.txt'); shutil.copy(Path(__file__).with_name('GODOT_LICENSE.txt'), D)
out.unlink(missing_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=5) as z:
    for f in sorted(D.rglob('*')):
        if f.is_file(): z.write(f, Path('SpaceWarship') / f.relative_to(D))
print(out, out.stat().st_size >> 20, 'MB, exe', (D / 'SpaceWarship.exe').stat().st_size >> 20, 'MB')
