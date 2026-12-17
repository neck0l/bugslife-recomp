using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace BugsLifeBuilder
{
    internal sealed class RevisionInfo
    {
        public string Serial = "";
        public string Name = "";
        public string BootExe = "";
        public string RevisionDir = "";
        public string BiosStem = "";
        public string BiosFile = "";
        public string BiosSha256 = "";
        public string DefaultOutDir = "";
    }

    internal static class Program
    {
        [STAThread]
        private static int Main(string[] args)
        {
            if (args.Length > 0 && args[0] == "--detect")
            {
                return RunDetectCli(args);
            }
            if (args.Length > 0 && args[0] == "--self-test")
            {
                string repo = BuilderForm.FindRepoRoot();
                if (repo == null) { Console.WriteLine("ERROR: repository root not found"); return 1; }
                using (BuilderForm form = new BuilderForm())
                {
                    Console.WriteLine("repo=" + repo);
                }
                Console.WriteLine("BugsLifeBuilder self-test OK");
                return 0;
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new BuilderForm());
            return 0;
        }

        private static int RunDetectCli(string[] args)
        {
            string disc = null;
            string bios = null;
            for (int i = 1; i < args.Length; i++)
            {
                if (args[i] == "--disc" && i + 1 < args.Length) { disc = args[++i]; }
                else if (args[i] == "--bios" && i + 1 < args.Length) { bios = args[++i]; }
            }
            if (string.IsNullOrEmpty(disc))
            {
                Console.WriteLine("usage: BugsLifeBuilder.exe --detect --disc <file> [--bios <file>]");
                return 2;
            }
            try
            {
                string repo = BuilderForm.FindRepoRoot();
                if (repo == null)
                {
                    Console.WriteLine("ERROR: repository root not found");
                    return 1;
                }
                RevisionInfo info = BuilderForm.DetectRevisionSync(repo, disc, false, null);
                Console.WriteLine("serial=" + info.Serial);
                Console.WriteLine("name=" + info.Name);
                Console.WriteLine("boot=" + info.BootExe);
                Console.WriteLine("bios_file=" + info.BiosFile);
                Console.WriteLine("bios_sha256=" + info.BiosSha256);
                Console.WriteLine("out_dir=" + info.DefaultOutDir);
                if (!string.IsNullOrEmpty(bios))
                {
                    bool ok = BuilderForm.BiosMatches(bios, info);
                    Console.WriteLine("bios_match=" + (ok ? "true" : "false"));
                    if (!ok) return 3;
                }
                return 0;
            }
            catch (Exception ex)
            {
                Console.WriteLine(ex.Message.StartsWith("ERROR:") ? ex.Message : "ERROR: " + ex.Message);
                return 1;
            }
        }
    }

    internal sealed class BuilderForm : Form
    {
        private const string ToolchainReleasesUrl = "https://github.com/RetroPortingToolKit/RetroPorting-Toolchains/releases";
        private const string PythonDownloadsUrl = "https://www.python.org/downloads/";

        private readonly string _repoRoot;
        private string _pythonExe = "python";
        private string _pythonPrefix = "";

        private TextBox _discBox;
        private TextBox _biosBox;
        private Button _browseDisc;
        private Button _browseBios;
        private Label _detectedLabel;
        private Label _biosHintLabel;
        private Label _toolchainLabel;
        private LinkLabel _toolchainLink;
        private CheckBox _launchAfterCheck;
        private Button _buildButton;
        private Button _launchButton;
        private Button _cancelButton;
        private Label _statusLabel;
        private ProgressBar _progress;
        private TextBox _logBox;

        private RevisionInfo _detected;
        private string _detectedBiosState = "";
        private int _detectSeq;
        private bool _building;
        private bool _cancelRequested;
        private Process _buildProcess;
        private readonly object _logLock = new object();

        public BuilderForm()
        {
            _repoRoot = FindRepoRoot();
            BuildUi();
            ResolvePython();
            Shown += delegate { StartInitialChecks(); };
            FormClosing += OnFormClosing;
        }

        internal static string FindRepoRoot()
        {
            string dir = AppDomain.CurrentDomain.BaseDirectory;
            for (int i = 0; i < 6 && !string.IsNullOrEmpty(dir); i++)
            {
                if (File.Exists(Path.Combine(dir, "tools", "build.ps1")) &&
                    File.Exists(Path.Combine(dir, "tools", "revision_tool.py")) &&
                    Directory.Exists(Path.Combine(dir, "psxrecomp")))
                {
                    return dir.TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
                }
                DirectoryInfo parent = Directory.GetParent(dir);
                if (parent == null) break;
                dir = parent.FullName;
            }
            string cwd = Environment.CurrentDirectory;
            if (File.Exists(Path.Combine(cwd, "tools", "build.ps1")) &&
                File.Exists(Path.Combine(cwd, "tools", "revision_tool.py")))
            {
                return cwd;
            }
            return null;
        }

        private void BuildUi()
        {
            Text = "A Bug's Life - Local Builder & Launcher";
            Font = new Font("Segoe UI", 9F, FontStyle.Regular, GraphicsUnit.Point);
            ClientSize = new Size(900, 680);
            MinimumSize = new Size(780, 560);
            StartPosition = FormStartPosition.CenterScreen;
            AllowDrop = true;
            AutoScaleMode = AutoScaleMode.Font;

            TableLayoutPanel root = new TableLayoutPanel();
            root.Dock = DockStyle.Fill;
            root.ColumnCount = 1;
            root.RowCount = 5;
            root.Padding = new Padding(12);
            root.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            root.RowStyles.Add(new RowStyle(SizeType.Percent, 100F));
            root.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            Controls.Add(root);

            Panel header = new Panel();
            header.Dock = DockStyle.Top;
            header.AutoSize = true;
            header.Padding = new Padding(0, 0, 0, 8);
            Label title = new Label();
            title.Text = "A Bug's Life - Local Builder & Launcher";
            title.Font = new Font("Segoe UI", 14F, FontStyle.Bold, GraphicsUnit.Point);
            title.AutoSize = true;
            title.Location = new Point(0, 0);
            Label subtitle = new Label();
            subtitle.Text = "Builds and launches the game locally from your own disc and retail BIOS files. No game code, disc assets, or BIOS data is bundled.";
            subtitle.AutoSize = true;
            subtitle.ForeColor = Color.DimGray;
            subtitle.Location = new Point(2, 30);
            header.Controls.Add(title);
            header.Controls.Add(subtitle);
            root.Controls.Add(header, 0, 0);

            GroupBox filesGroup = new GroupBox();
            filesGroup.Text = "1. Select your disc and retail BIOS";
            filesGroup.Dock = DockStyle.Top;
            filesGroup.AutoSize = true;
            filesGroup.Padding = new Padding(10, 6, 10, 8);
            TableLayoutPanel filesGrid = new TableLayoutPanel();
            filesGrid.Dock = DockStyle.Top;
            filesGrid.AutoSize = true;
            filesGrid.ColumnCount = 3;
            filesGrid.RowCount = 4;
            filesGrid.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
            filesGrid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
            filesGrid.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
            filesGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            filesGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            filesGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            filesGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));

            Label discLabel = new Label();
            discLabel.Text = "Disc (.cue / .chd)";
            discLabel.AutoSize = true;
            discLabel.Anchor = AnchorStyles.Left;
            _discBox = new TextBox();
            _discBox.Dock = DockStyle.Fill;
            _discBox.Margin = new Padding(6, 3, 6, 3);
            _browseDisc = new Button();
            _browseDisc.Text = "Disc...";
            _browseDisc.AutoSize = true;
            _browseDisc.Click += OnBrowseDisc;
            filesGrid.Controls.Add(discLabel, 0, 0);
            filesGrid.Controls.Add(_discBox, 1, 0);
            filesGrid.Controls.Add(_browseDisc, 2, 0);

            Label biosLabel = new Label();
            biosLabel.Text = "BIOS (.bin)";
            biosLabel.AutoSize = true;
            biosLabel.Anchor = AnchorStyles.Left;
            _biosBox = new TextBox();
            _biosBox.Dock = DockStyle.Fill;
            _biosBox.Margin = new Padding(6, 3, 6, 3);
            _browseBios = new Button();
            _browseBios.Text = "BIOS...";
            _browseBios.AutoSize = true;
            _browseBios.Click += OnBrowseBios;
            filesGrid.Controls.Add(biosLabel, 0, 1);
            filesGrid.Controls.Add(_biosBox, 1, 1);
            filesGrid.Controls.Add(_browseBios, 2, 1);

            Label detectedCaption = new Label();
            detectedCaption.Text = "Detected";
            detectedCaption.AutoSize = true;
            detectedCaption.Anchor = AnchorStyles.Left;
            _detectedLabel = new Label();
            _detectedLabel.Text = "Select a disc to detect the revision.";
            _detectedLabel.AutoSize = true;
            _detectedLabel.Margin = new Padding(6, 6, 6, 3);
            filesGrid.Controls.Add(detectedCaption, 0, 2);
            filesGrid.Controls.Add(_detectedLabel, 1, 2);
            filesGrid.SetColumnSpan(_detectedLabel, 2);

            _biosHintLabel = new Label();
            _biosHintLabel.Text = "Supported: SLUS-01538 (USA Rerelease), SCES-01489 (Europe PAL), SCUS-94288 (USA Original). SCPH-5501 for both USA releases; SCPH-5502/5552 for Europe PAL.";
            _biosHintLabel.AutoSize = true;
            _biosHintLabel.ForeColor = Color.DimGray;
            _biosHintLabel.Margin = new Padding(0, 6, 0, 0);
            filesGrid.Controls.Add(_biosHintLabel, 0, 3);
            filesGrid.SetColumnSpan(_biosHintLabel, 3);
            filesGroup.Controls.Add(filesGrid);
            root.Controls.Add(filesGroup, 0, 1);

            GroupBox actionGroup = new GroupBox();
            actionGroup.Text = "2. Build and launch";
            actionGroup.Dock = DockStyle.Top;
            actionGroup.AutoSize = true;
            actionGroup.Padding = new Padding(10, 6, 10, 8);
            TableLayoutPanel actionGrid = new TableLayoutPanel();
            actionGrid.Dock = DockStyle.Top;
            actionGrid.AutoSize = true;
            actionGrid.ColumnCount = 2;
            actionGrid.RowCount = 3;
            actionGrid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
            actionGrid.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
            actionGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            actionGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            actionGrid.RowStyles.Add(new RowStyle(SizeType.AutoSize));

            FlowLayoutPanel toolPanel = new FlowLayoutPanel();
            toolPanel.Dock = DockStyle.Fill;
            toolPanel.AutoSize = true;
            toolPanel.WrapContents = false;
            _toolchainLabel = new Label();
            _toolchainLabel.Text = "Toolchain: checking...";
            _toolchainLabel.AutoSize = true;
            _toolchainLabel.Margin = new Padding(0, 4, 8, 0);
            _toolchainLink = new LinkLabel();
            _toolchainLink.Text = "Official toolchain releases";
            _toolchainLink.AutoSize = true;
            _toolchainLink.Margin = new Padding(0, 4, 0, 0);
            _toolchainLink.LinkClicked += delegate { OpenUrl(ToolchainReleasesUrl); };
            toolPanel.Controls.Add(_toolchainLabel);
            toolPanel.Controls.Add(_toolchainLink);
            actionGrid.Controls.Add(toolPanel, 0, 0);
            actionGrid.SetColumnSpan(toolPanel, 2);

            _launchAfterCheck = new CheckBox();
            _launchAfterCheck.Text = "Launch the game automatically after a successful build";
            _launchAfterCheck.Checked = true;
            _launchAfterCheck.AutoSize = true;
            _launchAfterCheck.Margin = new Padding(0, 3, 0, 3);
            actionGrid.Controls.Add(_launchAfterCheck, 0, 1);
            actionGrid.SetColumnSpan(_launchAfterCheck, 2);

            FlowLayoutPanel buttonPanel = new FlowLayoutPanel();
            buttonPanel.Dock = DockStyle.Right;
            buttonPanel.AutoSize = true;
            buttonPanel.FlowDirection = FlowDirection.RightToLeft;
            buttonPanel.WrapContents = false;
            _cancelButton = new Button();
            _cancelButton.Text = "Cancel";
            _cancelButton.Width = 90;
            _cancelButton.Height = 32;
            _cancelButton.Enabled = false;
            _cancelButton.Click += OnCancelClick;
            _launchButton = new Button();
            _launchButton.Text = "Launch Game";
            _launchButton.Width = 110;
            _launchButton.Height = 32;
            _launchButton.Enabled = false;
            _launchButton.Click += delegate { LaunchStagedGame(true); };
            _buildButton = new Button();
            _buildButton.Text = "Build && Launch";
            _buildButton.Width = 140;
            _buildButton.Height = 32;
            _buildButton.Click += OnBuildClick;
            buttonPanel.Controls.Add(_cancelButton);
            buttonPanel.Controls.Add(_launchButton);
            buttonPanel.Controls.Add(_buildButton);
            actionGrid.Controls.Add(buttonPanel, 0, 2);
            actionGrid.SetColumnSpan(buttonPanel, 2);
            actionGroup.Controls.Add(actionGrid);
            root.Controls.Add(actionGroup, 0, 2);

            GroupBox logGroup = new GroupBox();
            logGroup.Text = "Build log";
            logGroup.Dock = DockStyle.Fill;
            logGroup.Padding = new Padding(8, 6, 8, 8);
            _logBox = new TextBox();
            _logBox.Dock = DockStyle.Fill;
            _logBox.Multiline = true;
            _logBox.ReadOnly = true;
            _logBox.ScrollBars = ScrollBars.Both;
            _logBox.WordWrap = false;
            _logBox.Font = new Font("Consolas", 9F, FontStyle.Regular, GraphicsUnit.Point);
            _logBox.BackColor = Color.FromArgb(250, 250, 250);
            logGroup.Controls.Add(_logBox);
            root.Controls.Add(logGroup, 0, 3);

            TableLayoutPanel bottom = new TableLayoutPanel();
            bottom.Dock = DockStyle.Bottom;
            bottom.AutoSize = true;
            bottom.ColumnCount = 1;
            bottom.RowCount = 2;
            bottom.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
            bottom.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            bottom.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            bottom.Margin = new Padding(0, 6, 0, 0);
            _statusLabel = new Label();
            _statusLabel.Text = _repoRoot == null ? "Repository root not found. Keep BugsLifeBuilder.exe inside the repository dist_builder folder." : "Ready.";
            _statusLabel.AutoSize = true;
            _statusLabel.AutoEllipsis = true;
            _statusLabel.Dock = DockStyle.Fill;
            _progress = new ProgressBar();
            _progress.Dock = DockStyle.Fill;
            _progress.Minimum = 0;
            _progress.Maximum = 100;
            _progress.Value = 0;
            _progress.Height = 18;
            bottom.Controls.Add(_statusLabel, 0, 0);
            bottom.Controls.Add(_progress, 0, 1);
            root.Controls.Add(bottom, 0, 4);

            _discBox.Leave += delegate { StartDetectAsync(); };
            _biosBox.Leave += delegate { ValidateBiosAndRefresh(); };
            _discBox.TextChanged += delegate { _detected = null; _detectedBiosState = ""; };
            _biosBox.TextChanged += delegate { _detectedBiosState = ""; };
            DragEnter += OnDragEnter;
            DragDrop += OnDragDrop;
            if (_repoRoot == null)
            {
                _buildButton.Enabled = false;
                _browseDisc.Enabled = false;
                _browseBios.Enabled = false;
            }
        }

        internal static bool BiosMatches(string biosPath, RevisionInfo info)
        {
            if (info == null || string.IsNullOrEmpty(info.BiosSha256) || !File.Exists(biosPath)) return false;
            using (FileStream fs = File.OpenRead(biosPath))
            using (SHA256 sha = SHA256.Create())
            {
                byte[] hash = sha.ComputeHash(fs);
                StringBuilder sb = new StringBuilder();
                foreach (byte b in hash) sb.Append(b.ToString("x2"));
                return string.Equals(sb.ToString(), info.BiosSha256, StringComparison.OrdinalIgnoreCase);
            }
        }

        private static string QuoteArg(string value)
        {
            if (value == null) return "\"\"";
            return "\"" + value.Replace("\"", "\\\"") + "\"";
        }

        private static ProcessStartInfo HiddenPsi(string fileName, string arguments)
        {
            ProcessStartInfo psi = new ProcessStartInfo();
            psi.FileName = fileName;
            psi.Arguments = arguments;
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            psi.RedirectStandardOutput = true;
            psi.RedirectStandardError = true;
            psi.StandardOutputEncoding = Encoding.UTF8;
            psi.StandardErrorEncoding = Encoding.UTF8;
            return psi;
        }

        private void ResolvePython()
        {
            if (TestPython("python", "")) { _pythonExe = "python"; _pythonPrefix = ""; return; }
            if (TestPython("py", "-3")) { _pythonExe = "py"; _pythonPrefix = "-3"; return; }
            _pythonExe = "python";
            _pythonPrefix = "";
        }

        private static bool TestPython(string exe, string prefix)
        {
            try
            {
                ProcessStartInfo psi = new ProcessStartInfo();
                psi.FileName = exe;
                psi.Arguments = (prefix + " --version").Trim();
                psi.UseShellExecute = false;
                psi.CreateNoWindow = true;
                psi.RedirectStandardOutput = true;
                psi.RedirectStandardError = true;
                using (Process p = Process.Start(psi))
                {
                    p.WaitForExit(5000);
                    return p.HasExited && p.ExitCode == 0;
                }
            }
            catch { return false; }
        }

        private string PythonArgs(string toolArgs)
        {
            return (_pythonPrefix + " " + toolArgs).Trim();
        }

        private void StartInitialChecks()
        {
            if (_repoRoot == null) return;
            ThreadPool.QueueUserWorkItem(delegate
            {
                string bin = ResolveToolchainSync();
                Ui(delegate
                {
                    if (bin != null)
                    {
                        _toolchainLabel.Text = "Toolchain: ready";
                        _toolchainLabel.ForeColor = Color.DarkGreen;
                    }
                    else
                    {
                        _toolchainLabel.Text = "Toolchain: not found (will download the official pack on Build && Launch)";
                        _toolchainLabel.ForeColor = Color.DarkOrange;
                    }
                });
            });
        }

        private string ResolveToolchainSync()
        {
            try
            {
                string tool = Path.Combine(_repoRoot, "tools", "revision_tool.py");
                ProcessStartInfo psi = HiddenPsi(_pythonExe, PythonArgs(QuoteArg(tool) + " resolve-toolchain --repo " + QuoteArg(_repoRoot)));
                psi.WorkingDirectory = _repoRoot;
                using (Process p = Process.Start(psi))
                {
                    string stdout = p.StandardOutput.ReadToEnd();
                    p.StandardError.ReadToEnd();
                    p.WaitForExit(15000);
                    if (p.ExitCode != 0) return null;
                    foreach (string raw in stdout.Split('\n'))
                    {
                        string line = raw.Trim();
                        if (line.StartsWith("TOOLCHAIN_JSON="))
                        {
                            string json = line.Substring("TOOLCHAIN_JSON=".Length);
                            int idx = json.IndexOf("\"bin\"", StringComparison.Ordinal);
                            if (idx >= 0)
                            {
                                int q1 = json.IndexOf('"', idx + 5);
                                int q2 = q1 >= 0 ? json.IndexOf('"', q1 + 1) : -1;
                                if (q1 >= 0 && q2 > q1)
                                {
                                    string bin = json.Substring(q1 + 1, q2 - q1 - 1).Replace("\\\\", "\\");
                                    string cmake = Path.Combine(bin, "cmake.exe");
                                    if (File.Exists(cmake)) return bin;
                                }
                            }
                        }
                    }
                }
            }
            catch { }
            return null;
        }

        internal static RevisionInfo ParseDetectOutput(string stdout)
        {
            foreach (string raw in stdout.Split('\n'))
            {
                string line = raw.Trim();
                if (line.StartsWith("DETECT_JSON="))
                {
                    string json = line.Substring("DETECT_JSON=".Length);
                    RevisionInfo info = new RevisionInfo();
                    info.Serial = JsonValue(json, "Serial");
                    info.Name = JsonValue(json, "Name");
                    info.BootExe = JsonValue(json, "BootExe");
                    info.RevisionDir = JsonValue(json, "RevisionDir");
                    info.BiosStem = JsonValue(json, "BiosStem");
                    info.BiosFile = JsonValue(json, "BiosFile");
                    info.BiosSha256 = JsonValue(json, "BiosSha256");
                    info.DefaultOutDir = JsonValue(json, "DefaultOutDir");
                    if (info.Serial.Length > 0) return info;
                }
            }
            return null;
        }

        private static string JsonValue(string json, string key)
        {
            string needle = "\"" + key + "\": \"";
            int idx = json.IndexOf(needle, StringComparison.Ordinal);
            if (idx < 0)
            {
                needle = "\"" + key + "\":\"";
                idx = json.IndexOf(needle, StringComparison.Ordinal);
            }
            if (idx < 0) return "";
            int start = idx + needle.Length;
            int end = start;
            while (end < json.Length)
            {
                if (json[end] == '\\' && end + 1 < json.Length) { end += 2; continue; }
                if (json[end] == '"') break;
                end++;
            }
            string val = json.Substring(start, end - start);
            return val.Replace("\\\\", "\\").Replace("\\\"", "\"");
        }

        internal static RevisionInfo DetectRevisionSync(string repo, string disc, bool buildChd, Action<string> log)
        {
            string tool = Path.Combine(repo, "tools", "revision_tool.py");
            string python = "python";
            string prefix = "";
            if (!TestPython("python", "")) { python = "py"; prefix = "-3"; }
            string args = (prefix + " " + QuoteArg(tool) + " detect --disc " + QuoteArg(disc) + " --repo " + QuoteArg(repo) + (buildChd ? "" : " --no-build-chd")).Trim();
            ProcessStartInfo psi = HiddenPsi(python, args);
            psi.WorkingDirectory = repo;
            using (Process p = Process.Start(psi))
            {
                string stdout = p.StandardOutput.ReadToEnd();
                string stderr = p.StandardError.ReadToEnd();
                p.WaitForExit();
                if (log != null && stderr.Length > 0)
                {
                    foreach (string raw in stderr.Split('\n'))
                    {
                        string s = raw.TrimEnd();
                        if (s.Length > 0) log(s);
                    }
                }
                if (p.ExitCode != 0)
                {
                    string msg = (stderr + "\n" + stdout).Trim();
                    throw new Exception(msg.Length > 0 ? msg : "Disc detection failed.");
                }
                RevisionInfo info = ParseDetectOutput(stdout);
                if (info == null) throw new Exception("Disc detection returned no revision.");
                return info;
            }
        }

        private void OnBrowseDisc(object sender, EventArgs e)
        {
            using (OpenFileDialog dlg = new OpenFileDialog())
            {
                dlg.Title = "Select your A Bug's Life disc";
                dlg.Filter = "PlayStation disc (*.cue;*.chd)|*.cue;*.chd|Cue sheet (*.cue)|*.cue|CHD image (*.chd)|*.chd|All files (*.*)|*.*";
                if (!string.IsNullOrEmpty(_discBox.Text))
                {
                    try { dlg.InitialDirectory = Path.GetDirectoryName(_discBox.Text); } catch { }
                }
                if (dlg.ShowDialog(this) == DialogResult.OK)
                {
                    _discBox.Text = dlg.FileName;
                    StartDetectAsync();
                }
            }
        }

        private void OnBrowseBios(object sender, EventArgs e)
        {
            using (OpenFileDialog dlg = new OpenFileDialog())
            {
                dlg.Title = "Select your matching retail BIOS";
                dlg.Filter = "BIOS image (*.bin)|*.bin|All files (*.*)|*.*";
                if (!string.IsNullOrEmpty(_biosBox.Text))
                {
                    try { dlg.InitialDirectory = Path.GetDirectoryName(_biosBox.Text); } catch { }
                }
                if (dlg.ShowDialog(this) == DialogResult.OK)
                {
                    _biosBox.Text = dlg.FileName;
                    ValidateBiosAndRefresh();
                }
            }
        }

        private void OnDragEnter(object sender, DragEventArgs e)
        {
            if (e.Data.GetDataPresent(DataFormats.FileDrop)) e.Effect = DragDropEffects.Copy;
        }

        private void OnDragDrop(object sender, DragEventArgs e)
        {
            string[] files = e.Data.GetData(DataFormats.FileDrop) as string[];
            if (files == null || files.Length == 0) return;
            bool discChanged = false;
            foreach (string file in files)
            {
                string ext = Path.GetExtension(file).ToLowerInvariant();
                if (ext == ".cue" || ext == ".chd" || ext == ".iso")
                {
                    _discBox.Text = file;
                    discChanged = true;
                }
                else if (ext == ".bin")
                {
                    _biosBox.Text = file;
                }
            }
            if (discChanged) StartDetectAsync();
            else if (files.Length > 0) ValidateBiosAndRefresh();
        }

        private void AppendLog(string line)
        {
            if (string.IsNullOrEmpty(line)) return;
            lock (_logLock)
            {
                Ui(delegate
                {
                    if (_logBox == null || _logBox.IsDisposed) return;
                    _logBox.AppendText(line + Environment.NewLine);
                });
            }
        }

        private void SetStatus(string text)
        {
            Ui(delegate { _statusLabel.Text = text; });
        }

        private void SetProgress(int value)
        {
            int v = Math.Max(0, Math.Min(100, value));
            Ui(delegate
            {
                if (_progress.IsDisposed) return;
                _progress.Style = ProgressBarStyle.Continuous;
                _progress.Value = v;
            });
        }

        private void Ui(Action action)
        {
            if (IsDisposed || Disposing) return;
            if (InvokeRequired)
            {
                try { BeginInvoke(action); } catch (ObjectDisposedException) { } catch (InvalidOperationException) { }
            }
            else
            {
                action();
            }
        }

        private void StartDetectAsync()
        {
            if (_repoRoot == null) return;
            string disc = _discBox.Text.Trim();
            if (disc.Length == 0) return;
            if (!File.Exists(disc))
            {
                _detected = null;
                _detectedLabel.Text = "Disc file not found.";
                UpdateLaunchButton();
                return;
            }
            int seq = Interlocked.Increment(ref _detectSeq);
            string ext = Path.GetExtension(disc).ToLowerInvariant();
            Ui(delegate
            {
                _detectedLabel.Text = "Detecting disc revision...";
                _detected = null;
                _detectedBiosState = "";
                UpdateLaunchButton();
            });
            ThreadPool.QueueUserWorkItem(delegate
            {
                try
                {
                    RevisionInfo info = DetectRevisionSync(_repoRoot, disc, false, null);
                    if (seq != _detectSeq) return;
                    Ui(delegate
                    {
                        _detected = info;
                        ValidateBiosAndRefresh();
                    });
                }
                catch (Exception ex)
                {
                    if (seq != _detectSeq) return;
                    Ui(delegate
                    {
                        _detected = null;
                        _detectedBiosState = "";
                        if (ext == ".chd" && ex.Message.IndexOf("CHD support", StringComparison.OrdinalIgnoreCase) >= 0)
                        {
                            _detectedLabel.Text = "CHD selected - CHD support will be prepared automatically when you build.";
                        }
                        else
                        {
                            _detectedLabel.Text = "Disc not recognized: " + FirstLine(ex.Message);
                        }
                        UpdateLaunchButton();
                    });
                }
            });
        }

        private static string FirstLine(string text)
        {
            if (string.IsNullOrEmpty(text)) return "";
            int i = text.IndexOf('\n');
            string line = i >= 0 ? text.Substring(0, i) : text;
            return line.Trim();
        }

        private void ValidateBiosAndRefresh()
        {
            if (_detected == null)
            {
                if (_detectedLabel.Text.StartsWith("CHD selected"))
                {
                    UpdateLaunchButton();
                    return;
                }
                string disc = _discBox.Text.Trim();
                if (disc.Length > 0 && File.Exists(disc)) StartDetectAsync();
                return;
            }
            string bios = _biosBox.Text.Trim();
            if (bios.Length == 0)
            {
                _detectedBiosState = "select BIOS";
                _detectedLabel.Text = string.Format("Detected: {0} ({1}) - requires {2} BIOS", _detected.Serial, _detected.Name, _detected.BiosStem);
                _detectedLabel.ForeColor = Color.Black;
            }
            else if (!File.Exists(bios))
            {
                _detectedBiosState = "BIOS missing";
                _detectedLabel.Text = string.Format("Detected: {0} ({1}) - BIOS file not found", _detected.Serial, _detected.Name);
                _detectedLabel.ForeColor = Color.DarkRed;
            }
            else if (BiosMatches(bios, _detected))
            {
                _detectedBiosState = "ok";
                _detectedLabel.Text = string.Format("Detected: {0} ({1}) - BIOS matches {2}", _detected.Serial, _detected.Name, _detected.BiosStem);
                _detectedLabel.ForeColor = Color.DarkGreen;
            }
            else
            {
                _detectedBiosState = "mismatch";
                _detectedLabel.Text = string.Format("Detected: {0} ({1}) - BIOS does not match {2} ({3})", _detected.Serial, _detected.Name, _detected.BiosStem, _detected.BiosFile);
                _detectedLabel.ForeColor = Color.DarkRed;
            }
            UpdateLaunchButton();
        }

        private string StagedExeFor(RevisionInfo info)
        {
            if (info == null || _repoRoot == null) return null;
            return Path.Combine(_repoRoot, info.DefaultOutDir.Replace('/', '\\'), "BugsLifeRecomp.exe");
        }

        private void UpdateLaunchButton()
        {
            string exe = StagedExeFor(_detected);
            bool hasBios = _detected != null && !string.IsNullOrEmpty(_biosBox.Text.Trim()) && File.Exists(_biosBox.Text.Trim()) && BiosMatches(_biosBox.Text.Trim(), _detected);
            _launchButton.Enabled = !_building && exe != null && File.Exists(exe) && hasBios;
        }

        private void OnBuildClick(object sender, EventArgs e)
        {
            if (_building) return;
            if (_repoRoot == null)
            {
                MessageBox.Show(this, "Repository root not found. Keep BugsLifeBuilder.exe inside the repository's dist_builder folder.", "Builder", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }
            string disc = _discBox.Text.Trim();
            string bios = _biosBox.Text.Trim();
            if (disc.Length == 0 || !File.Exists(disc))
            {
                MessageBox.Show(this, "Select your disc file (.cue or .chd) first.", "Select disc", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            if (bios.Length == 0 || !File.Exists(bios))
            {
                MessageBox.Show(this, "Select your matching retail BIOS file (.bin) first.", "Select BIOS", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            if (!TestPython(_pythonExe, _pythonPrefix))
            {
                MessageBox.Show(this, "Python 3.11+ was not found on PATH. Install Python from " + PythonDownloadsUrl + " and restart the builder.", "Python missing", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            ResolvePython();
            string toolBin = ResolveToolchainSync();
            if (toolBin == null)
            {
                DialogResult answer = MessageBox.Show(this,
                    "The portable build toolchain (cmake-clang-v1, about 200 MB) was not found.\n\n" +
                    "Download the official RetroPorting-Toolchains pack now and continue?\n\n" +
                    "No = stop. You can also download cmake-clang-v1-windows-x64.zip yourself from:\n" + ToolchainReleasesUrl +
                    "\nand extract it under toolchain\\cmake-clang-v1.",
                    "Toolchain missing", MessageBoxButtons.YesNo, MessageBoxIcon.Question);
                if (answer != DialogResult.Yes)
                {
                    AppendLog("Toolchain not found. Download cmake-clang-v1-windows-x64.zip from " + ToolchainReleasesUrl + " and extract it under toolchain\\cmake-clang-v1, then try again.");
                    SetStatus("Toolchain missing.");
                    return;
                }
            }

            _building = true;
            _cancelRequested = false;
            _buildButton.Enabled = false;
            _browseDisc.Enabled = false;
            _browseBios.Enabled = false;
            _launchButton.Enabled = false;
            _cancelButton.Enabled = true;
            _logBox.Clear();
            SetProgress(0);
            SetStatus("Starting build...");
            _detectedBiosState = "";

            string repo = _repoRoot;
            Thread worker = new Thread(new ThreadStart(delegate { BuildWorker(repo, disc, bios, toolBin == null); }));
            worker.IsBackground = true;
            worker.Start();
        }

        private bool RunStreamingProcess(ProcessStartInfo psi, Action<string> onLine)
        {
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            psi.RedirectStandardOutput = true;
            psi.RedirectStandardError = true;
            psi.StandardOutputEncoding = Encoding.UTF8;
            psi.StandardErrorEncoding = Encoding.UTF8;
            psi.WorkingDirectory = _repoRoot;
            using (Process p = Process.Start(psi))
            {
                _buildProcess = p;
                p.OutputDataReceived += delegate(object s, DataReceivedEventArgs ev)
                {
                    if (ev.Data != null && onLine != null) onLine(ev.Data);
                };
                p.ErrorDataReceived += delegate(object s, DataReceivedEventArgs ev)
                {
                    if (ev.Data != null && onLine != null) onLine(ev.Data);
                };
                p.BeginOutputReadLine();
                p.BeginErrorReadLine();
                p.WaitForExit();
                p.WaitForExit();
                return p.ExitCode == 0;
            }
        }

        private void BuildWorker(string repo, string disc, string bios, bool needToolchainInstall)
        {
            try
            {
                string tool = Path.Combine(repo, "tools", "revision_tool.py");
                if (needToolchainInstall)
                {
                    SetStatus("Downloading / installing the portable toolchain...");
                    AppendLog("Toolchain not found. Installing the official cmake-clang-v1 pack from RetroPortingToolKit/RetroPorting-Toolchains...");
                    SetProgress(3);
                    ProcessStartInfo psi = HiddenPsi(_pythonExe, PythonArgs(QuoteArg(tool) + " ensure-toolchain --repo " + QuoteArg(repo)));
                    bool ok = RunStreamingProcess(psi, delegate(string line)
                    {
                        AppendLog(line);
                        if (line.IndexOf("Downloading", StringComparison.OrdinalIgnoreCase) >= 0) SetStatus("Downloading portable toolchain...");
                    });
                    if (!ok)
                    {
                        throw new Exception("Toolchain download/install failed. Download cmake-clang-v1-windows-x64.zip from " + ToolchainReleasesUrl + " and extract it under toolchain\\cmake-clang-v1.");
                    }
                    SetProgress(10);
                }
                string toolBin = ResolveToolchainSync();
                if (toolBin == null) throw new Exception("Toolchain still not found after install.");
                Ui(delegate
                {
                    _toolchainLabel.Text = "Toolchain: ready";
                    _toolchainLabel.ForeColor = Color.DarkGreen;
                });

                SetStatus("Detecting disc revision...");
                SetProgress(12);
                if (_detected == null && Path.GetExtension(disc).ToLowerInvariant() == ".chd")
                {
                    ProcessStartInfo chdPsi = HiddenPsi(_pythonExe, PythonArgs(QuoteArg(tool) + " ensure-chd --repo " + QuoteArg(repo)));
                    RunStreamingProcess(chdPsi, delegate(string line)
                    {
                        if (!line.StartsWith("CHD_JSON=")) AppendLog(line);
                    });
                }
                RevisionInfo info;
                try
                {
                    info = DetectRevisionSync(repo, disc, true, AppendLog);
                }
                catch (Exception ex)
                {
                    throw new Exception(ex.Message);
                }
                Ui(delegate
                {
                    _detected = info;
                    _discBox.Text = disc;
                    ValidateBiosAndRefresh();
                });

                if (!BiosMatches(bios, info))
                {
                    throw new Exception(string.Format("BIOS mismatch for {0} ({1}). This revision requires {2} (SHA-256 {3}).", info.Serial, info.Name, info.BiosStem, info.BiosSha256));
                }
                AppendLog(string.Format("Detected {0} ({1}); BIOS matches {2}.", info.Serial, info.Name, info.BiosStem));

                SetStatus("Building " + info.Serial + " release...");
                SetProgress(20);
                string buildScript = Path.Combine(repo, "tools", "build.ps1");
                string powershell = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows), @"System32\WindowsPowerShell\v1.0\powershell.exe");
                if (!File.Exists(powershell)) powershell = "powershell.exe";
                string args = "-NoProfile -ExecutionPolicy Bypass -File " + QuoteArg(buildScript) +
                              " -Disc " + QuoteArg(disc) + " -Bios " + QuoteArg(bios) + " -Jobs 8";
                ProcessStartInfo buildPsi = HiddenPsi(powershell, args);
                buildPsi.WorkingDirectory = repo;
                bool okBuild = RunStreamingProcess(buildPsi, delegate(string line)
                {
                    AppendLog(line);
                    UpdateProgressFromLine(line);
                });
                if (_cancelRequested)
                {
                    Ui(delegate
                    {
                        _building = false;
                        _cancelRequested = false;
                        _buildButton.Enabled = true;
                        _browseDisc.Enabled = true;
                        _browseBios.Enabled = true;
                        _cancelButton.Enabled = false;
                        SetStatus("Build cancelled.");
                        UpdateLaunchButton();
                    });
                    AppendLog("Build cancelled.");
                    return;
                }
                if (!okBuild)
                {
                    throw new Exception("Build failed. See the build log for details.");
                }

                SetProgress(100);
                string exe = StagedExeFor(info);
                if (exe == null || !File.Exists(exe))
                {
                    throw new Exception("Build finished but the staged executable was not found: " + (exe ?? "(unknown path)"));
                }
                AppendLog("Build complete: " + exe);
                Ui(delegate
                {
                    _building = false;
                    _buildButton.Enabled = true;
                    _browseDisc.Enabled = true;
                    _browseBios.Enabled = true;
                    _cancelButton.Enabled = false;
                    UpdateLaunchButton();
                    SetStatus("Build complete.");
                });
                if (InvokeRequired)
                {
                    bool auto = false;
                    Invoke(new Action(delegate { auto = _launchAfterCheck.Checked; }));
                    if (auto)
                    {
                        Thread.Sleep(150);
                        LaunchStagedGame(false);
                    }
                }
                else if (_launchAfterCheck.Checked)
                {
                    LaunchStagedGame(false);
                }
            }
            catch (Exception ex)
            {
                bool wasCancelled = _cancelRequested;
                if (_building && !wasCancelled)
                {
                    AppendLog("ERROR: " + ex.Message);
                }
                Ui(delegate
                {
                    _building = false;
                    _cancelRequested = false;
                    _buildButton.Enabled = true;
                    _browseDisc.Enabled = true;
                    _browseBios.Enabled = true;
                    _cancelButton.Enabled = false;
                    UpdateLaunchButton();
                    SetStatus(wasCancelled ? "Build cancelled." : "Build failed.");
                    if (!wasCancelled)
                    {
                        MessageBox.Show(this, ex.Message, "Build failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    }
                });
            }
            finally
            {
                _buildProcess = null;
            }
        }

        private void UpdateProgressFromLine(string line)
        {
            if (line.StartsWith("Detected ", StringComparison.OrdinalIgnoreCase)) SetProgress(15);
            else if (line.StartsWith("Preparing disc", StringComparison.OrdinalIgnoreCase)) { SetStatus("Preparing disc..."); SetProgress(22); }
            else if (line.StartsWith("source cue", StringComparison.OrdinalIgnoreCase) || line.StartsWith("source chd", StringComparison.OrdinalIgnoreCase)) SetProgress(26);
            else if (line.IndexOf("known digest", StringComparison.OrdinalIgnoreCase) >= 0) SetProgress(30);
            else if (line.StartsWith("Building ", StringComparison.OrdinalIgnoreCase)) { SetStatus("Building release executable (generate + compile)..."); SetProgress(38); }
            else if (line.IndexOf("Generate complete", StringComparison.OrdinalIgnoreCase) >= 0) SetProgress(72);
            else if (line.IndexOf("Rebuild complete", StringComparison.OrdinalIgnoreCase) >= 0) SetProgress(90);
            else if (line.StartsWith("Staging ", StringComparison.OrdinalIgnoreCase)) { SetStatus("Staging runnable folder..."); SetProgress(94); }
            else if (line.StartsWith("Staged ", StringComparison.OrdinalIgnoreCase)) SetProgress(98);
            else if (line.StartsWith("Built ", StringComparison.OrdinalIgnoreCase)) SetProgress(99);
        }

        private void OnCancelClick(object sender, EventArgs e)
        {
            if (!_building) return;
            _cancelRequested = true;
            _cancelButton.Enabled = false;
            SetStatus("Cancelling...");
            try
            {
                Process p = _buildProcess;
                if (p != null && !p.HasExited)
                {
                    ProcessStartInfo psi = new ProcessStartInfo("taskkill", "/PID " + p.Id + " /T /F");
                    psi.UseShellExecute = false;
                    psi.CreateNoWindow = true;
                    Process.Start(psi);
                }
            }
            catch { }
        }

        private void LaunchStagedGame(bool showErrors)
        {
            if (_detected == null)
            {
                if (showErrors) MessageBox.Show(this, "Build or detect a disc first.", "Launch", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            string exe = StagedExeFor(_detected);
            if (exe == null || !File.Exists(exe))
            {
                if (showErrors) MessageBox.Show(this, "Staged game not found. Run Build && Launch first.", "Launch", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return;
            }
            try
            {
                ProcessStartInfo psi = new ProcessStartInfo();
                psi.FileName = exe;
                psi.WorkingDirectory = Path.GetDirectoryName(exe);
                psi.UseShellExecute = true;
                Process.Start(psi);
                AppendLog("Launched: " + exe);
                SetStatus("Game launched.");
            }
            catch (Exception ex)
            {
                if (showErrors) MessageBox.Show(this, "Could not launch the game:\n" + ex.Message, "Launch failed", MessageBoxButtons.OK, MessageBoxIcon.Error);
                AppendLog("Launch failed: " + ex.Message);
            }
        }

        private void OnFormClosing(object sender, FormClosingEventArgs e)
        {
            if (_building)
            {
                try
                {
                    Process p = _buildProcess;
                    if (p != null && !p.HasExited)
                    {
                        ProcessStartInfo psi = new ProcessStartInfo("taskkill", "/PID " + p.Id + " /T /F");
                        psi.UseShellExecute = false;
                        psi.CreateNoWindow = true;
                        Process.Start(psi);
                    }
                }
                catch { }
            }
        }

        private void OpenUrl(string url)
        {
            try { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); } catch { }
        }
    }
}
