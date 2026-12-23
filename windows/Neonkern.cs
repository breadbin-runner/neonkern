// Neonkern für Windows: macht neben Windows Platz und startet den PC danach einmal vom Stick.
// Braucht nur das .NET Framework, das Windows 10 und 11 mitbringen.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("Neonkern")]
[assembly: AssemblyDescription("Neonkern neben Windows installieren / Install Neonkern next to Windows")]
[assembly: AssemblyVersion("1.3.0.0")]

static class Stil
{
    public static readonly Color Ink = Color.FromArgb(0x0B, 0x07, 0x14), Flaeche = Color.FromArgb(0x1A, 0x10, 0x30), Hell = Color.FromArgb(0xED, 0xE6, 0xFF),
        Matt = Color.FromArgb(0x9A, 0x8C, 0xC0), Cyan = Color.FromArgb(0x00, 0xE5, 0xFF), Hot = Color.FromArgb(0xFF, 0x2A, 0x6D);
    public static float S = 1; // Bildschirmpunkte je 1/96 Zoll
    public static int P(double v) { return (int)Math.Round(v * S); }
    public static Font Mono(float pt, bool fett = true) { return new Font("Consolas", pt, fett ? FontStyle.Bold : FontStyle.Regular); }
    public static Font Normal(float pt) { return new Font("Segoe UI", pt); }
    public static GraphicsPath Ecken(float w, float h, float c)
    {
        var g = new GraphicsPath();
        g.AddPolygon(new[] { new PointF(0, 0), new PointF(w - c, 0), new PointF(w, c), new PointF(w, h), new PointF(c, h), new PointF(0, h - c) });
        return g;
    }
}

class Taste : Control
{
    string art; bool drueber;
    public string Art { get { return art; } set { art = value; Invalidate(); } }
    public Taste(string text, Action los, string art = "ruhig")
    {
        SetStyle(ControlStyles.Selectable | ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw | ControlStyles.SupportsTransparentBackColor, true); SetStyle(ControlStyles.StandardDoubleClick, false);
        Text = AccessibleName = text; this.art = art; TabStop = true; Cursor = Cursors.Hand; AccessibleRole = AccessibleRole.PushButton; Height = Stil.P(40); Font = Stil.Mono(10.5f); BackColor = Color.Transparent;
        Click += delegate { Focus(); los(); };
        MouseEnter += delegate { drueber = true; Invalidate(); }; MouseLeave += delegate { drueber = false; Invalidate(); };
        GotFocus += delegate { Invalidate(); }; LostFocus += delegate { Invalidate(); };
        KeyDown += (s, e) => { if (e.KeyCode == Keys.Enter || e.KeyCode == Keys.Space) { e.Handled = true; OnClick(EventArgs.Empty); } };
    }
    protected override bool IsInputKey(Keys k) { return k == Keys.Enter || base.IsInputKey(k); }
    protected override void OnEnabledChanged(EventArgs e) { base.OnEnabledChanged(e); Invalidate(); }
    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
        bool voll = art != "ruhig"; Color f = art == "warnung" ? Stil.Hot : voll ? Stil.Cyan : Stil.Flaeche;
        if (!Enabled) f = voll ? Color.FromArgb(0x08, 0x40, 0x50) : f; else if (drueber && !voll) f = Color.FromArgb(0x2A, 0x1C, 0x4A);
        using (var p = Stil.Ecken(Width - 1, Height - 1, Stil.P(9)))
        {
            using (var b = new SolidBrush(f)) g.FillPath(b, p);
            if (Focused || (drueber && Enabled)) using (var s = new Pen(voll ? Stil.Hell : Stil.Cyan, Stil.S)) g.DrawPath(s, p);
        }
        TextRenderer.DrawText(g, Text, Font, new Rectangle(Stil.P(3), 0, Width - Stil.P(6), Height), !Enabled ? Stil.Matt : voll ? Stil.Ink : Stil.Hell,
            TextFormatFlags.VerticalCenter | TextFormatFlags.HorizontalCenter | TextFormatFlags.EndEllipsis);
    }
}

class Haken : Control
{
    bool an; public bool An { get { return an; } }
    public Haken(string text, Action geaendert)
    {
        SetStyle(ControlStyles.Selectable | ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.SupportsTransparentBackColor, true); SetStyle(ControlStyles.StandardDoubleClick, false);
        Text = AccessibleName = text; TabStop = true; Cursor = Cursors.Hand; AccessibleRole = AccessibleRole.CheckButton; Height = Stil.P(26); Font = Stil.Normal(11); BackColor = Color.Transparent;
        Click += delegate { Focus(); an = !an; Invalidate(); geaendert(); }; GotFocus += delegate { Invalidate(); }; LostFocus += delegate { Invalidate(); };
        KeyDown += (s, e) => { if (e.KeyCode == Keys.Space) { e.Handled = true; OnClick(EventArgs.Empty); } };
    }
    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; int k = Stil.P(16), y = (Height - k) / 2; g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
        using (var b = new SolidBrush(an ? Stil.Cyan : Stil.Flaeche)) g.FillRectangle(b, 1, y, k, k);
        using (var s = new Pen(Focused ? Stil.Hell : Stil.Cyan, Stil.S)) g.DrawRectangle(s, 1, y, k, k);
        if (an) using (var s = new Pen(Stil.Ink, 2.4f * Stil.S)) g.DrawLines(s, new[] { new PointF(1 + k * .22f, y + k * .52f), new PointF(1 + k * .43f, y + k * .74f), new PointF(1 + k * .8f, y + k * .26f) });
        TextRenderer.DrawText(g, Text, Font, new Rectangle(k + Stil.P(8), 0, Width - k - Stil.P(8), Height), Stil.Hell, TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis);
    }
}

class Balken : Control
{
    double wert; int schritt; readonly System.Windows.Forms.Timer uhr = new System.Windows.Forms.Timer { Interval = 60 };
    public double Wert { get { return wert; } set { wert = value; Invalidate(); } } // unter 0: Lauflicht
    public Balken() { SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.SupportsTransparentBackColor, true); Height = Stil.P(24); BackColor = Color.Transparent; uhr.Tick += delegate { if (wert < 0) { schritt++; Invalidate(); } }; uhr.Start(); }
    protected override void Dispose(bool d) { uhr.Dispose(); base.Dispose(d); }
    protected override void OnPaint(PaintEventArgs e)
    {
        int weite = Stil.P(12), n = Width / weite;
        for (int i = 0; i < n; i++)
        {
            bool an = wert < 0 ? (n + i - schritt % n) % n > n - 9 : i < wert * n;
            using (var b = new SolidBrush(an ? Stil.Cyan : Color.FromArgb(0x10, 0x2A, 0x38))) e.Graphics.FillRectangle(b, i * weite, 0, weite - Stil.P(3), Height);
        }
    }
}

class Fenster : Form
{
    static bool de = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "de";
    static string T(string d, string e) { return de ? d : e; }
    const long GB = 1L << 30, MIN = 20, KLEINSTE = 8000000000; // 8 GB verlangt der Installer
    readonly FlowLayoutPanel seite; readonly Panel fuss; readonly Bitmap skyline;
    Dictionary<string, string> pc; long abgeben; Action zeige; bool beschaeftigt; Point griff;

    public Fenster()
    {
        using (var g = CreateGraphics()) Stil.S = g.DpiX / 96f;
        AutoScaleMode = AutoScaleMode.None; FormBorderStyle = FormBorderStyle.None; StartPosition = FormStartPosition.CenterScreen; Text = "Neonkern"; DoubleBuffered = true;
        BackColor = Stil.Ink; ForeColor = Stil.Hell; ClientSize = new Size(Stil.P(760), Stil.P(560)); Font = Stil.Normal(10.5f); KeyPreview = true;
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        Region = new Region(Stil.Ecken(Width, Height, Stil.P(20)));
        skyline = Skyline(Width, Stil.P(120));
        int rand = Stil.P(34);
        seite = new FlowLayoutPanel { FlowDirection = FlowDirection.TopDown, WrapContents = false, BackColor = Color.Transparent, Bounds = new Rectangle(rand, Stil.P(118), Width - 2 * rand, Stil.P(360)) };
        fuss = new Panel { BackColor = Color.Transparent, Bounds = new Rectangle(rand, Height - Stil.P(66), Width - 2 * rand, Stil.P(40)) };
        var zu = new Taste("×", Close) { Bounds = new Rectangle(Width - rand - Stil.P(40), Stil.P(26), Stil.P(40), Stil.P(32)), AccessibleName = T("Schließen", "Close") };
        Taste sprache = null;
        sprache = new Taste(de ? "EN" : "DE", () => { if (beschaeftigt) return; de = !de; sprache.Text = de ? "EN" : "DE"; zeige(); Invalidate(); }) { Bounds = new Rectangle(zu.Left - Stil.P(56), zu.Top, Stil.P(48), Stil.P(32)) };
        Controls.AddRange(new Control[] { seite, fuss, sprache, zu });
        MouseDown += (s, e) => griff = e.Location; MouseMove += (s, e) => { if (e.Button == MouseButtons.Left) Location = new Point(Left + e.X - griff.X, Top + e.Y - griff.Y); };
        FormClosing += (s, e) => { if (beschaeftigt) e.Cancel = true; };
        Zeige(Anfang);
    }

    static Bitmap Skyline(int w, int h)
    {
        var bild = new Bitmap(w, h); int weite = Stil.P(20), zeile = Stil.P(9);
        using (var g = Graphics.FromImage(bild))
            for (int i = 0; i * weite < w; i++)
            {
                double x = i / (double)Math.Max(1, w / weite); int hoch = (int)(h / zeile * (.18 + .5 * Math.Exp(-Math.Pow((x - .62) * 4, 2)) + .16 * Math.Abs(Math.Sin(i * 1.7)) + .1 * Math.Abs(Math.Cos(i * .9))));
                for (int j = 0; j < hoch; j++) using (var b = new SolidBrush(Color.FromArgb(70, j > h / zeile * .62 ? Stil.Hot : Stil.Cyan))) g.FillRectangle(b, i * weite, h - (j + 1) * zeile, weite - Stil.P(3), zeile - Stil.P(3));
            }
        return bild;
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.DrawImageUnscaled(skyline, 0, Height - skyline.Height); g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.AntiAlias;
        using (var p = Stil.Ecken(Width - 1.5f, Height - 1.5f, Stil.P(20))) using (var s = new Pen(Stil.Cyan, 2 * Stil.S)) g.DrawPath(s, p);
        using (var f = Stil.Mono(27)) foreach (var x in new[] { Tuple.Create(Stil.Hot, 3f), Tuple.Create(Stil.Cyan, 0f), Tuple.Create(Stil.Hell, 1.5f) })
                using (var b = new SolidBrush(Color.FromArgb(x.Item1 == Stil.Hell ? 255 : 200, x.Item1))) g.DrawString("NEONKERN", f, b, Stil.P(28) + x.Item2 * Stil.S, Stil.P(20));
        using (var f = Stil.Mono(10)) using (var b = new SolidBrush(Stil.Cyan)) g.DrawString("C64 COMMAND EDITION", f, b, Stil.P(34), Stil.P(74));
    }

    // --- Seiten ---

    void Zeige(Action s) { zeige = s; s(); }

    Label Zeile(string text, Color farbe, float pt = 10.5f, int abstand = 10, bool mono = false)
    {
        return new Label { Text = text, ForeColor = farbe, BackColor = Color.Transparent, Font = mono ? Stil.Mono(pt) : Stil.Normal(pt), AutoSize = true, MaximumSize = new Size(seite.Width - Stil.P(6), 0), Margin = new Padding(0, 0, 0, Stil.P(abstand)), UseMnemonic = false };
    }

    void Seite(string kopf, Control[] inhalt, params Taste[] tasten)
    {
        SuspendLayout(); seite.SuspendLayout();
        foreach (var alt in seite.Controls.Cast<Control>().Concat(fuss.Controls.Cast<Control>()).ToArray()) alt.Dispose();
        seite.Controls.Add(Zeile(kopf, Stil.Cyan, 13, 12, true));
        foreach (var c in inhalt) { if (c is Taste || c is Balken || c is Haken) { c.Width = seite.Width - Stil.P(6); c.Margin = new Padding(0, 0, 0, Stil.P(6)); } seite.Controls.Add(c); }
        for (int i = 0, luecke = Stil.P(10), b = tasten.Length == 0 ? 0 : (fuss.Width - luecke * (tasten.Length - 1)) / tasten.Length; i < tasten.Length; i++) { tasten[i].Bounds = new Rectangle(i * (b + luecke), 0, b, fuss.Height); fuss.Controls.Add(tasten[i]); }
        seite.ResumeLayout(); ResumeLayout();
        var erste = tasten.LastOrDefault(t => t.Enabled) ?? inhalt.OfType<Taste>().FirstOrDefault(); if (erste != null) erste.Select();
    }

    void Anfang()
    {
        Seite(T("Was möchtest du tun?", "What would you like to do?"), new Control[] {
            new Taste(T("Neben Windows installieren", "Install next to Windows"), () => Zeige(Pruefen), "an"),
            Zeile(T("Macht auf der Festplatte Platz und startet danach den Installer vom Stick. Windows, Programme und Dateien bleiben.", "Makes room on the disk, then starts the installer from the stick. Windows, programs and files stay."), Stil.Matt, 10, 22),
            new Taste(T("Einmal vom Stick starten", "Start from the stick once"), () => Arbeite(new[] { "start" })),
            Zeile(T("Ändert nichts an Windows. Nach dem Neustart erscheint das Startmenü vom Stick, zum Ausprobieren oder für den portablen Betrieb.", "Changes nothing in Windows. After the restart you see the menu of the stick, to try Neonkern or use it portably."), Stil.Matt, 10) });
    }

    void Pruefen()
    {
        beschaeftigt = true;
        Seite(T("1/3  Der PC wird geprüft", "1/3  Checking the PC"), new Control[] { new Balken { Wert = -1 }, Zeile(T("Windows sucht heraus, wie viel Platz C: abgeben kann. Das dauert bis zu zwei Minuten.", "Windows works out how much room drive C: can give away. This takes up to two minutes."), Stil.Matt) });
        Hintergrund(() => { pc = Ps(Skript.Pruefen); }, f => { if (f != null) Zeige(() => Fehler(f)); else Zeige(Platz); });
    }

    long Zahl(string k) { string v; long z; return pc.TryGetValue(k, out v) && long.TryParse(v, out z) ? z : 0; }

    string Hindernis()
    {
        if (pc["arch"] != "AMD64") return T("Neonkern läuft nur auf PCs mit Prozessoren von Intel oder AMD.", "Neonkern only runs on PCs with processors from Intel or AMD.");
        if (Zahl("linux") > 0) return T("Auf dieser Festplatte ist schon Neonkern oder ein anderes Linux. Ein zweites richtet der Installer nicht daneben ein. Ein vorhandenes Neonkern erneuerst du in seinen Einstellungen unter Updates.", "This disk already has Neonkern or another Linux. The installer does not add a second one. To renew an existing Neonkern, open Updates in its settings.");
        if (pc["art"].ToLowerInvariant() != "uefi" || pc["stil"] != "GPT") return T("Dieses Windows startet noch über das alte BIOS. Daneben installieren geht nur mit UEFI. Vom Stick starten funktioniert trotzdem.", "This Windows still starts through the old BIOS. Installing next to it needs UEFI. Starting from the stick works anyway.");
        return null;
    }

    void Platz()
    {
        string h = Hindernis(); var zurueck = new Taste(T("Zurück", "Back"), () => Zeige(Anfang));
        if (h != null) { Seite(T("Das geht hier leider nicht", "This does not work here"), new Control[] { Zeile(h, Stil.Hell, 11) }, zurueck); return; }
        long max = Math.Max(0, (Zahl("gross") - Zahl("min")) / GB - 10), frei = Zahl("frei"); bool schon = frei >= KLEINSTE;
        if (max < MIN && !schon)
        {
            Seite(T("Zu wenig Platz", "Not enough room"), new Control[] {
                Zeile(T("Windows kann gerade nur " + max + " GB abgeben, wenn auf C: noch 10 GB frei bleiben sollen. Neonkern braucht mindestens " + MIN + " GB.", "Windows can only give away " + max + " GB right now if 10 GB are to stay free on C:. Neonkern needs at least " + MIN + " GB."), Stil.Hell, 11),
                Zeile(T("Oft hilft es, den Ruhezustand auszuschalten, denn seine Datei lässt sich nicht verschieben. Lösche außerdem, was du nicht mehr brauchst, und leere den Papierkorb.", "It often helps to turn off hibernation, because its file cannot be moved. Also delete what you no longer need and empty the recycle bin."), Stil.Matt) },
                zurueck, new Taste(T("Ruhezustand aus, neu prüfen", "Hibernation off, check again"), () => { beschaeftigt = true; Hintergrund(() => Ps(Skript.Ruhezustand), f => { if (f != null) Zeige(() => Fehler(f)); else Zeige(Pruefen); }); }, "an"));
            return;
        }
        var wahl = new List<Taste>(); var weiter = new Taste(T("Weiter", "Next"), () => Zeige(Sicher), "an");
        Action<long> nimm = v => { abgeben = v; foreach (var t in wahl) t.Art = (long)t.Tag == v ? "an" : "ruhig"; };
        if (schon) wahl.Add(new Taste(T((frei / 1000000000) + " GB nehmen, die schon frei sind", "Use the " + (frei / 1000000000) + " GB that are already free"), () => nimm(0)) { Tag = 0L });
        foreach (long g in new long[] { 25, 40, 60, 100 }) if (g <= max) { long v = g; wahl.Add(new Taste(g + " GB" + (g == 40 ? T(", passt für die meisten", ", right for most people") : ""), () => nimm(v)) { Tag = v }); }
        if (wahl.Count == 0) { long v = max; wahl.Add(new Taste(v + " GB", () => nimm(v)) { Tag = v }); }
        var inhalt = new List<Control>(wahl); foreach (var t in wahl) t.Height = Stil.P(36);
        inhalt.Add(Zeile(T("Windows kann bis zu " + max + " GB abgeben. Dabei bleiben auf C: immer mindestens 10 GB frei.", "Windows can give away up to " + max + " GB. At least 10 GB always stay free on C:."), Stil.Matt, 10));
        if (schon) inhalt.Add(new Taste(T("Den freien Platz stattdessen an C: zurückgeben", "Give the free room back to C: instead"), () => Arbeite(new[] { "zurueck" })) { Height = Stil.P(32) });
        Seite(T("2/3  Wie viel Platz bekommt Neonkern?", "2/3  How much room for Neonkern?"), inhalt.ToArray(), zurueck, weiter);
        nimm(schon ? 0 : wahl.Select(t => (long)t.Tag).Where(v => v <= 40).DefaultIfEmpty((long)wahl[0].Tag).Max());
    }

    void Sicher()
    {
        bool bl = Zahl("bitlocker") == 1;
#if TEST
        bool akku = Zahl("bitlocker") == 1;
#else
        bool akku = SystemInformation.PowerStatus.PowerLineStatus == PowerLineStatus.Offline;
#endif
        var inhalt = new List<Control>(); var punkte = new List<string>();
        if (abgeben > 0) punkte.Add(T("C: wird um " + abgeben + " GB kleiner.", "C: becomes " + abgeben + " GB smaller."));
        punkte.Add(T("Der Schnellstart von Windows wird ausgeschaltet. Er verträgt sich nicht mit einem zweiten System.", "Fast startup of Windows is turned off. It does not get along with a second system."));
        if (bl) punkte.Add(T("BitLocker macht für zwei Neustarts Pause und schaltet sich dann selbst wieder ein.", "BitLocker pauses for two restarts and then turns itself on again."));
        punkte.Add(T("Der PC startet einmal vom Stick und öffnet dort den Installer.", "The PC starts from the stick once and opens the installer there."));
        foreach (string p in punkte) inhalt.Add(Zeile("▪  " + p, Stil.Hell, 10.5f, 7));
        if (akku) inhalt.Add(Zeile(T("Schließ bitte das Netzteil an, bevor du weitermachst.", "Please connect the charger before you continue."), Stil.Hot, 10.5f, 7));
        if (bl) inhalt.Add(Zeile(T("Dein Laufwerk ist verschlüsselt. Notiere vorher den Wiederherstellungsschlüssel von aka.ms/myrecoverykey, falls Windows danach fragt.", "Your drive is encrypted. Write down the recovery key from aka.ms/myrecoverykey first, in case Windows asks for it."), Stil.Hot, 10.5f, 10));
        var los = new Taste(T("Loslegen", "Go"), () => Arbeite(new[] { abgeben > 0 ? "verkleinern" : null, "schnellstart", bl ? "bitlocker" : null, "auto", "start" }), "an") { Enabled = false };
        var haken = new List<Haken>();
        foreach (string f in new[] { T("Meine wichtigen Dateien sind gesichert.", "My important files are backed up."), bl ? T("Ich habe den Wiederherstellungsschlüssel.", "I have the recovery key.") : null }.Where(x => x != null))
        {
            var c = new Haken(f, () => los.Enabled = haken.All(x => x.An)); haken.Add(c); inhalt.Add(c);
        }
        Seite(T("3/3  Sicher?", "3/3  Are you sure?"), inhalt.ToArray(), new Taste(T("Zurück", "Back"), () => Zeige(Platz)), los);
    }

    void Arbeite(string[] auftrag)
    {
        auftrag = auftrag.Where(a => a != null).ToArray(); beschaeftigt = true;
        var texte = new Dictionary<string, string> {
            { "verkleinern", T("C: wird verkleinert", "Shrinking C:") }, { "schnellstart", T("Schnellstart wird ausgeschaltet", "Turning off fast startup") }, { "bitlocker", T("BitLocker macht Pause", "Pausing BitLocker") },
            { "auto", T("Der Stick wird vorbereitet", "Preparing the stick") }, { "start", T("Der nächste Start wird auf den Stick gelegt", "Setting the next start to the stick") }, { "zurueck", T("C: bekommt den Platz zurück", "Giving the room back to C:") } };
        var balken = new Balken { Wert = -1 }; var zeilen = auftrag.ToDictionary(a => a, a => Zeile("▪  " + texte[a], Stil.Matt, 11, 7));
        Seite(T("Einen Moment", "One moment"), new Control[] { balken }.Concat(auftrag.Select(a => (Control)zeilen[a])).ToArray());
        string wo = "";
        Hintergrund(() =>
        {
            foreach (string a in auftrag)
            {
                wo = a; string b = a; BeginInvoke((Action)(() => zeilen[b].ForeColor = Stil.Cyan));
                switch (a)
                {
                    case "verkleinern": Ps(Skript.Verkleinern.Replace("@GB@", abgeben.ToString(CultureInfo.InvariantCulture))); break;
                    case "schnellstart": Ps(Skript.Schnellstart); break;
                    case "bitlocker": Ps(Skript.BitLocker); break;
                    case "zurueck": Ps(Skript.Zurueck); break;
                    case "auto": Stick.Vorgaben(de); break;
                    case "start": Stick.NaechsterStart(int.Parse(Ps(Skript.Platte.Replace("@L@", Stick.Wurzel.Substring(0, 1)))["platte"])); break;
                }
                BeginInvoke((Action)(() => zeilen[b].Text = "✓" + zeilen[b].Text.Substring(1)));
            }
        }, f =>
        {
            if (f != null && wo == "start") Zeige(() => Fertig(false)); // Alles Übrige ist erledigt. Es bleibt der Weg über das Menü von Windows.
            else if (f != null) Zeige(() => Fehler(f));
            else if (wo == "zurueck") Zeige(() => Seite(T("Erledigt", "Done"), new Control[] { Zeile(T("C: hat wieder seine volle Größe.", "C: has its full size again."), Stil.Hell, 11) }, new Taste(T("Schließen", "Close"), Close, "an")));
            else Zeige(() => Fertig(true));
        });
    }

    void Fertig(bool direkt)
    {
        var inhalt = new List<Control>();
        if (direkt)
        {
            inhalt.Add(Zeile(T("Alles ist vorbereitet. Lass den Stick stecken, speichere offene Dateien und starte neu.", "Everything is ready. Leave the stick plugged in, save open files and restart."), Stil.Hell, 11, 22));
            inhalt.Add(Zeile(T("Kommt danach wieder Windows statt des Sticks? Öffne dieses Programm noch einmal, geh wieder bis hierher und nimm den anderen Weg:", "Does Windows appear again instead of the stick? Open this program again, come back to this page and take the other route:"), Stil.Matt, 10, 8));
        }
        else inhalt.Add(Zeile(T("Den direkten Start vom Stick nimmt dieser PC nicht an. Über das blaue Menü von Windows geht es genauso.", "This PC does not accept a direct start from the stick. The blue menu of Windows works just as well."), Stil.Hell, 11, 14));
        inhalt.Add(new Taste(T("Über das blaue Menü von Windows starten", "Start through the blue menu of Windows"), () => Neustart("/o "), direkt ? "ruhig" : "an"));
        inhalt.Add(Zeile(T("Dort auf „Ein Gerät verwenden“ klicken und den USB-Stick auswählen. Fehlt der Punkt, schalte den PC aus und wieder ein und drück dabei mehrmals die Taste fürs Startmenü, bei Lenovo F12.", "Click “Use a device” there and choose the USB stick. If that item is missing, turn the PC off and on again and press the key for the boot menu several times, F12 on Lenovo."), Stil.Matt, 10));
        var spaeter = new Taste(T("Später", "Later"), Close);
        if (direkt) Seite(T("Fertig", "Done"), inhalt.ToArray(), spaeter, new Taste(T("Jetzt neu starten", "Restart now"), () => Neustart(""), "an")); else Seite(T("Fast fertig", "Almost done"), inhalt.ToArray(), spaeter);
    }

    void Fehler(string f)
    {
        Seite(T("Das hat nicht geklappt", "That did not work"), new Control[] { Zeile(f, Stil.Hot, 10.5f), Zeile(T("Was vorher schon erledigt war, bleibt so. Du kannst es gefahrlos noch einmal versuchen. Das Protokoll liegt auf dem Stick: neonkern-windows.log", "Whatever was already done stays that way. It is safe to try again. The log is on the stick: neonkern-windows.log"), Stil.Matt, 10) },
            new Taste(T("Schließen", "Close"), Close), new Taste(T("Von vorn", "Start over"), () => Zeige(Anfang), "an"));
    }

    void Neustart(string art) { Stick.Log("shutdown /r " + art); Process.Start(new ProcessStartInfo("shutdown.exe", "/r " + art + "/t 0") { UseShellExecute = false, CreateNoWindow = true }); }

    void Hintergrund(Action arbeit, Action<string> danach)
    {
        new Thread(() =>
        {
            string f = null;
            try { arbeit(); } catch (Exception e) { f = e.Message; Stick.Log("Fehler: " + e); }
            BeginInvoke((Action)(() => { beschaeftigt = false; danach(f); }));
        }) { IsBackground = true }.Start();
    }

    /// PowerShell ausführen. Das Skript schreibt Zeilen „name=wert“.
    static Dictionary<string, string> Ps(string skript)
    {
        string alles = "$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';[Console]::OutputEncoding=New-Object Text.UTF8Encoding $false\ntry{\n" + skript + "\n'ok=1'}catch{'fehler='+($_.Exception.Message -replace '\\s+',' ')}";
        string programm = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe");
#if TEST
        programm = Environment.GetEnvironmentVariable("NEONKERN_PS");
#endif
        var i = new ProcessStartInfo(programm, "-NoProfile -NonInteractive -Command \"" + alles.Replace("\"", "\\\"") + "\"") { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true, StandardOutputEncoding = Encoding.UTF8 };
        var fehler = new StringBuilder(); string aus;
        using (var p = new Process { StartInfo = i }) { p.ErrorDataReceived += (s, e) => fehler.AppendLine(e.Data); p.Start(); p.BeginErrorReadLine(); aus = p.StandardOutput.ReadToEnd(); p.WaitForExit(); }
        Stick.Log(skript.Trim() + "\n--> " + aus.Trim() + "\n" + fehler.ToString().Trim());
        var r = new Dictionary<string, string>();
        foreach (string z in aus.Split('\n')) { int k = z.IndexOf('='); if (k > 0) r[z.Substring(0, k).Trim('\uFEFF', ' ')] = z.Substring(k + 1).Trim(); }
        if (r.ContainsKey("fehler")) throw new Exception(r["fehler"]);
        if (!r.ContainsKey("ok")) throw new Exception(T("Windows hat nicht geantwortet. ", "Windows did not answer. ") + fehler.ToString().Trim());
        return r;
    }

    [STAThread]
    static void Main(string[] a)
    {
#if TEST
        if (a.Length == 3 && a[0] == "eintrag") { File.WriteAllBytes(a[2], Stick.Eintrag(File.ReadAllBytes(a[1]))); return; }
        if (a.Length == 1 && a[0] == "start") { Stick.NaechsterStart(0); return; }
        if (a.Length == 1) de = a[0] == "de";
#endif
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
        if (Stick.Wurzel == null) { MessageBox.Show(T("Starte das Programm bitte direkt vom Neonkern-Stick.", "Please start this program directly from the Neonkern stick."), "Neonkern"); return; }
        try { Stick.Aufraeumen(); } catch (Exception e) { Stick.Log("Aufräumen: " + e.Message); }
        Application.Run(new Fenster());
    }
}

static class Skript
{
    public const string Pruefen = @"
$l=$env:SystemDrive[0]; $p=Get-Partition -DriveLetter $l; $d=Get-Disk -Number $p.DiskNumber
""arch=$env:PROCESSOR_ARCHITECTURE""; ""art=$env:firmware_type""; ""stil=$($d.PartitionStyle)""; ""gross=$($p.Size)""; ""frei=$($d.LargestFreeExtent)""
""linux=$(@(Get-Partition -DiskNumber $p.DiskNumber | Where-Object { $_.GptType -eq '{0fc63daf-8483-4772-8e79-3d69d8477de4}' }).Count)""
$b=Get-CimInstance -Namespace root/CIMV2/Security/MicrosoftVolumeEncryption -ClassName Win32_EncryptableVolume -Filter ""DriveLetter='${l}:'"" -ErrorAction SilentlyContinue
""bitlocker=$([int]$b.ProtectionStatus)""
""min=$((Get-PartitionSupportedSize -DriveLetter $l).SizeMin)""";
    public const string Verkleinern = @"
$l=$env:SystemDrive[0]; $p=Get-Partition -DriveLetter $l
$neu=[math]::Floor(($p.Size - @GB@ * 1GB) / 1MB) * 1MB
if ($neu -lt (Get-PartitionSupportedSize -DriveLetter $l).SizeMin) { throw 'C: lässt sich nicht so weit verkleinern. / C: cannot be shrunk that far.' }
Resize-Partition -DriveLetter $l -Size $neu
if ((Get-Disk -Number $p.DiskNumber).LargestFreeExtent -lt 8GB) { throw 'Der freie Platz ist nicht angekommen. / The free room did not appear.' }";
    public const string Zurueck = @"
$l=$env:SystemDrive[0]; Resize-Partition -DriveLetter $l -Size (Get-PartitionSupportedSize -DriveLetter $l).SizeMax";
    public const string Schnellstart = @"
Set-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Power' -Name HiberbootEnabled -Value 0 -Type DWord";
    public const string Ruhezustand = @"
powercfg.exe /hibernate off; if ($LASTEXITCODE) { throw 'powercfg' }";
    public const string BitLocker = @"
$o=manage-bde.exe -protectors -disable $env:SystemDrive -RebootCount 2 | Out-String; if ($LASTEXITCODE) { throw $o }";
    public const string Platte = @"
""platte=$((Get-Partition -DriveLetter '@L@').DiskNumber)""";
}

static class Stick
{
    const string GLOBAL = "{8be4df61-93ca-11d2-aa0d-00e098032b8c}", NAME = "Neonkern-Stick";
    /// Laufwerk des Sticks, zum Beispiel E:\, oder null
    public static readonly string Wurzel = Suche();
    static string Suche()
    {
#if TEST
        return Environment.GetEnvironmentVariable("NEONKERN_STICK");
#else
        string hier = Path.GetPathRoot(Application.ExecutablePath);
        foreach (string w in new[] { hier }.Concat(DriveInfo.GetDrives().Where(d => d.IsReady && d.VolumeLabel == "NEONKERN").Select(d => d.Name)))
            if (w.Length == 3 && w[1] == ':' && File.Exists(w + @"EFI\BOOT\BOOTX64.EFI") && File.Exists(w + @"EFI\BOOT\BOOTIA32.EFI")) return w;
        return null;
#endif
    }

    public static void Log(string s)
    {
        try { File.AppendAllText(Path.Combine(Wurzel, "neonkern-windows.log"), DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss ") + s.Replace("\r", "").Replace("\n", "\r\n") + "\r\n"); } catch { }
    }

    /// Dem Startmenü auf dem Stick sagen, dass es gleich den Installer öffnen soll
    public static void Vorgaben(bool de)
    {
        string f = Path.Combine(Wurzel, "neonkern.cfg");
        var z = (File.Exists(f) ? File.ReadAllLines(f) : new string[0]).Where(x => !x.StartsWith("set lang=") && !x.StartsWith("set auto=")).Concat(new[] { "set lang=" + (de ? "de" : "en"), "set auto=windows" });
        File.WriteAllText(f, string.Join("\n", z) + "\n");
    }

    /// Starteintrag für die Firmware: zweite Partition des Sticks, \EFI\BOOT\BOOTX64.EFI. b sind die ersten 64 KB des Sticks.
    public static byte[] Eintrag(byte[] b)
    {
        if (Encoding.ASCII.GetString(b, 512, 8) != "EFI PART") throw new Exception("GPT");
        long t = BitConverter.ToInt64(b, 512 + 72) * 512 + BitConverter.ToUInt32(b, 512 + 84); // zweite Zeile der Partitionstabelle
        if (t < 1024 || t + 128 > b.Length || new Guid(b.Skip((int)t).Take(16).ToArray()) != new Guid("EBD0A0A2-B9E5-4433-87C0-68B6B72699C7")) throw new Exception("GPT 2");
        ulong von = BitConverter.ToUInt64(b, (int)t + 32), bis = BitConverter.ToUInt64(b, (int)t + 40);
        var pfad = new MemoryStream(); var p = new BinaryWriter(pfad);
        p.Write(new byte[] { 4, 1, 42, 0 }); p.Write(2u); p.Write(von); p.Write(bis - von + 1); p.Write(b, (int)t + 16, 16); p.Write(new byte[] { 2, 2 });
        byte[] datei = Encoding.Unicode.GetBytes(@"\EFI\BOOT\BOOTX64.EFI" + "\0");
        p.Write(new byte[] { 4, 4 }); p.Write((ushort)(datei.Length + 4)); p.Write(datei); p.Write(new byte[] { 0x7F, 0xFF, 4, 0 });
        var alles = new MemoryStream(); var w = new BinaryWriter(alles);
        w.Write(1u); w.Write((ushort)pfad.Length); w.Write(Encoding.Unicode.GetBytes(NAME + "\0")); w.Write(pfad.ToArray());
        return alles.ToArray();
    }

    /// Starteinträge der Firmware: Nummer und Name. Ein leerer Name heißt belegt, aber nicht lesbar.
    static Dictionary<int, string> Eintraege()
    {
        var r = new Dictionary<int, string>(); byte[] folge = Lies("BootOrder") ?? new byte[0];
        foreach (int i in Enumerable.Range(0, folge.Length / 2).Select(k => (int)BitConverter.ToUInt16(folge, 2 * k)).Concat(Enumerable.Range(0, 256)).Distinct())
        {
            byte[] w = Lies("Boot" + i.ToString("X4"));
            if (w != null) r[i] = w.Length < 8 ? "" : Encoding.Unicode.GetString(w, 6, (w.Length - 6) & ~1).Split(new[] { '\0' })[0];
        }
        return r;
    }

    /// Eigenen Eintrag von einem früheren Mal entfernen, auch aus der Reihenfolge. Manche PCs melden sonst bei jedem Einschalten, dass der Stick fehlt.
    public static void Aufraeumen()
    {
        foreach (int nr in Eintraege().Where(e => e.Value == NAME).Select(e => e.Key))
        {
            byte[] folge = Lies("BootOrder") ?? new byte[0], ohne = Enumerable.Range(0, folge.Length / 2).Where(k => BitConverter.ToUInt16(folge, 2 * k) != nr).SelectMany(k => folge.Skip(2 * k).Take(2)).ToArray();
            if (ohne.Length > 0 && ohne.Length < folge.Length) Setze("BootOrder", ohne);
            Setze("Boot" + nr.ToString("X4"), new byte[0]); Log("Boot" + nr.ToString("X4") + " entfernt");
        }
    }

    /// Eigenen Eintrag anlegen und nur für den nächsten Start vormerken. Er steht am Ende der Reihenfolge: Manche PCs setzen einen Eintrag,
    /// der dort fehlt, ungefragt an die erste Stelle und suchen dann bei jedem Einschalten nach dem Stick.
    public static void NaechsterStart(int platte)
    {
        byte[] eintrag = Eintrag(Anfang(platte)); Aufraeumen(); var da = Eintraege();
        int nummer = Enumerable.Range(0, 256).First(i => !da.ContainsKey(i)); byte[] nr = BitConverter.GetBytes((ushort)nummer), folge = Lies("BootOrder") ?? new byte[0];
        Setze("Boot" + nummer.ToString("X4"), eintrag); if (folge.Length > 0) Setze("BootOrder", folge.Concat(nr).ToArray());
        Setze("BootNext", nr); Log("BootNext = " + nummer.ToString("X4") + ", Reihenfolge " + BitConverter.ToString(folge));
    }

#if TEST // Ordner statt Firmware, eine Datei je Variable
    static string Datei(string name) { return Path.Combine(Environment.GetEnvironmentVariable("NEONKERN_FIRMWARE"), name); }
    static byte[] Lies(string name) { return File.Exists(Datei(name)) ? File.ReadAllBytes(Datei(name)) : null; }
    static void Setze(string name, byte[] wert) { if (wert.Length == 0) File.Delete(Datei(name)); else File.WriteAllBytes(Datei(name), wert); }
    static byte[] Anfang(int platte) { return File.ReadAllBytes(Environment.GetEnvironmentVariable("NEONKERN_MBR")).Take(65536).ToArray(); }
#else
    static byte[] Anfang(int platte)
    {
        var b = new byte[65536];
        using (var h = CreateFile(@"\\.\PhysicalDrive" + platte, 0x80000000, 3, IntPtr.Zero, 3, 0, IntPtr.Zero))
        {
            if (h.IsInvalid) throw new System.ComponentModel.Win32Exception();
            using (var s = new FileStream(h, FileAccess.Read, b.Length)) if (s.Read(b, 0, b.Length) != b.Length) throw new IOException("GPT");
        }
        return b;
    }

    /// null: gibt es nicht (Fehler 203). Leer: gibt es, lässt sich aber nicht lesen.
    static byte[] Lies(string name)
    {
        Recht("SeSystemEnvironmentPrivilege"); var p = new byte[4096]; uint n = GetFirmwareEnvironmentVariable(name, GLOBAL, p, p.Length);
        return n == 0 && Marshal.GetLastWin32Error() == 203 ? null : p.Take((int)n).ToArray();
    }

    static void Setze(string name, byte[] wert) { if (!SetFirmwareEnvironmentVariableEx(name, GLOBAL, wert, (uint)wert.Length, 7)) throw new System.ComponentModel.Win32Exception(); }

    static void Recht(string name)
    {
        IntPtr t; var r = new Rechte { Anzahl = 1, Attribute = 2 };
        if (!OpenProcessToken(GetCurrentProcess(), 0x28, out t)) throw new System.ComponentModel.Win32Exception();
        try { if (!LookupPrivilegeValue(null, name, out r.Luid) || !AdjustTokenPrivileges(t, false, ref r, 0, IntPtr.Zero, IntPtr.Zero) || Marshal.GetLastWin32Error() != 0) throw new System.ComponentModel.Win32Exception(); }
        finally { CloseHandle(t); }
    }

    [StructLayout(LayoutKind.Sequential, Pack = 4)] struct Rechte { public uint Anzahl; public long Luid; public uint Attribute; }
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern Microsoft.Win32.SafeHandles.SafeFileHandle CreateFile(string name, uint zugriff, uint teilen, IntPtr sicherheit, uint art, uint attribute, IntPtr vorlage);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern uint GetFirmwareEnvironmentVariable(string name, string guid, byte[] puffer, int groesse);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern bool SetFirmwareEnvironmentVariableEx(string name, string guid, byte[] wert, uint groesse, uint attribute);
    [DllImport("kernel32.dll")] static extern IntPtr GetCurrentProcess();
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool OpenProcessToken(IntPtr prozess, uint zugriff, out IntPtr token);
    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)] static extern bool LookupPrivilegeValue(string system, string name, out long luid);
    [DllImport("advapi32.dll", SetLastError = true)] static extern bool AdjustTokenPrivileges(IntPtr token, bool alle, ref Rechte neu, int groesse, IntPtr alt, IntPtr laenge);
#endif
}
