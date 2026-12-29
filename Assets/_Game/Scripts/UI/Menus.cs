using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace WIS
{
    /// <summary>The title, the pause, the options, the chapters and the endings you found.</summary>
    public class Menus : MonoBehaviour
    {
        class Item { public string label; public Action go; public Func<string> value; public Action<int> turn; public string note; public bool head; public Color? col; }
        class Page { public string name, title, sub, foot; public List<Item> items = new List<Item>(); public int sel; public Action back; public float x = 30, y = 96, w = 200, gap = 14; public bool dim, logo; public int cols = 1; }
        static Menus I; static Page page; static readonly Stack<Page> stack = new Stack<Page>(); RectTransform root; PixelBox shade, logo, cursor; PixelText title, sub, foot, note; readonly List<PixelText> labels = new List<PixelText>(), values = new List<PixelText>(); float inK;
        static readonly Color Paper = Space.Hex("#d8d2c0"), Dim = Space.Hex("#8c8878"), Amber = Space.Hex("#e8b060"), Red = Space.Hex("#b8302a");
        public static bool open => page != null; public static bool hidesHud => page != null && page.name != "pause" && page.name != "options" || page != null && !G.started; public static string current => page?.name;

        public static void Make()
        {
            I = Hud.Root.gameObject.AddComponent<Menus>(); var r = I.root = Hud.Group("Menus", Hud.Root); I.shade = Hud.Box(r, new Color(0, 0, 0, .66f)); I.logo = Hud.Box(r, Color.white); I.logo.picture = Library.I.Tex("title_logo"); I.cursor = Hud.Box(r, new Color(.91f, .69f, .38f, .14f)); I.title = Hud.Text(r, Paper, PixelText.Align.Left, 2); I.sub = Hud.Text(r, Dim); I.foot = Hud.Text(r, Dim, PixelText.Align.Left); I.note = Hud.Text(r, Dim); r.gameObject.SetActive(false);
        }
        static void Go(Page p, bool push = true) { if (push && page != null) stack.Push(page); page = p; I.inK = 0; while (p.sel < p.items.Count && p.items[p.sel].head) p.sel++; }
        public static void Close() { page = null; stack.Clear(); Cursor(); }
        static void Back() { if (page?.back != null) { page.back(); return; } if (stack.Count > 0) { page = stack.Pop(); I.inK = 0; } }
        /// <summary>The mouse belongs to the game while you play, and to you in a menu.</summary>
        public static void Cursor() { bool free = page != null || !G.started; UnityEngine.Cursor.lockState = free || In.bot ? CursorLockMode.None : CursorLockMode.Locked; UnityEngine.Cursor.visible = free; }

        // ---------------- pages
        public static readonly (string key, string label, string sub)[] Chapters = { ("day1", "Monday", "October 23"), ("day2", "Tuesday", "October 24"), ("day3", "Wednesday", "October 25"), ("day4", "Thursday", "October 26"), ("day5", "Friday", "October 27"), ("nowhere", "Nowhere to Go", "October 28"), ("lastnight", "Hold Still, Halbrook", "October 29"), ("grove", "The Hanging Tree", "After") };
        public static void Title()
        {
            stack.Clear(); page = null; var p = new Page { name = "title", logo = true, y = 122, x = 26, w = 150, gap = 15, foot = "Headphones. Lights off. It's slow on purpose." }; var ch = Chapters.FirstOrDefault(c => c.key == Save.I.chapter);
            if (ch.key != null && ch.key != "day1") p.items.Add(new Item { label = "Continue", note = ch.label, go = () => Story.I.start(ch.key, true) });
            p.items.Add(new Item { label = "Wake up", note = ch.key != null && ch.key != "day1" ? "From Monday" : null, go = () => Story.I.start("day1") }); p.items.Add(new Item { label = "Start from", note = "Pick a day", go = ChapterPage }); int n = Story.ENDS.Count(e => Save.I.Of(e.k) != null); p.items.Add(new Item { label = "Endings", note = n + " of 3 found", go = Gallery });
            p.items.Add(new Item { label = "Options", go = Options }); p.items.Add(new Item { label = "Controls", go = Controls }); p.items.Add(new Item { label = "Leave", go = Application.Quit }); p.back = () => { }; Go(p, false); Cursor();
        }
        static void ChapterPage() { var p = new Page { name = "chapters", title = "Start from", dim = true, y = 62, w = 240 }; foreach (var c in Chapters) p.items.Add(new Item { label = c.label, note = c.sub, go = () => Story.I.start(c.key) }); p.foot = "A later day begins as if you had listened to them so far."; Go(p); }
        public static void Pause()
        {
            if (page != null || !G.started) return; var p = new Page { name = "pause", title = "Paused", dim = true, y = 84 }; p.back = () => { Close(); }; p.items.Add(new Item { label = "Go on", go = Close }); p.items.Add(new Item { label = "Options", go = Options }); p.items.Add(new Item { label = "Controls", go = Controls }); p.items.Add(new Item { label = "Back to the title", note = "The day starts over next time", go = () => { Close(); JS.Run(Story.I.title); } }); Go(p); Cursor();
        }
        static Item Slider(string l, Func<double> get, Action<double> set, double lo, double hi) => new Item { label = l, value = () => { int n = Mathf.RoundToInt((float)((get() - lo) / (hi - lo) * 10)); return new string('■', n) + new string('·', 10 - n); }, turn = d => { set(Math.clamp(get() + d * (hi - lo) / 10, lo, hi)); Settings.Save(); } };
        static Item Toggle(string l, Func<bool> get, Action<bool> set, string note = null, string on = "On", string off = "Off") => new Item { label = l, note = note, value = () => get() ? on : off, turn = d => { set(!get()); Settings.Save(); }, go = () => { set(!get()); Settings.Save(); } };
        static void Options()
        {
            var p = new Page { name = "options", title = "Options", dim = true, y = 58, w = 250, gap = 14 }; p.items.Add(Slider("Sound", () => Settings.volume, v => Settings.volume = v, 0, 1)); p.items.Add(Slider("Music", () => Settings.music, v => Settings.music = v, 0, 1)); p.items.Add(Slider("Look speed", () => Settings.mouse, v => Settings.mouse = v, .2, 2.2)); p.items.Add(Slider("Brightness", () => Settings.brightness, v => Settings.brightness = v, .7, 1.5));
            p.items.Add(new Item { label = "Text speed", value = () => new[] { "Slow", "Normal", "Fast" }[Settings.text], turn = d => { Settings.text = (Settings.text + d + 3) % 3; Settings.Save(); } }); p.items.Add(Toggle("Something guides you", () => Settings.pull, v => Settings.pull = v, "The light and the motes. Q still asks which way.")); p.items.Add(Toggle("Colour dither", () => Settings.dither, v => Settings.dither = v)); p.items.Add(Toggle("Old television", () => Settings.crt, v => Settings.crt = v)); p.items.Add(Toggle("Wobbly walls", () => Settings.warp, v => Settings.warp = v, "The old console's rounding. Turn it off if it makes you queasy.")); p.items.Add(Toggle("Full screen", () => Settings.full, v => { Settings.full = v; Settings.ApplyScreen(); })); p.items.Add(new Item { label = "Back", go = Back }); Go(p);
        }
        static void Controls()
        {
            var p = new Page { name = "controls", title = "Controls", dim = true, y = 58, w = 280, gap = 13 }; foreach (var (a, b) in new[] { ("Walk", "W A S D"), ("Look", "Mouse, or arrows"), ("Run", "Shift"), ("Crouch", "C"), ("Use, talk, next line", "E"), ("Do a chore", "Hold E"), ("Answer", "1  2  3"), ("Which way?", "Q"), ("Pause", "Esc") }) p.items.Add(new Item { label = a, value = () => b, head = true }); p.items.Add(new Item { label = "Back", go = Back }); p.foot = "A gamepad works too: A uses, Y asks which way, B crouches."; Go(p);
        }
        public static void Gallery()
        {
            var p = new Page { name = "gallery", title = "Endings", dim = true, y = 74, w = 300, gap = 13 }; int got = 0;
            foreach (var e in Story.ENDS)
            {
                var r = Save.I.Of(e.k); if (r != null) got++; p.items.Add(new Item { label = e.n + (r != null ? "  " + e.t : "  ? ? ?"), head = true, col = r != null ? Paper : Dim }); if (r == null) { p.items.Add(new Item { label = "  Not found yet. " + e.hint, head = true, col = Dim }); continue; }
                if (e.k == "weird") foreach (var who in r.who.Count > 0 ? r.who : new List<string> { "kessler" }) p.items.Add(new Item { label = "Play back: " + Story.SPARED[who][1] + " spared", note = e.d, go = () => Story.I.playEnding("weird", who) }); else p.items.Add(new Item { label = "Play back", note = e.d, go = () => Story.I.playEnding(e.k) }); if (e.k == "bad") p.items.Add(new Item { label = "From the hanging tree", note = e.d, go = () => Story.I.playEnding("tree") });
            }
            p.sub = got > 0 ? got + " of 3 found. Play any of them back." : "You haven't reached an ending yet."; p.items.Add(new Item { label = "Back", go = Back }); Go(p);
        }
        public static void End(string head, string text, string stats)
        {
            stack.Clear(); page = null; var p = new Page { name = "end", title = "Did you sleep well?", y = 150, w = 200, x = 30 }; p.sub = head + "\n" + text + "\n" + stats; p.items.Add(new Item { label = "Endings", go = Gallery }); p.items.Add(new Item { label = "Back to the title", go = () => { Close(); JS.Run(Story.I.title); } }); p.back = () => { };
            p.foot = "This story deals with violence and suicide. If you're struggling or having thoughts of suicide, you're not alone. In the US call or text 988, or find a line near you at findahelpline.com."; Go(p, false); Cursor();
        }

        // ---------------- drawing and moving through them
        void Update()
        {
            if (page == null) { if (root.gameObject.activeSelf) root.gameObject.SetActive(false); return; } if (!root.gameObject.activeSelf) root.gameObject.SetActive(true); var p = page; float W = Rig.W, H = Rig.H; inK = Mathf.Min(1, inK + Time.unscaledDeltaTime * 5);
            if (In.Up) Step(-1); if (In.Down) Step(1); var mo = Rig.Mouse; Draw(p, W, H, mo, out int hover); if (hover >= 0 && In.MouseMoved && hover != p.sel) { p.sel = hover; A.uiTick(); }
            var it = p.sel < p.items.Count ? p.items[p.sel] : null; if (it != null && it.turn != null) { if (In.Left) { it.turn(-1); A.uiTick(); } if (In.Right) { it.turn(1); A.uiTick(); } }
            if (it != null && (In.UseDown && !In.Click || In.Click && hover == p.sel)) { if (it.go != null) { A.uiPick(0); it.go(); return; } if (it.turn != null) { it.turn(1); A.uiTick(); } } if (In.Back) { A.uiTick(); Back(); }
        }
        void Step(int d) { int n = page.items.Count, s = page.sel; for (int i = 0; i < n; i++) { s = (s + d + n) % n; if (!page.items[s].head) break; } if (s != page.sel) { page.sel = s; A.uiTick(); } }
        void Draw(Page p, float W, float H, Vector2 mo, out int hover)
        {
            hover = -1; shade.enabled = p.dim || p.name == "end"; Hud.At(shade, 0, 0, W, H); logo.enabled = p.logo && logo.picture; if (logo.enabled) Hud.At(logo, p.x - 8, 14, logo.picture.width, logo.picture.height); float s = Mathf.Round((1 - inK) * -10); title.enabled = p.title != null; if (p.title != null) { title.text = p.title; Hud.At(title, p.x + s, p.name == "end" ? 24 : 28, W - 40, 26); }
            sub.enabled = p.sub != null || p.logo; sub.text = p.logo ? "HALBROOK  ·  OCTOBER 1989" : p.sub ?? ""; float sy = p.logo ? 14 + (logo.picture ? logo.picture.height : 60) + 8 : p.name == "end" ? 52 : 54; Hud.At(sub, p.x + s, sy, Mathf.Min(W - 60, 340), 90); float y = p.name == "end" ? Mathf.Max(p.y, sy + sub.Height + 10) : p.y; if (p.name == "gallery") y = 74;
            while (labels.Count < p.items.Count) { labels.Add(Hud.Text(root, Paper)); values.Add(Hud.Text(root, Amber, PixelText.Align.Right)); } cursor.enabled = false; note.enabled = false;
            for (int i = 0; i < labels.Count; i++)
            {
                bool v = i < p.items.Count; labels[i].enabled = v; values[i].enabled = v && p.items[i].value != null; if (!v) continue; var it = p.items[i]; bool sel = i == p.sel && !it.head; labels[i].text = it.label; labels[i].color = it.col ?? (it.head ? Dim : sel ? Amber : Paper); Hud.At(labels[i], p.x + s + (sel ? 4 : 0), y, p.w + 80, 12); if (values[i].enabled) { values[i].text = it.value(); values[i].color = sel ? Amber : Dim; Hud.At(values[i], p.x + s, y, p.w, 12); }
                if (sel) { cursor.enabled = true; Hud.At(cursor, p.x + s - 6, y - 3, p.w + 12, 13); if (it.note != null) { note.enabled = true; note.text = it.note; Hud.At(note, p.x, H - (p.foot != null ? 44 : 30), W - p.x * 2, 26); } } if (!it.head && mo.y >= y - 3 && mo.y < y - 3 + p.gap && mo.x > p.x - 10 && mo.x < p.x + p.w + 10) hover = i; y += p.gap;
            }
            foot.enabled = p.foot != null; if (p.foot != null) { foot.text = p.foot; Hud.At(foot, p.x, 0, W - p.x * 2, 60); Hud.At(foot, p.x, H - 16 - foot.Height + 6, W - p.x * 2, 60); if (note.enabled) Hud.At(note, p.x, H - 16 - foot.Height - note.Height, W - p.x * 2, 26); }
        }
    }
}
