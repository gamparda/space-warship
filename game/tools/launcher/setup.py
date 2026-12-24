"""Makes SpaceWarship_Setup.exe out of SpaceWarship_Windows.zip.   python setup.py LAUNCHER_FOLDER [--test]   (--test: takes pictures of itself when SHIP_SHOT is set)"""
import os, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
from PIL import Image
L = Path(__file__).resolve().parent; R = Path(sys.argv[1]).resolve(); Z = R / 'SpaceWarship_Windows.zip'; test = '--test' in sys.argv; CSC = Path(os.environ['WINDIR']) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
OUT = R / ('SpaceWarship_Setup_test.exe' if test else 'SpaceWarship_Setup.exe'); made = zipfile.ZipFile(Z).getinfo('SpaceWarship/SpaceWarship.exe').date_time
MANIFEST = '''<?xml version="1.0" encoding="utf-8"?><assembly manifestVersion="1.0" xmlns="urn:schemas-microsoft-com:asm.v1"><trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo>
<compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application><supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/></application></compatibility><application xmlns="urn:schemas-microsoft-com:asm.v3"><windowsSettings><dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true</dpiAware><longPathAware xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">true</longPathAware></windowsSettings></application>
<dependency><dependentAssembly><assemblyIdentity type="win32" name="Microsoft.Windows.Common-Controls" version="6.0.0.0" processorArchitecture="*" publicKeyToken="6595b64144ccf1df" language="*"/></dependentAssembly></dependency></assembly>'''
with tempfile.TemporaryDirectory() as t:
    t = Path(t); Image.open(L.parent / 'android/icon_192.png').convert('RGBA').save(t / 'icon.ico', sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 192)]); Image.open(L / 'back.jpg').resize((1640, round(1640 * 1061 / 1924))).save(t / 'back.jpg', quality=88)
    (t / 'm.xml').write_text(MANIFEST, 'utf8'); (t / 'ver.cs').write_text('static class Ver { public const string N = "%d.%d.%d.%d"; }' % (*made[:3], made[3] * 60 + made[4]), 'utf8')
    def csc(out, res, *d):
        p = subprocess.run([CSC, '/nologo', '/codepage:65001', '/target:winexe', '/platform:x64', '/optimize+', f'/out:{out}', f'/win32icon:{t / "icon.ico"}', f'/win32manifest:{t / "m.xml"}', *(f'/r:{x}.dll' for x in ('System.IO.Compression', 'System.Windows.Forms', 'System.Drawing', 'System.Core')), *(f'/res:{f},{n}' for f, n in res), *(f'/define:{x}' for x in d), L / 'setup.cs', t / 'ver.cs'], capture_output=True, text=True, errors='replace')
        if p.returncode or 'warning' in p.stdout: print(p.stdout)
        if p.returncode: sys.exit('failed: csc')
    T = ['TEST'] if test else []; csc(t / 'Uninstall.exe', [(t / 'back.jpg', 'back.jpg')], 'UNINSTALL', *T); csc(OUT, [(t / 'back.jpg', 'back.jpg'), (t / 'icon.ico', 'icon.ico'), (t / 'Uninstall.exe', 'Uninstall.exe'), (Z, 'game.zip')], *T)
print(OUT, '%.0f MB' % (OUT.stat().st_size / 1e6))
