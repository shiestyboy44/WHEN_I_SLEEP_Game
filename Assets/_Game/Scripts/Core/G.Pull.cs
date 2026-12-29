using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace WIS
{
    /// <summary>
    /// The pull. Ray doesn't really choose where he goes next; something takes him there. A soft light hangs over the
    /// place, motes drift ahead of him toward it, the edge of the picture warms on that side, and if he stands still
    /// long enough his head turns on its own. Q pulls harder. What the visitors wrote in red is a choice, so nothing
    /// pulls toward it unless the story says so.
    /// </summary>
    public static partial class G
    {
        class Goal { public double x, y, z; public bool red, dream; public string task; }
        class Mote { public Transform t; public Vector3 v, to; public float life, age, w; public Renderer r; }
        public static bool guideOn = true; public static Func<string, object> taskTo; static readonly List<Mote> motes = new List<Mote>(); static Transform mark, halo; static Renderer markR, haloR; static Goal goal; static bool goalChoice;
        static double pickT, idle, sayT = -99, flare, spawnT, markK; static readonly HashSet<string> said = new HashSet<string>(); public static double tug { get; private set; } public static double tugSide { get; private set; } public static bool tugRed { get; private set; } static MaterialPropertyBlock mpb;
        static readonly string[] LINES = { "This way.", "Go on, Ray.", "Keep going.", "You know the way.", "Over there, sweetheart.", "Go on." }, RED = { "Go on. They're waiting.", "Hold still, everybody.", "You know what we want." };
        /// <summary>The player did something: don't turn their head for them.</summary>
        public static void Stir() { if (idle > 0) idle = 0; }

        static Goal At(Handler h) { if (h == null || h.disabled) return null; var a = AnchorOf(h); return a == null ? null : new Goal { x = a.x, y = double.IsNaN(a.y) ? 1.0 : a.y, z = a.z }; }
        static Goal Nearest(IEnumerable<Goal> l) { Goal b = null; double bd = 1e9; foreach (var g in l) { if (g == null) continue; double d = Math.hypot(g.x - P.pos.x, g.z - P.pos.z); if (d < bd) { bd = d; b = g; } } return b; }
        static Goal Point(object spec, int depth = 0)
        {
            if (spec == null || spec == Opt.Nowhere || depth > 6) return null;
            switch (spec)
            {
                case Func<object> f: return Point(f(), depth + 1);
                case object[] l: foreach (var s in l) { var p = Point(s, depth + 1); if (p != null) return p; } return null;
                case System.Text.RegularExpressions.Regex r: return Nearest(handlers.Values.Where(h => !h.disabled && r.IsMatch(h.label)).Select(At));
                case Pt p: return new Goal { x = p.x, y = double.IsNaN(p.y) ? 1.1 : p.y, z = p.z };
                case string s:
                    if (s.StartsWith("zone:")) { var z = map.zones[s.Substring(5)]; return z == null || z.Has(P.pos.x, P.pos.z) ? null : new Goal { x = (z.x0 + z.x1) / 2, y = 1.2, z = (z.z0 + z.z1) / 2 }; }
                    if (s.StartsWith("anchor:")) { var a = map.anchors[s.Substring(7)]; return a == null ? null : new Goal { x = a.x, y = double.IsNaN(a.y) ? 1.1 : a.y, z = a.z }; }
                    if (s.StartsWith("npc:")) { var q = npcPos(s.Substring(4)); return q == null ? null : new Goal { x = q.x, y = 1.25, z = q.z }; }
                    if (s.EndsWith("*")) { var pre = s.Substring(0, s.Length - 1); return Nearest(handlers.Values.Where(h => h.id.StartsWith(pre)).Select(At)); }
                    return At(handlers[s]);
            }
            return null;
        }
        static Goal PickGoal()
        {
            goalChoice = false; var c = new List<Goal>(); int open = 0, unmapped = 0; bool choice = false;
            string only = carrying != null && errand.TryGetValue(carrying, out var e) && tasks.Any(k => k.id == e && !k.done) ? e : null;
            foreach (var k in tasks)
            {
                if (k.done || only != null && k.id != only) continue; open++; object spec = k.to ?? taskTo?.Invoke(k.id); if (k.wrong && spec == Opt.Nowhere) { goalChoice = true; return null; } if (spec == null) { if (k.wrong) choice = true; else unmapped++; continue; }
                var p = Point(spec); if (p != null) { p.red = k.wrong; p.task = k.id; c.Add(p); }
            }
            if (c.Count > 0) return Nearest(c);
            if (open == 0 || unmapped == open || choice)
            {
                foreach (var w in waiters) if (w.goal != null) { var p = Point(w.goal); if (p != null) c.Add(p); }
                if (c.Count == 0) foreach (var h in handlers.Values) if (h.once && !h.disabled && !h.o.riding && h.pri >= .8) { var p = At(h); if (p != null) c.Add(p); }
                if (c.Count > 0) { var p = Nearest(c); p.dream = true; p.red |= choice; return p; }
            }
            goalChoice = choice; return null;
        }
        /// <summary>Where the story wants him now. The test player walks there too.</summary>
        public static Vec Wanted() { var g = PickGoal(); return g == null ? null : new Vec(g.x, g.y, g.z); }
        static void PullWhisper(bool red, bool force) { if (t - sayT < (force ? 6 : 28)) return; sayT = t; var l = red ? RED : LINES; whisper(l[Math.floor(Math.random() * l.Length)], 2400); }
        static bool Pulling => started && guideOn && camOverride == null && busy == 0 && !dlg.open && P.riding == null && meter == null && picker == null && !lockMove && !Menus.open && map != null;
        static void PullLook(Goal g, double ms) { double d = Math.hypot(g.x - P.pos.x, g.z - P.pos.z); lookEase(g.x, g.z, Math.clamp(Math.atan2(g.y - P.eyeY, Math.max(.5, d)), -.5, .25), ms); }
        static void PullNow()
        {
            if (!Pulling) return; var g = PickGoal(); if (g == null) { if (goalChoice && t - sayT > 6) { sayT = t; whisper("It's yours to choose. (They know what they want.)", 2600); } return; }
            PullLook(g, 900); flare = 1.6; idle = 0; for (int i = 0; i < 5; i++) Spawn(g, i * .25f); PullWhisper(g.red, true);
        }
        static Transform Sprite(string mat, string name, out Renderer r) { var o = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer)); UnityEngine.Object.DontDestroyOnLoad(o); o.GetComponent<MeshFilter>().sharedMesh = CenterQuad; r = o.GetComponent<MeshRenderer>(); r.sharedMaterial = Library.I.Mat(mat); return o.transform; }
        static Mesh centerQuad; static Mesh CenterQuad { get { if (!centerQuad) { centerQuad = UnityEngine.Object.Instantiate(Library.I.UprightQuad); var v = centerQuad.vertices; for (int i = 0; i < 4; i++) v[i].y -= .5f; centerQuad.vertices = v; centerQuad.RecalculateBounds(); } return centerQuad; } }
        static void Spawn(Goal g, float delay = 0)
        {
            var m = motes.Find(o => o.life <= 0); if (m == null) { if (motes.Count >= 18) return; m = new Mote { t = Sprite("mote", "Mote", out var r), r = r }; motes.Add(m); }
            double dx = g.x - P.pos.x, dz = g.z - P.pos.z, d = Math.max(.01, Math.hypot(dx, dz)), ux = dx / d, uz = dz / d, side = R() * 1.2, ah = Math.min(1.2 + Math.random() * .8, d * .6), sp = 1.2 + Math.random() * .6;
            m.t.position = Space.U(P.pos.x + ux * ah - uz * side, 1.0 + Math.random() * .65, P.pos.z + uz * ah + ux * side); m.v = Space.U(ux * sp, (Math.random() - .3) * .12, uz * sp); m.to = Space.U(g.x, 0, g.z); m.life = 2.2f + (float)Math.random() * .8f; m.age = -delay; m.w = (float)Math.random() * 6; Paint(m.r, g.red ? new Color(1, .42f, .31f) : new Color(1, .75f, .38f), 0);
        }
        static void Paint(Renderer r, Color c, float a) { if (mpb == null) mpb = new MaterialPropertyBlock(); c.a = a; mpb.SetColor("_Color", c * a); r.SetPropertyBlock(mpb); }
        static void TickPull()
        {
            if (!mark) { mark = Sprite("pull_mark", "The pull", out markR); halo = Sprite("glow", "The pull (glow)", out haloR); }
            idle += dt; flare = Math.max(0, flare - dt); bool on = Pulling && Settings.pull || Pulling && (In.Pull || flare > 0); if ((pickT -= dt) <= 0) { pickT = .15; goal = on ? PickGoal() : null; } var g = on ? goal : null; double want = 0, fl = Math.min(1, flare);
            if (g != null)
            {
                double d = Math.hypot(g.x - P.pos.x, g.z - P.pos.z); want = d < 1.3 ? .25 : d > 70 ? 0 : d > 45 ? (70 - d) / 25 : 1; double b = Math.min(2.4, d) / Math.max(d, .01);
                if (d > 2.6 && !Solids.Clear(P.pos.x, P.pos.z, g.x - (g.x - P.pos.x) * b, g.z - (g.z - P.pos.z) * b)) want *= .6; want = Math.min(1, want * (g.dream ? .7 : 1) + fl * .5);
                mark.position = halo.position = Space.U(g.x, g.y + .45 + Math.sin(t * 1.7) * .06, g.z); mark.rotation = halo.rotation = EyeRot; double pulse = 1 + Math.sin(t * 3.1) * .12, far = Math.max(.34, d * .045) / .34;
                mark.localScale = Vector3.one * (float)(.34 * pulse * far * (1 + fl * .8)); halo.localScale = Vector3.one * (float)(1.0 * pulse * far * (1 + fl)); markCol = g.red ? new Color(1, .35f, .28f) : new Color(1, .69f, .31f);
            }
            markK += ((g != null ? want : 0) - markK) * Math.min(1, dt * 3); bool vis = markK > .01; if (markR.enabled != vis) markR.enabled = haloR.enabled = vis; if (vis) { Paint(markR, markCol, (float)markK); Paint(haloR, markCol, (float)markK * .45f); }
            if (g != null && (spawnT -= dt) <= 0 && Math.hypot(g.x - P.pos.x, g.z - P.pos.z) > 3) { spawnT = (In.Pull ? .12 : .55) + Math.random() * .2; Spawn(g); }
            foreach (var m in motes)
            {
                if (m.life <= 0) { m.r.enabled = false; continue; } m.age += (float)dt; if (m.age < 0) { m.r.enabled = false; continue; } m.w += (float)dt * 2.4f; var p = m.t.position + m.v * (float)dt; p.y += Mathf.Sin(m.w) * .12f * (float)dt; m.t.position = p; m.t.rotation = EyeRot;
                if (Vector3.Dot(m.to - new Vector3(p.x, 0, p.z), m.v) < 0) m.life = Mathf.Min(m.life, m.age + .25f); float u = m.age / m.life; m.r.enabled = u < 1; m.t.localScale = Vector3.one * .13f * (1 - u * .5f); Paint(m.r, g != null && g.red ? new Color(1, .42f, .31f) : new Color(1, .75f, .38f), on ? Mathf.Sin(Mathf.PI * Mathf.Min(1, u)) * .95f : 0); if (u >= 1) m.life = 0;
            }
            double a = g != null ? Math.wrap(Math.atan2(-(g.x - P.pos.x), -(g.z - P.pos.z)) - P.yaw) : 0, tw = g != null ? Math.clamp((Math.abs(a) - .75) / 1.1, 0, 1) * (g.red ? .55 : .42) : 0; tug += (tw - tug) * Math.min(1, dt * 2.5); if (g != null) { tugSide = a > 0 ? -1 : 1; tugRed = g.red; }
            if (g != null && idle > 7 && ease == null && Math.abs(a) > .3 && !scrubbing) { idle = -3; PullLook(g, 2600); PullWhisper(g.red, said.Add(g.task ?? "dream")); }
        }
        static Color markCol;
    }
}
