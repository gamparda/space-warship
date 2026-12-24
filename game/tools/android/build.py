"""Builds the Android test version.  python -I game/tools/android/build.py [OUT.apk]
Works on a copy, so the computer version keeps its large maps. Tools (Godot export templates, Android build-tools, key) are in TOOLS."""
import os, re, shutil, subprocess, sys, time
from pathlib import Path
G = Path(__file__).resolve().parents[2] / 'godot'; T = Path(os.environ.get('ANDROID_TOOLS', Path.home() / 'godot-android')); S = T / 'stage'
JAVA = Path(os.environ.get('JAVA_HOME') or max(Path('C:/Program Files/Java').glob('jdk*')))
LITE = set(re.findall(r'"(\w+)"', re.search(r'const LITE := \[(.*?)\]', (G / 'gfx.gd').read_text('utf8'))[1]))
SKIP = {'.godot', 'shots', 'tests', 'tools'}

def run(*a, **k):
    p = subprocess.run([str(x) for x in a], text=True, encoding='utf8', errors='replace', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **k)
    if p.returncode: print(p.stdout[-6000:]); sys.exit(f'failed: {a[0]}')
    return p.stdout

S.mkdir(parents=True, exist_ok=True); want = set()
for d, ds, fs in os.walk(G):
    ds[:] = [x for x in ds if x not in SKIP]
    for f in fs:
        a = Path(d) / f; r = a.relative_to(G); b = S / r
        q = r.parent / 'half' / f.replace('.import', '')
        if r.parent.name != 'half' and (G / q).exists(): continue          # a tablet always takes the half size one (Room.light, Room._file): the other would only lie there
        want.add(r); data = a.read_bytes()
        if f.endswith('.import') and 'planets' in r.parts and 'low' not in r.parts:
            data = re.sub(rb'process/size_limit=\d+', b'process/size_limit=4096', data)          # longest side of a map on a tablet
        if f.endswith('.gdshader') and f[:-9] in LITE: data = b'#define LITE\n' + data          # the lighter surfaces, compiled into the package
        if f == 'project.godot': data = data.replace(b'textures/vram_compression/import_etc2_astc=true', b'textures/vram_compression/import_etc2_astc=true\ntextures/vram_compression/import_s3tc_bptc=false')
        if b.exists() and f.endswith('.import') and (b.parent / (f + '.src')).exists() and (b.parent / (f + '.src')).read_bytes() == data: continue
        if b.exists() and not f.endswith('.import') and b.read_bytes() == data: continue
        b.parent.mkdir(parents=True, exist_ok=True); b.write_bytes(data)
        if f.endswith('.import'): (b.parent / (f + '.src')).write_bytes(data)
for b in [x for x in S.rglob('*') if x.is_file() and '.godot' not in x.parts]:       # gone from the game: gone from the copy
    r = b.relative_to(S)
    if r not in want and not r.name.endswith('.src') and r.name != 'export_presets.cfg' and not r.name.startswith('icon_'): b.unlink()
for i in Path(__file__).parent.glob('icon_*.png'): shutil.copy(i, S / i.name)
code = int(time.time() // 60 - 29_000_000); name = time.strftime('%Y.%m.%d')
(S / 'export_presets.cfg').write_text(Path(__file__).with_name('presets.cfg').read_text('utf8').replace('@TOOLS@', T.as_posix()).replace('@CODE@', str(code)).replace('@NAME@', name), 'utf8')

A = T / 'appdata'; ed = A / 'Godot'; ed.mkdir(parents=True, exist_ok=True)              # settings of its own: the user's editor stays as it is
(ed / 'editor_settings-4.7.tres').write_text('[gd_resource type="EditorSettings" format=3]\n\n[resource]\nexport/android/android_sdk_path = "%s"\nexport/android/java_sdk_path = "%s"\n' % ((T / 'sdk').as_posix(), JAVA.as_posix()), 'utf8')
key = T / 'test.keystore'
if not key.exists(): run(JAVA / 'bin/keytool.exe', '-genkeypair', '-keystore', key, '-storepass', 'android', '-keypass', 'android', '-alias', 'androiddebugkey', '-keyalg', 'RSA', '-keysize', '2048', '-validity', '10000', '-dname', 'CN=Android Debug,O=Android,C=US')
env = dict(os.environ, APPDATA=str(A)); env |= {f'GODOT_ANDROID_KEYSTORE_{k}_{n}': v for k in ('DEBUG', 'RELEASE') for n, v in (('PATH', key.as_posix()), ('USER', 'androiddebugkey'), ('PASSWORD', 'android'))}
godot = shutil.which('godot'); t = time.time()
log = run(godot, '--headless', '--path', S, '--import', env=env); print('import %.0f s' % (time.time() - t)); print('\n'.join(x for x in log.splitlines() if 'ERROR' in x)[:1500]); t = time.time()
if os.environ.get('PACK'): show = run(godot, '--position', '6000,6000', '--path', S, '--export-pack', 'Android', os.environ['PACK'], env=env); print('\n'.join(x for x in show.splitlines() if 'ERROR' in x)[:1500]); sys.exit()          # for tools/launcher
out = Path(sys.argv[1] if len(sys.argv) > 1 else T / 'space-warship.apk').resolve()
log = run(godot, '--position', '6000,6000', '--path', S, '--export-release', 'Android', out, env=env); print('export %.0f s' % (time.time() - t)); print('\n'.join(x for x in log.splitlines() if 'ERROR' in x or 'WARN' in x)[:3000])
B = T / 'sdk/build-tools/35.0.1'
print(run('cmd', '/c', B / 'apksigner.bat', 'verify', '--verbose', out, env=dict(env, JAVA_HOME=str(JAVA)))[:400]); print(run(B / 'aapt2.exe', 'dump', 'badging', out)[:900]); print(out, out.stat().st_size >> 20, 'MB')
