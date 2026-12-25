// The Windows installer and (with UNINSTALL defined) its uninstaller. Built by setup.py with the compiler every Windows has.   Setup.exe [/S] [/D=folder] [/NODESKTOP]   Uninstall.exe [/S] [/ALL]
using System; using System.Collections.Generic; using System.Diagnostics; using System.Drawing; using System.Drawing.Drawing2D; using System.IO; using System.IO.Compression; using System.Linq; using System.Reflection; using System.Runtime.InteropServices; using System.Runtime.InteropServices.ComTypes; using System.Text; using System.Threading; using System.Threading.Tasks; using System.Windows.Forms; using Microsoft.Win32;
[assembly: AssemblyTitle("함선 전투 설치")][assembly: AssemblyProduct("함선 전투")][assembly: AssemblyVersion(Ver.N)][assembly: AssemblyFileVersion(Ver.N)]

static class App {
    public const string NAME = "함선 전투", KEY = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\SpaceWarship", EXE = "SpaceWarship.exe", UN = "Uninstall.exe";
    public static readonly string[] FILES = { EXE, UN, "icon.ico", "GODOT_LICENSE.txt", "읽어주세요.txt" };            // only these are ever taken away: the folder may be one the player had before
#if TEST
    public static string User { get { return Environment.GetEnvironmentVariable("SHIP_USER") ?? "Z:\\none"; } }                          // tests stay away from the player's journeys
#else
    public static string User { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Godot", "app_userdata", NAME); } }
#endif
    public static string Data { get { return Path.Combine(User, "data"); } }
    public static string Self { get { return Path.Combine(User, "launcher"); } }                       // a launcher that renewed itself where its own folder was locked
    public static string Desk { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), NAME + ".lnk"); } }
    public static string Menu { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), NAME + ".lnk"); } }
    public static string Installed() { using (var k = Registry.CurrentUser.OpenSubKey(KEY)) return k == null ? null : k.GetValue("InstallLocation") as string; }
    public static bool Running(string dir) {
        foreach (var p in Process.GetProcesses()) using (p) try { string f = p.MainModule.FileName; if (Same(f, Path.Combine(dir, EXE)) || f.StartsWith(Data + "\\", StringComparison.OrdinalIgnoreCase) || f.StartsWith(Self + "\\", StringComparison.OrdinalIgnoreCase)) return true; } catch (Exception) { }
        return false;
    }
    public static bool Same(string a, string b) { return string.Equals(Path.GetFullPath(a), Path.GetFullPath(b), StringComparison.OrdinalIgnoreCase); }
    public static Stream Res(string n) { return Assembly.GetExecutingAssembly().GetManifestResourceStream(n); }

    [STAThread] static int Main(string[] a) {
        bool quiet = a.Contains("/S", StringComparer.OrdinalIgnoreCase); Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
        try {
#if UNINSTALL
            string at = a.Where(x => x.StartsWith("/AT=")).Select(x => x.Substring(4)).FirstOrDefault(); bool all = a.Contains("/ALL");
            if (at == null) {                                                          // a program cannot delete itself: a copy in the temporary folder does the work
                string me = Application.ExecutablePath, t = Path.Combine(Path.GetTempPath(), "SpaceWarship-" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".exe"); File.Copy(me, t);
                var p = Process.Start(new ProcessStartInfo(t, "\"/AT=" + Path.GetDirectoryName(me) + "\"" + (quiet ? " /S" : "") + (all ? " /ALL" : "")) { UseShellExecute = false }); return 0;
            }
            if (quiet) { for (int i = 0; i < 20 && Running(at); i++) Thread.Sleep(250); Remover.Go(at, all); return 0; }
            Application.Run(new Remover(at)); return 0;
#else
            string dir = a.Where(x => x.StartsWith("/D=")).Select(x => x.Substring(3)).FirstOrDefault() ?? Installed() ?? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "SpaceWarship");
            if (quiet) { if (Running(dir)) return 2; Installer.Go(dir, !a.Contains("/NODESKTOP"), x => { }); return 0; }
            Application.Run(new Installer(dir)); return 0;
#endif
        } catch (Exception e) { if (!quiet) MessageBox.Show(e.Message, NAME, MessageBoxButtons.OK, MessageBoxIcon.Error); return 1; }
    }
}

[ComImport, Guid("00021401-0000-0000-C000-000000000046")] class ShellLink { }
[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")] interface IShellLinkW {
    void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder f, int n, IntPtr d, uint fl); void GetIDList(out IntPtr p); void SetIDList(IntPtr p); void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n); void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string s);
    void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n); void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string s); void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n); void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string s);
    void GetHotkey(out short k); void SetHotkey(short k); void GetShowCmd(out int c); void SetShowCmd(int c); void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder s, int n, out int i); void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string s, int i);
    void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string s, uint r); void Resolve(IntPtr h, uint f); void SetPath([MarshalAs(UnmanagedType.LPWStr)] string s);
}

class Page : Form {                                                                      // the look of the launcher: the scene behind the game's menu, words on the left
    protected readonly Label word = new Label(); protected readonly Button go = new Button(), no = new Button(); protected readonly float S; Image back; protected double part = -1; protected static readonly Color BLUE = Color.FromArgb(125, 207, 255), INK = Color.FromArgb(222, 230, 238);
    protected int U(double x) { return (int)Math.Round(x * S); }
    protected Page(string title) {
        using (var g = Graphics.FromHwnd(IntPtr.Zero)) S = g.DpiX / 96f;
        Text = title; AutoScaleMode = AutoScaleMode.None; ClientSize = new Size(U(820), U(461)); FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen; BackColor = Color.Black; ForeColor = INK; DoubleBuffered = true; Font = new Font("Malgun Gothic", 10f);
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }
        back = new Bitmap(ClientSize.Width, ClientSize.Height); using (var s = App.Res("back.jpg")) using (var im = Image.FromStream(s)) using (var g = Graphics.FromImage(back)) {
            g.InterpolationMode = InterpolationMode.HighQualityBicubic; float k = Math.Max(back.Width / (float)im.Width, back.Height / (float)im.Height); g.DrawImage(im, (back.Width - im.Width * k) / 2, (back.Height - im.Height * k) / 2, im.Width * k, im.Height * k);
            using (var b = new LinearGradientBrush(new Rectangle(0, 0, U(560), back.Height), Color.FromArgb(235, 0, 0, 0), Color.FromArgb(0, 0, 0, 0), 0f)) g.FillRectangle(b, 0, 0, U(559), back.Height);
            using (var f = new Font("Malgun Gothic", 23f, FontStyle.Bold)) g.DrawString(App.NAME, f, Brushes.White, U(46), U(74)); }
        BackgroundImage = back; BackgroundImageLayout = ImageLayout.None;
        Put(word, 50, 134, 400, 76); Press(go, 50, 372, 190, true); Press(no, 250, 372, 110, false);
    }
    protected void Put(Control c, int x, int y, int w, int h) { c.SetBounds(U(x), U(y), U(w), U(h)); c.BackColor = Color.Transparent; Controls.Add(c); }
    protected void Press(Button b, int x, int y, int w, bool main) { b.SetBounds(U(x), U(y), U(w), U(40)); b.FlatStyle = FlatStyle.Flat; b.FlatAppearance.BorderSize = 0; b.BackColor = main ? BLUE : Color.FromArgb(44, 50, 58); b.ForeColor = main ? Color.FromArgb(5, 15, 25) : INK; if (main) b.Font = new Font(Font, FontStyle.Bold); Controls.Add(b); }
    protected void Show(double p) { part = p; Invalidate(new Rectangle(U(50), U(340), U(330), U(8))); }
    protected override void OnPaint(PaintEventArgs e) { base.OnPaint(e); if (part < 0) return; using (var a = new SolidBrush(Color.FromArgb(60, 255, 255, 255))) e.Graphics.FillRectangle(a, U(50), U(342), U(310), U(4)); using (var b = new SolidBrush(BLUE)) e.Graphics.FillRectangle(b, U(50), U(342), (int)(U(310) * Math.Min(1, part)), U(4)); }
#if TEST
    protected override void OnShown(EventArgs e) { base.OnShown(e); string f = Environment.GetEnvironmentVariable("SHIP_SHOT"); if (f == null) return; Location = new Point(6000, 6000); var t = new System.Windows.Forms.Timer { Interval = 400 }; int n = 0; t.Tick += (s, x) => { using (var b = new Bitmap(Width, Height)) { DrawToBitmap(b, new Rectangle(0, 0, Width, Height)); b.Save(f + n + ".png"); } if (++n == 1) go.PerformClick(); if (n > 12) Close(); }; t.Start(); }
#endif
}

#if !UNINSTALL
class Installer : Page {
    string dir; readonly Label where = new Label(); readonly Button pick = new Button(); readonly CheckBox desk = new CheckBox(); bool busy, done;
    public Installer(string d) : base(App.NAME + " 설치") {
        dir = d; bool again = App.Installed() != null; word.Text = (again ? "이미 설치되어 있습니다. 새 버전으로 바꿉니다." : "이 컴퓨터에 게임을 설치합니다.") + "\n처음 켤 때 게임 데이터 1.6 GB를 내려받습니다."; word.Font = new Font(Font.FontFamily, 10.5f);
        Put(where, 50, 236, 250, 40); where.AutoEllipsis = true; where.Text = "설치 위치\n" + dir; Press(pick, 306, 238, 62, false); pick.Height = U(32); pick.Text = "변경"; pick.Visible = !again;
        Put(desk, 50, 290, 300, 28); desk.Text = "바탕 화면에 바로가기 만들기"; desk.Checked = !again || File.Exists(App.Desk); go.Text = "설치"; no.Text = "취소"; AcceptButton = go; CancelButton = no;
        pick.Click += (s, e) => { using (var f = new FolderBrowserDialog { Description = "설치할 위치를 고르세요. 그 안에 SpaceWarship 폴더를 만듭니다." }) if (f.ShowDialog(this) == DialogResult.OK) { dir = Path.Combine(f.SelectedPath, "SpaceWarship"); where.Text = "설치 위치\n" + dir; } };
        no.Click += (s, e) => Close(); go.Click += async (s, e) => { if (done) { Process.Start(new ProcessStartInfo(Path.Combine(dir, App.EXE)) { WorkingDirectory = dir, UseShellExecute = false }); Close(); return; } await Work(); };
        FormClosing += (s, e) => { if (busy) e.Cancel = true; };
    }
    async Task Work() {
        if (App.Running(dir)) { MessageBox.Show(this, "게임이 켜져 있습니다. 게임을 끈 뒤 다시 눌러 주세요.", App.NAME); return; }
        try { long free = new DriveInfo(Path.GetPathRoot(App.User)).AvailableFreeSpace; if (!File.Exists(Path.Combine(App.Data, "list.json")) && free < 3L << 30 && MessageBox.Show(this, "게임 데이터가 들어갈 " + Path.GetPathRoot(App.User) + " 드라이브에 약 3 GB가 필요한데 " + (free / 1e9).ToString("0.0") + " GB만 남았습니다. 그래도 설치할까요?", App.NAME, MessageBoxButtons.YesNo) != DialogResult.Yes) return; } catch (ArgumentException) { } catch (IOException) { }
        busy = true; go.Enabled = no.Enabled = false; where.Visible = pick.Visible = desk.Visible = false; word.Text = "설치하고 있습니다"; Show(0); string bad = null; bool icon = desk.Checked;
        try { await Task.Run(() => Go(dir, icon, p => BeginInvoke((Action)(() => Show(p))))); } catch (Exception e) { bad = e.Message; }
        busy = false; go.Enabled = no.Enabled = true;
        if (bad != null) { Show(-1); where.Visible = pick.Visible = desk.Visible = true; word.Text = "설치하지 못했습니다.\n" + bad; go.Text = "다시 시도"; return; }
        done = true; Show(-1); word.Text = "설치했습니다.\n시작 메뉴에서 '" + App.NAME + "'를 찾을 수 있습니다."; go.Text = "게임 시작"; no.Text = "닫기";
    }
    static void Link(string at, string dir) {
        var l = (IShellLinkW)new ShellLink(); l.SetPath(Path.Combine(dir, App.EXE)); l.SetWorkingDirectory(dir); l.SetIconLocation(Path.Combine(dir, "icon.ico"), 0); l.SetDescription(App.NAME); Directory.CreateDirectory(Path.GetDirectoryName(at)); ((IPersistFile)l).Save(at, true);
    }
    public static void Go(string dir, bool desk, Action<double> tell) {
        Directory.CreateDirectory(dir); var fresh = new List<string>();
        try {
            using (var z = new ZipArchive(App.Res("game.zip"))) { double all = z.Entries.Sum(x => (double)x.Length), n = 0; var buf = new byte[1 << 20];
                foreach (var f in z.Entries.Where(x => x.Name != "")) { string to = Path.Combine(dir, f.Name); if (!App.FILES.Contains(f.Name)) throw new InvalidDataException(f.Name); fresh.Add(to); using (var i = f.Open()) using (var o = File.Create(to + ".new")) for (int k; (k = i.Read(buf, 0, buf.Length)) > 0; tell((n += k) / all)) o.Write(buf, 0, k); } }
            foreach (var r in new[] { App.UN, "icon.ico" }) { string to = Path.Combine(dir, r); fresh.Add(to); using (var i = App.Res(r)) using (var o = File.Create(to + ".new")) i.CopyTo(o); }
            foreach (var f in fresh) { if (File.Exists(f)) File.Replace(f + ".new", f, null); else File.Move(f + ".new", f); }             // the old game stays whole until everything is there
        } finally { foreach (var f in fresh) if (File.Exists(f + ".new")) File.Delete(f + ".new"); }
        Link(App.Menu, dir); if (desk) Link(App.Desk, dir); string un = "\"" + Path.Combine(dir, App.UN) + "\"";
        using (var k = Registry.CurrentUser.CreateSubKey(App.KEY)) { k.SetValue("DisplayName", App.NAME); k.SetValue("DisplayVersion", Ver.N); k.SetValue("Publisher", "gamparda"); k.SetValue("DisplayIcon", Path.Combine(dir, "icon.ico")); k.SetValue("InstallLocation", dir); k.SetValue("UninstallString", un); k.SetValue("QuietUninstallString", un + " /S"); k.SetValue("URLInfoAbout", "https://github.com/gamparda/space-warship"); k.SetValue("NoModify", 1); k.SetValue("NoRepair", 1); k.SetValue("EstimatedSize", (int)(App.FILES.Select(f => Path.Combine(dir, f)).Where(File.Exists).Sum(f => new FileInfo(f).Length) / 1024)); }
    }
}
#else
class Remover : Page {
    bool busy, done;
    public Remover(string dir) : base(App.NAME + " 제거") {
        word.Text = "게임과 내려받은 데이터를 지웁니다."; word.Font = new Font(Font.FontFamily, 10.5f); var all = new CheckBox { Text = "여행 기록과 설정도 지우기\n(되돌릴 수 없습니다)" }; Put(all, 50, 284, 260, 44); go.Text = "제거"; no.Text = "취소"; CancelButton = no; no.Click += (s, e) => Close(); FormClosing += (s, e) => { if (busy) e.Cancel = true; };
        go.Click += async (s, e) => {
            if (done) { Close(); return; } if (App.Running(dir)) { MessageBox.Show(this, "게임이 켜져 있습니다. 게임을 끈 뒤 다시 눌러 주세요.", App.NAME); return; }
            bool a = all.Checked; busy = true; go.Enabled = no.Enabled = all.Visible = false; word.Text = "지우고 있습니다"; string bad = null; try { await Task.Run(() => Go(dir, a)); } catch (Exception x) { bad = x.Message; }
            busy = false; go.Enabled = true; if (bad != null) { no.Enabled = all.Visible = true; word.Text = "다 지우지 못했습니다.\n" + bad; go.Text = "다시 시도"; return; }
            done = true; no.Visible = false; go.Text = "닫기"; word.Text = a ? "모두 지웠습니다." : "지웠습니다.\n여행 기록과 설정은 남겨 두었습니다.";
        };
    }
    public static void Go(string dir, bool all) {
        if (App.Running(dir)) throw new IOException("게임이 켜져 있습니다.");
        string reg = App.Installed(); bool mine = reg != null && App.Same(reg, dir);
        for (int i = 0; ; i++) try { foreach (var f in App.FILES) File.Delete(Path.Combine(dir, f)); break; } catch (Exception) { if (i > 15) throw; Thread.Sleep(200); }        // the first uninstaller may still be closing
        if (Directory.Exists(App.Data)) Directory.Delete(App.Data, true); if (Directory.Exists(App.Self)) Directory.Delete(App.Self, true); File.Delete(Path.Combine(dir, App.EXE + ".old")); if (all && Directory.Exists(App.User)) Directory.Delete(App.User, true);
        if (Directory.Exists(dir) && !Directory.EnumerateFileSystemEntries(dir).Any()) Directory.Delete(dir);
        if (mine) { File.Delete(App.Desk); File.Delete(App.Menu); Registry.CurrentUser.DeleteSubKeyTree(App.KEY, false); }
    }
}
#endif
