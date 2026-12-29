using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace WIS
{
    /// <summary>Talking, thinking, choosing, and the lines that come from nowhere.</summary>
    public static partial class G
    {
        public class Dialog { public bool open, typing; public string who = "", full = "", cls = ""; public int shown, sel; public string[] choices; public Action advance; public Action<int> pick; public Clock.Timer timer; public double closing; }
        public static readonly Dialog dlg = new Dialog();
        static readonly Dictionary<string, (double f, string cls)> SPEAKERS = new Dictionary<string, (double, string)> {
            { "THE MAN", (0, "visitor") }, { "THE WOMAN", (0, "visitor") }, { "THE CHILD", (0, "visitor") }, { "MR. PATCHES", (0, "visitor") }, { "RAY", (300, "") }, { "MOM", (520, "") }, { "DAD", (210, "") }, { "SARAH", (760, "") }, { "MR. KESSLER", (250, "") }, { "TINA", (480, "") },
            { "MRS. ABERNATHY", (600, "") }, { "MR. MULDOON", (190, "") }, { "BENNY", (330, "") }, { "WHBK RADIO", (410, "radio") }, { "MR. KESSLER (MACHINE)", (250, "radio") }, { "CUSTOMER", (560, "") }, { "MRS. HALLORAN", (580, "") }, { "MR. DORSEY", (230, "") }, { "MR. FERRIS", (280, "") }, { "DEPUTY RUIZ", (240, "") },
            { "MR. JENKINS", (200, "") }, { "PASTOR LOWELL", (260, "") }, { "POLICE RADIO", (380, "radio") }, { "TV", (400, "radio") }, { "CAR RADIO", (400, "radio") }, { "MOM (THROUGH THE DOOR)", (520, "muffled") }, { "DAD (THROUGH THE DOOR)", (210, "muffled") }, { "OFFICER", (230, "") }, { "JUDGE", (180, "") }, { "PROSECUTOR", (500, "") }, { "LAWYER", (270, "") }, { "BAILIFF", (200, "") }, { "GUARD", (220, "") } };
        /// <summary>Whose mouth moves for which name.</summary>
        public static readonly Dictionary<string, string> speakerIds = new Dictionary<string, string> { { "MOM", "carol" }, { "DAD", "ray" }, { "SARAH", "lily" }, { "MR. KESSLER", "kessler" }, { "TINA", "tina" }, { "BENNY", "benny" }, { "MRS. ABERNATHY", "abernathy" }, { "MR. MULDOON", "muldoon" }, { "THE MAN", "man" }, { "THE WOMAN", "woman" }, { "THE CHILD", "child" }, { "CUSTOMER", "customer" }, { "MR. JENKINS", "driver" }, { "MR. FERRIS", "ferris" }, { "MR. DORSEY", "dorsey" }, { "MRS. HALLORAN", "halloran" }, { "DEPUTY RUIZ", "ruiz" }, { "PASTOR LOWELL", "pastor" }, { "JUDGE", "judge" }, { "PROSECUTOR", "prosecutor" }, { "LAWYER", "lawyer" }, { "BAILIFF", "bailiff" }, { "GUARD", "guard" } };

        public static Task say(string who, string text, Opt o = null)
        {
            var done = new TaskCompletionSource<bool>(); busy++; int gen = generation; SPEAKERS.TryGetValue(who ?? "", out var sp); string cls = sp.cls ?? "";
            if (dlg.timer != null) dlg.timer.dead = true; dlg.open = true; dlg.who = who ?? ""; dlg.cls = cls != "" ? cls : dlg.who == "" ? "note" : ""; dlg.full = text; dlg.shown = 0; dlg.typing = true; dlg.choices = null; talker = who != null && speakerIds.TryGetValue(who, out var id) ? id : null;
            bool visitor = cls == "visitor"; double speed = (o?.speed ?? (visitor ? 42 : 24)) * Settings.TextSpeed; if (visitor) A.drone(true);
            Action close = null; close = () => { if (gen != generation) return; dlg.advance = null; talker = null; A.drone(false); busy--; dlg.open = false; dlg.closing = .06; done.TrySetResult(true); };
            Action finish = () => { if (dlg.timer != null) dlg.timer.dead = true; dlg.typing = false; dlg.shown = dlg.full.Length; if (o?.auto != null) { var mine = dlg.advance; JS.setTimeout(() => { if (dlg.advance == mine && mine != null) mine(); }, o.auto.Value); } };
            dlg.advance = () => { if (dlg.typing) finish(); else close(); };
            dlg.timer = JS.setInterval(() =>
            {
                dlg.shown++; char c = dlg.shown <= dlg.full.Length ? dlg.full[dlg.shown - 1] : ' '; if (dlg.shown % 2 == 0 && char.IsLetterOrDigit(c)) { if (visitor) A.visitorVoice(who); else if (sp.f > 0) A.voice(sp.f, cls); }
                if (dlg.shown >= dlg.full.Length) finish();
            }, speed);
            return done.Task;
        }
        public static Task note(string text, Opt o = null) => say("", text, o);
        /// <summary>Two or three things to answer. What you pick is said out loud, unless it's in brackets.</summary>
        public static Task<int> choose(string[] opts, Opt o = null)
        {
            var done = new TaskCompletionSource<int>(); busy++; int gen = generation; if (dlg.timer != null) dlg.timer.dead = true; dlg.open = true; dlg.typing = false; dlg.cls = "choosing"; dlg.who = ""; dlg.full = o?.prompt ?? ""; dlg.shown = dlg.full.Length; dlg.choices = opts; dlg.sel = 0; talker = null;
            dlg.pick = async i => { if (dlg.choices != opts || i < 0 || i >= opts.Length) return; dlg.choices = null; dlg.pick = null; dlg.advance = null; A.uiChoice(); busy--; if (opts[i][0] != '(' && !(o?.silent ?? false)) await say("RAY", opts[i]); else { dlg.open = false; dlg.closing = .06; } if (gen == generation) done.TrySetResult(i); };
            dlg.advance = () => dlg.pick?.Invoke(dlg.sel); return done.Task;
        }

        // ---- text that isn't said by anybody
        public class Line { public string text = "", sub = ""; public double until, k; public bool on; }
        public static readonly Line whisperLine = new Line(), cardLine = new Line(); static double whisperT;
        public static void whisper(string text, double ms = 4200) { whisperLine.text = text; whisperLine.on = true; whisperLine.until = Clock.now + ms / 1000; A.whisper(); }
        public static Task card(string text, double ms = 2400, string sub = null)
        {
            cardLine.text = text; cardLine.sub = sub ?? ""; cardLine.on = true; A.uiCard(); var done = new TaskCompletionSource<bool>(); JS.setTimeout(() => { cardLine.on = false; JS.setTimeout(() => { done.TrySetResult(true); }, 700); }, ms); return done.Task;
        }
        static void TickLines()
        {
            if (whisperLine.on && Clock.now > whisperLine.until) whisperLine.on = false; whisperLine.k += ((whisperLine.on ? 1 : 0) - whisperLine.k) * Math.min(1, dt * 3.2); cardLine.k += ((cardLine.on ? 1 : 0) - cardLine.k) * Math.min(1, dt * 5); if (dlg.closing > 0) dlg.closing -= dt;
            if (fading) { fadeT += dt * 1000; double k = Math.min(1, fadeT / fadeMs), e = k * k * (3 - 2 * k); post.uFade.value = fadeFrom + (fadeTo - fadeFrom) * e; if (k >= 1) { fading = false; var d = fadeDone; fadeDone = null; d?.TrySetResult(true); } }
            if (flashing) { flashT += dt * 1000; flashK = Math.max(0, 1 - flashT / flashMs); if (flashK <= 0) flashing = false; }
        }

        // ---- light and dark
        static bool fading, flashing; static double fadeT, fadeMs, fadeFrom, fadeTo, flashT, flashMs; static TaskCompletionSource<bool> fadeDone; public static double flashK { get; private set; } public static Color flashCol { get; private set; } = Color.white;
        /// <summary>0 is black, 1 is the full picture.</summary>
        public static Task fade(double to, double ms = 900) { var old = fadeDone; fadeFrom = post.uFade.value; fadeTo = to; fadeMs = Math.max(1, ms); fadeT = 0; fading = true; fadeDone = new TaskCompletionSource<bool>(); var t = fadeDone.Task; old?.TrySetResult(true); return t; }
        public static void cut() { fading = false; var old = fadeDone; fadeDone = null; post.uFade.value = 0; old?.TrySetResult(true); }
        public static void flash(double ms = 500, string color = "#ffffff") { flashCol = Space.Hex(color); flashK = 1; flashT = 0; flashMs = ms; flashing = true; }
        /// <summary>Stay white until told otherwise.</summary>
        public static void flashHold() { flashCol = Color.white; flashK = 1; flashing = false; }
        public static void flashFade(double ms) { flashT = 0; flashMs = ms; flashing = true; }

        // ---- the list
        public class TaskItem { public string id, text, how, prog; public bool done, wrong; public object to; public double age, doneAge, bump; }
        public class TaskList : IEnumerable<TaskItem>
        {
            readonly List<TaskItem> l = new List<TaskItem>(); public TaskItem this[string id] { get { for (int i = l.Count - 1; i >= 0; i--) if (l[i].id == id) return l[i]; return null; } }
            public void Add(TaskItem t) { l.RemoveAll(x => x.id == t.id); l.Add(t); } public void Clear() => l.Clear(); public int Count => l.Count;
            public IEnumerator<TaskItem> GetEnumerator() => new List<TaskItem>(l).GetEnumerator(); System.Collections.IEnumerator System.Collections.IEnumerable.GetEnumerator() => GetEnumerator();
        }
        public static readonly TaskList tasks = new TaskList();
        public static void task(string id, string text, Opt o = null) { var k = tasks[id]; if (k != null && !k.done) return; tasks.Add(new TaskItem { id = id, text = text, wrong = o?.wrong ?? false, to = o != null && o.Has("to") ? o.to : null }); if (!(o?.quiet ?? false)) A.uiTask(o?.wrong ?? false); }
        public static void setTask(string id, string text) { var k = tasks[id]; if (k != null) k.text = text; }
        public static void progress(string id, double n, double total) { var k = tasks[id]; if (k == null || k.done) return; var s = $"{(int)n}/{(int)total}"; if (k.prog == s) return; k.prog = s; k.bump = 1; if (n > 0) A.uiProgress(); }
        public static void done(string id, string how = null) { var k = tasks[id]; if (k == null || k.done) return; k.done = true; k.how = how ?? ""; A.uiDone(k.wrong ? "wrong" : how); }
        public static bool isDone(string id) { var k = tasks[id]; return k != null && k.done; }
        public static void clearTasks() { tasks.Clear(); said.Clear(); }

        // ---- waiting for something to be true
        class Waiter { public Func<bool> pred; public TaskCompletionSource<bool> done; public object goal; } static readonly List<Waiter> waiters = new List<Waiter>();
        public static Task waitFor(Func<bool> pred, object goal = null) { var w = new Waiter { pred = pred, goal = goal, done = new TaskCompletionSource<bool>() }; waiters.Add(w); return w.done.Task; }
        public static Task waitTasks(params string[] ids) => waitFor(() => { foreach (var i in ids) if (!isDone(i)) return false; return true; });
        public static Task waitZone(string name) => waitFor(() => inZone(name), "zone:" + name);
        public static Task waitNear(double x, double z, double r) => waitFor(() => near(x, z, r), new Pt { x = x, z = z });
        static void TickWaiters() { for (int i = waiters.Count - 1; i >= 0; i--) { if (i >= waiters.Count) continue; var w = waiters[i]; bool ok = false; try { ok = w.pred(); } catch (Exception e) { Debug.LogException(e); waiters.RemoveAt(i); continue; } if (ok) { waiters.RemoveAt(i); w.done.TrySetResult(true); } } }

        // ---- pockets, date
        public static readonly List<string> inv = new List<string>(); public static double invBump; public static string dayName = "";
        public static void give(string item) { if (!inv.Contains(item)) inv.Add(item); A.uiGive(); invBump = 1; } public static void take(string item) => inv.Remove(item); public static void renderInv() { }
        public static void setDay(string s) => dayName = s;
    }
}
