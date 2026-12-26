"""Run a program on a Windows desktop of its own, where it can take neither the pointer nor the keyboard from whoever is at the computer.
   python aside.py SECONDS PROGRAM ARGS…     output and exit code are passed on; after SECONDS the program is stopped (124)"""
import ctypes, msvcrt, os, shutil, subprocess, sys, tempfile
os.environ.setdefault("SHIP_SAVES", tempfile.mkdtemp(prefix="shiptest"))          # a test never writes over the voyages of whoever plays here
os.environ.setdefault("SHIP_KEY", "asidetest%011d" % os.getpid())
from ctypes import wintypes as w
k = ctypes.WinDLL("kernel32", use_last_error=True); u = ctypes.WinDLL("user32", use_last_error=True)
class SI(ctypes.Structure): _fields_ = [("cb", w.DWORD), ("r", w.LPWSTR), ("desk", w.LPWSTR), ("title", w.LPWSTR), *[(n, w.DWORD) for n in ("x", "y", "xs", "ys", "xc", "yc", "fill", "flags")], ("show", w.WORD), ("r2", w.WORD), ("r3", ctypes.c_void_p), ("i", w.HANDLE), ("o", w.HANDLE), ("e", w.HANDLE)]
class PI(ctypes.Structure): _fields_ = [("p", w.HANDLE), ("t", w.HANDLE), ("pid", w.DWORD), ("tid", w.DWORD)]
u.CreateDesktopW.restype = w.HANDLE; u.CreateDesktopW.argtypes = [w.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p, w.DWORD, w.DWORD, ctypes.c_void_p]
k.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]; k.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]; k.TerminateProcess.argtypes = [w.HANDLE, w.UINT]; k.SetHandleInformation.argtypes = [w.HANDLE, w.DWORD, w.DWORD]
d = u.CreateDesktopW("shiptest", None, None, 0, 0x10000000, None)
if not d: sys.exit("no desktop: %d" % ctypes.get_last_error())
s = SI(); s.cb = ctypes.sizeof(s); s.desk = "WinSta0\\shiptest"; s.flags = 0x100; s.o = msvcrt.get_osfhandle(1); s.e = msvcrt.get_osfhandle(2)
for h in (s.o, s.e): k.SetHandleInformation(h, 1, 1)
p = PI(); line = ctypes.create_unicode_buffer(subprocess.list2cmdline([shutil.which(sys.argv[2]) or sys.argv[2]] + sys.argv[3:]))
if not k.CreateProcessW(None, line, None, None, True, 0, None, None, ctypes.byref(s), ctypes.byref(p)): sys.exit("not started: %d" % ctypes.get_last_error())
c = w.DWORD(124)
if k.WaitForSingleObject(p.p, int(float(sys.argv[1]) * 1000)): k.TerminateProcess(p.p, 124)
else: k.GetExitCodeProcess(p.p, ctypes.byref(c))
sys.exit(c.value)
