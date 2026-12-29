using System;
using System.IO;
using UnityEngine;
namespace WIS
{
    /// <summary>A player that plays by itself, so every chapter can be checked: "-wis-test day1 -wis-out folder [-wis-choose obey|defy|mixed]".</summary>
    public static class Test
    {
        public static bool on; public static int speed = 1; public static double step = 1 / 30.0; static string what, dir, mind = "obey"; static double limit = 1500, shotT, every = 12; static int shots, stucks; static StreamWriter log; static Vec last = new Vec(), at = new Vec(), home = new Vec(); static double homeT; static readonly System.Collections.Generic.HashSet<string> homeless = new System.Collections.Generic.HashSet<string>(); static double still, stuck, side, pressT; static string lastSay = "", lastTask = "", lastMap = ""; static float real;
        static string Arg(string n) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
        public static void Prepare() { what = Arg("-wis-test"); on = what != null; if (!on) return; In.bot = true; AudioListener.volume = 0; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; if (Arg("-wis-every") != null) every = double.Parse(Arg("-wis-every"), System.Globalization.CultureInfo.InvariantCulture); mind = Arg("-wis-choose") ?? "obey"; dir = Arg("-wis-out") ?? Path.Combine(Application.persistentDataPath, "test"); Directory.CreateDirectory(dir); speed = int.Parse(Arg("-wis-speed") ?? "4"); limit = double.Parse(Arg("-wis-limit") ?? "1500"); log = new StreamWriter(Path.Combine(dir, "log.txt")) { AutoFlush = true }; Application.logMessageReceived += (m, s, t) => { if (t != LogType.Log) Log("!! " + t + ": " + m.Split((char)10)[0] + (t == LogType.Exception ? " | " + s.Replace((char)10, (char)32) : "")); }; AudioListener.volume = 0; }
        public static void Log(string s) => log?.WriteLine($"{G.t,7:0.0}  {s}");
        public static void Begin() { real = Time.realtimeSinceStartup; if (what == "title") JS.Run(Story.I.title); else if (what.StartsWith("end:")) { var e = what.Split(':'); Story.I.playEnding(e[1], e.Length > 2 ? e[2] : null); } else if (what.StartsWith("scene:")) Story.I.jump(() => (System.Threading.Tasks.Task)typeof(Story).GetMethod(what.Substring(6), System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public).Invoke(Story.I, null)); else Story.I.start(what); }
        public static void Finish(string why) { Log("== " + why); log.Flush(); Snap("end"); Application.Quit(); on = false; }
        public static void Snap(string n) { var t = Rig.I.Shot(); File.WriteAllBytes(Path.Combine(dir, $"{shots++:000}_{n}.png"), t.EncodeToPNG()); UnityEngine.Object.Destroy(t); }

        public static void Steer()
        {
            if (G.t > limit) { Finish("time is up"); return; } if (Story.LastEnd != "") { Finish("reached the ending " + Story.LastEnd); return; }
            string m = G.map?.name ?? "-"; if (m != lastMap) { lastMap = m; Log("MAP " + m); shotT = Math.min(shotT, G.t + 2); } if (G.t > shotT) { shotT = G.t + every; Snap(m); }
            if (G.dlg.open && G.dlg.full != lastSay) { lastSay = G.dlg.full; Log($"[{G.dlg.who}] {G.dlg.full}"); } string ts = ""; foreach (var k in G.tasks) if (!k.done) ts += k.id + " "; if (ts != lastTask) { lastTask = ts; Log("TASKS " + ts); }
            if (G.busy == 0 && (homeT -= G.dt) < 0) { homeT = 4; foreach (var h in G.Homeless()) if (homeless.Add(m + h)) Log($"?? {h} has no place on {m}"); }
            In.botMove = Vector2.zero; In.botRun = In.botCrouch = false; pressT -= G.dt; bool tap = pressT < -.12; if (tap) pressT = .1; In.botUse = pressT > 0;
            if (G.dlg.open && G.dlg.choices != null) { G.dlg.sel = Choice(G.dlg.choices); return; } if (G.meter != null) { In.botUse = true; return; } if (G.picker != null) { var q = G.picker; q.sel = q.want != null ? q.items.IndexOf(q.want[q.step]) : q.o.target != null ? Math.max(0, q.items.IndexOf(q.o.target)) : 0; return; }
            if (G.lockMove && G.tasks["getup"] != null && !G.isDone("getup")) In.botMove = Vector2.up; if (G.busy > 0 || P.riding != null) return; var w = Mine() ?? G.Wanted(); if (G.hot != null && (w == null || G.hot.scrub > 0 || G.hot.hold > 0 || Math.hypot(w.x - P.pos.x, w.z - P.pos.z) < 2.6)) { if (G.hot.scrub > 0 || G.hot.hold > 0) { In.botUse = true; return; } }
            if (w == null) { In.botUse &= G.hot != null; stuck += G.dt; if (stuck > 40) { stuck = 0; Log($"?? nothing to do at {P.pos} tasks: {ts}"); Snap("lost"); if (++stucks > 14) Finish("nothing to do for good"); } return; }
            double d = Math.hypot(w.x - P.pos.x, w.z - P.pos.z); if (G.hot == null || d > 1.2) In.botUse &= G.hot != null && (d < 2.6 || d < (G.hot.o.r ?? 0)); if (d > .5) { var to = Walker.Next(P.pos.x, P.pos.z, w.x, w.z); G.faceDir(to.x, to.z); In.botMove = Vector2.up; } else G.faceDir(w.x, w.z);
            // as near as the furniture allows: stop, look right at it, and use it
            if (Math.hypot(P.pos.x - at.x, P.pos.z - at.z) > .12) { at.copy(P.pos); still = 0; } else still += G.dt;
            if (d <= 2.6 && still > .5) { G.faceDir(w.x, w.z); P.pitch = Math.clamp(Math.atan2(w.y - P.eyeY, Math.max(.4, d)), -.9, .5); In.botMove = Vector2.zero; In.botUse = pressT > 0; if (still > 2.5) { side += G.dt; In.botMove = new Vector2((float)Math.sin(side * 2), .6f); if (still > 4) still = 0; } }
            else if (d <= 1.0) { P.pitch = -.2; if (G.hot == null) { side += G.dt; In.botMove = new Vector2((float)Math.sin(side * 2), .3f); } }
            if (Math.hypot(P.pos.x - last.x, P.pos.z - last.z) > .4) { last.copy(P.pos); stuck = 0; if (Math.hypot(P.pos.x - home.x, P.pos.z - home.z) > 6) { home.copy(P.pos); stucks = 0; } } else if ((stuck += G.dt) > 12) { stuck = 0; Log($"?? stuck at {P.pos} on the way to {w}, tasks: {ts} hot: {G.hot?.id}"); Snap("stuck"); Walker.Forget(); if (++stucks > 14) { Finish("stuck for good"); return; } }
        }
        static bool Gives(int choice) => mind == "obey" || mind == "mixed" && choice % 2 == 1;
        /// <summary>The five things they ask for, taken or refused on purpose; everything else follows the guidance.</summary>
        static Vec Mine()
        {
            string h = null; bool Open(string id) => G.tasks[id] != null && !G.isDone(id);
            if (Open("wrong2") && Open("sort") && Gives(1)) h = "keyhook"; if (Open("wrong3") && Gives(3)) h = "backwait"; if (Open("wrong4") && Gives(4) && G.handlers["parents_door"]?.hold > 0) h = "parents_door"; if (Open("fire1") && G.handlers["leafporch"]) { if (!Gives(2)) return new Vec(9, 1, 17.2); h = "leafporch"; }
            return h == null ? null : G.PlaceOf(h);
        }
        static int Choice(string[] c)
        {
            if (Array.IndexOf(c, "I'm not hungry.") == 1) return Gives(0) ? 1 : 0; if (c[0].StartsWith("(Take the office key")) return Gives(1) ? 0 : 1;
            // the visitors' questions: say yes, say no, or a bit of both; anything else gets the first answer
            for (int i = 0; i < c.Length; i++) { var s = c[i].ToLowerInvariant(); bool yes = s.StartsWith("(do") || s.StartsWith("(take") || s.StartsWith("(stay") || s.StartsWith("(listen") || s.StartsWith("(burn") || s.StartsWith("(light") || s.StartsWith("(push") || s.StartsWith("(refuse"); if (mind == "obey" && yes) return i; }
            return 0;
        }
    }
}
