using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace WIS
{
    /// <summary>Something you can do right now: look at a thing, talk to a person, hold E on a chore.</summary>
    public class Handler
    {
        public string id, label; public Func<Task> fn; public Opt o; public double t, scrub, hold; public bool disabled; public double pri => o.pri ?? 0; public bool once => o.once;
        public static implicit operator bool(Handler h) => h != null;
    }

    public static partial class G
    {
        public static readonly Dict<Handler> handlers = new Dict<Handler>(); public static Handler hot { get; private set; } public static bool scrubbing { get; private set; } static double strokeT, strokePh, holdSnd; static string toolWanted;

        public static void on(string id, string label, Func<Task> fn, Opt o = null) { o = o ?? new Opt(); handlers[id] = new Handler { id = id, label = label, fn = fn, o = o, scrub = o.scrub ?? 0, hold = o.hold ?? 0 }; }
        public static void on(string id, string label, Action fn, Opt o = null) => on(id, label, () => { fn(); return Task.CompletedTask; }, o);
        public static void off(string id) => handlers.Remove(id);

        static Pt AnchorOf(Handler h)
        {
            var a = h.o.at != null ? h.o.at() : map.anchors[h.id]; if (a != null) return a; var q = npcPos(h.id); return q == null || !npcs[h.id].p.g.visible ? null : new Pt { x = q.x, y = 1.25, z = q.z, r = 1.9 };
        }
        /// <summary>For the tests: things you could use if they had a place.</summary>
        public static IEnumerable<string> Homeless() { if (map != null) foreach (var h in handlers.Values) if (!h.disabled && AnchorOf(h) == null) yield return h.id; }
        static readonly HashSet<string> pickups = new HashSet<string> { "dogfood", "bins", "carton", "ream" };
        /// <summary>What the thing in his arms is for: that is the only errand until he puts it down.</summary>
        static readonly Dictionary<string, string> errand = new Dictionary<string, string> { { "Dog food", "feed" }, { "Trash bin", "trash" }, { "Film carton", "restock" }, { "Paper ream", "paper" } };
        /// <summary>With something in both arms he can't pick up another thing or start raking. (Doing so used to lose the first one for good.)</summary>
        public static Vec PlaceOf(string id) { var h = handlers[id]; var a = h == null || h.disabled ? null : AnchorOf(h); return a == null ? null : new Vec(a.x, double.IsNaN(a.y) ? 1.1 : a.y, a.z); }
        static bool HandsFull(Handler h) => pickups.Contains(h.id) || h.scrub > 0 || h.o.tool != null;
        static Handler FindHot()
        {
            if (busy > 0 || lockMove && P.riding == null || camOverride != null || map == null) return null; Handler best = null; double bs = -1e9; var f = fwd();
            foreach (var h in handlers.Values)
            {
                if (h.disabled || P.riding != null && !h.o.riding || carrying != null && HandsFull(h)) continue; var a = AnchorOf(h); if (a == null) continue;
                double dx = a.x - P.pos.x, dz = a.z - P.pos.z, d = Math.hypot(dx, dz), r = h.o.r ?? (a.r > 0 ? a.r : 1.6); if (d > r) continue;
                double dot = d > .05 ? (dx * f.x + dz * f.z) / d : 1; if (!h.o.any && !(dot > .72 || d < .75 && dot > .1)) continue;
                double sc = (h.o.any ? 1 : dot) * 1.5 - d * .6 + h.pri; if (sc > bs) { bs = sc; best = h; }
            }
            return best;
        }
        static async void RunHandler(Handler h) { busy++; int g = generation; try { await h.fn(); } catch (Exception e) { Debug.LogException(e); } if (g == generation) busy--; }

        static void TickUse()
        {
            hot = FindHot(); bool was = scrubbing; scrubbing = false; strokeT = Math.max(0, strokeT - dt); toolWanted = null;
            if (hot == null) { Hud.Prompt(null, 0, false); return; }
            bool held = In.Use && !Menus.open; var h = hot;
            if (h.scrub > 0)
            {
                // a chore with something in your hands: hold E and it gets done. You stay put, the tool moves on its own
                toolWanted = h.o.tool ?? "sponge";
                if (held)
                {
                    scrubbing = true; int q = Math.floor(h.t * 4); h.t = Math.min(1, h.t + dt * .75 / h.scrub); strokeT = .18; strokePh += dt * 7; h.o.progress?.Invoke(h.t);
                    if (Math.floor(h.t * 4) > q && h.t < 1 && h.scrub < 50) A.uiProgress();
                    if ((holdSnd -= dt) <= 0) { holdSnd = h.o.sndEvery ?? .3; A.Named(h.o.sound ?? "rub"); if (h.o.tool == "rake") { var f = fwd(); Puffs.Leaves(P.pos.x + f.x * 1.3, .05, P.pos.z + f.z * 1.3, 4); } }
                    if (h.t >= 1) { scrubbing = false; strokeT = 0; h.scrub = 0; off(h.id); Hud.Prompt(null, 0, false); RunHandler(h); return; }
                }
                Hud.Prompt("Hold " + In.UseName + "  ·  " + h.label, h.t, true); return;
            }
            if (h.hold > 0)
            {
                if (held) { h.t = Math.min(1, h.t + dt / h.hold); h.o.progress?.Invoke(h.t); if ((holdSnd -= dt) <= 0) { holdSnd = h.o.sndEvery ?? .42; A.Named(h.o.sound ?? "rub"); } if (h.t >= 1) { h.hold = 0; off(h.id); Hud.Prompt(null, 0, false); RunHandler(h); return; } }
                Hud.Prompt("Hold " + In.UseName + "  ·  " + h.label, h.t, true); return;
            }
            Hud.Prompt(In.UseName + "  ·  " + h.label, 0, false);
        }
        /// <summary>The use button went down: next line, next choice, or whatever you're looking at.</summary>
        static void Act()
        {
            if (dlg.open) { dlg.advance?.Invoke(); return; } if (meter != null) return; if (picker != null) { picker.Choose(picker.sel); return; }
            if (hot != null && hot.hold <= 0 && hot.scrub <= 0) { var h = hot; hot = null; if (h.once) off(h.id); RunHandler(h); }
        }

        // ---------------- chores in steps: hold E and the bar fills; every step lands one beat of it (a bite, a box, a thud)
        public class Meter { public string label; public int n, hits; public double t, secs, snd; public Opt o; public bool dread, held; public double flash; public TaskCompletionSource<bool> done = new TaskCompletionSource<bool>(); }
        public static Meter meter { get; private set; }
        public static Task timing(Opt o)
        {
            busy++; int n = (int)(o.n ?? 4); meter = new Meter { label = o.label ?? "Keep going", n = n, secs = o.hold ?? Math.max(1.6, n * .7), o = o, dread = (o.drift ?? 0) > 0 }; return meter.done.Task;
        }
        static void TickMeter()
        {
            var m = meter; if (m == null) return; m.flash = Math.max(0, m.flash - dt * 4); m.held = In.Use && !Menus.open; if (!m.held) return;
            m.t = Math.min(1, m.t + dt / m.secs); if (m.o.sound != null && (m.snd -= dt) <= 0) { m.snd = m.o.sndEvery ?? .4; A.Named(m.o.sound); }
            while (m.hits < Math.min(m.n, Math.floor(m.t * m.n + 1e-6))) { m.hits++; m.flash = 1; if (!m.o.silent) A.uiHit(m.hits, m.n, m.dread); try { m.o.onHit?.Invoke(m.hits); } catch (Exception e) { Debug.LogException(e); } }
            if (m.t >= 1) { meter = null; Hud.MeterDone(); busy--; m.done.TrySetResult(true); }
        }

        // ---------------- picking things from a list, in order or the right one
        public class Picker
        {
            public string title, sub; public List<string> items; public int sel, step, wrong; public double shake; public Opt o; public string[] want; public TaskCompletionSource<bool> done = new TaskCompletionSource<bool>();
            public void Sub() => sub = o.subFn != null ? o.subFn(step, wrong) : "";
            public void Move(int d) { sel = (sel + d + items.Count) % items.Count; A.uiTick(); }
            public void Choose(int i)
            {
                if (i < 0 || i >= items.Count) return; var it = items[i]; bool right = want != null ? it == want[step] : o.target == null || it == o.target;
                if (!right) { wrong++; A.uiWrong(); shake = 1; o.onWrong?.Invoke(it, wrong); Sub(); return; }
                A.uiPick(step); step++; if (want != null) { items.RemoveAt(i); sel = 0; } if (want == null || items.Count == 0) { picker = null; busy--; done.TrySetResult(true); return; } Sub();
            }
        }
        public static Picker picker { get; private set; }
        public static Task pick(Opt o)
        {
            busy++; picker = new Picker { title = o.title ?? "", items = new List<string>(o.items), o = o }; if (o.order == "alpha") { picker.want = (string[])o.items.Clone(); Array.Sort(picker.want, StringComparer.Ordinal); } picker.Sub(); return picker.done.Task;
        }

        // ---------------- carrying
        public static string carrying { get; private set; } static double carryMul; static string carryProp;
        public static void carry(string name, string propName, Opt o = null) { drop(); carrying = name; carryProp = propName; carryMul = o?.slow ?? 1; speedMul = carryMul; give(name); }
        public static string drop() { if (carrying == null) return null; take(carrying); var was = carrying; carrying = carryProp = null; if (carryMul != 0) { speedMul = 1; carryMul = 0; } return was; }

        // ---------------- what you see in your hands
        static readonly Dictionary<string, Tool> tools = new Dictionary<string, Tool>(); static Transform hands;
        class Tool { public Transform t; public GameObject carried; public string carriedName; }
        static readonly Dictionary<string, string> ToolProp = new Dictionary<string, string> { { "rake", "vm_rake" }, { "mop", "vm_mop" }, { "sponge", "vm_sponge" }, { "brush", "vm_brush" }, { "fork", "vm_fork" }, { "twist", "vm_twist" }, { "camera", "vm_camera" }, { "reach", "vm_reach" }, { "carry", "vm_carry" }, { "phone", "vm_phone" }, { "paper", "vm_paper" }, { "plate", "vm_plate" } };
        static Tool GetTool(string n)
        {
            if (tools.TryGetValue(n, out var q) && q.t) return q; if (!ToolProp.TryGetValue(n, out var pn)) return null; var m = Library.I.Prop(pn); if (!m) return null;
            if (!hands) { hands = new GameObject("Hands").transform; UnityEngine.Object.DontDestroyOnLoad(hands.gameObject); }
            var o = UnityEngine.Object.Instantiate(m, hands, false); o.name = n; Held.Dress(o); return tools[n] = new Tool { t = o.transform };
        }
        static void TickHands()
        {
            string want = camOverride != null || P.riding != null && showTool == null ? null : showTool ?? (scrubbing || strokeT > 0 || hot != null && hot.scrub > 0 ? toolWanted ?? "sponge" : null) ?? (carrying != null ? "carry" : null);
            foreach (var kv in tools) if (kv.Value.t && kv.Key != want) kv.Value.t.gameObject.SetActive(false);
            Shader.SetGlobalVector("_WisHeldSky", Vector4.one * (map != null ? (float)map.SkyAt(EyePos) : 1)); Shader.SetGlobalVector("_WisHeldLight", new Vector4(.10f, .10f, .11f, 0)); if (want == null) return; var tl = GetTool(want); if (tl == null) return; var x = tl.t; if (!x.gameObject.activeSelf) { x.gameObject.SetActive(true); raise = 1; }
            raise = Math.max(0, raise - dt * 3.5); double e = raise * raise; float s = Mathf.Sin((float)strokePh), a = strokeT > 0 ? 1 : 0; double bob = Math.sin(P.moved * 5.2) * .006, bx = Math.sin(P.moved * 2.6) * .008;
            float idle = Mathf.Sin((float)t * 1.3f) * .003f; var p = new Vector3((float)bx, (float)(bob - e * .35) + idle, 0); var r = Quaternion.identity;
            switch (want)
            {
                case "rake": r = Quaternion.Euler(-s * 9 * a, s * 3 * a, 0); p += new Vector3(0, 0, -s * .10f * a); break;
                case "mop": r = Quaternion.Euler(0, s * 15 * a, 0); p += new Vector3(s * .09f * a, 0, 0); break;
                case "sponge": p += new Vector3(s * .09f * a, Mathf.Cos((float)strokePh * 2) * .015f * a, 0); break;
                case "brush": p += new Vector3(s * .035f * a, 0, 0); break;
                case "twist": r = Quaternion.Euler(0, 0, Mathf.Repeat((float)strokePh * 14, 40) * a); break;
                case "fork": { double k = forkLift; forkLift = Math.max(0, k - dt * 2.5); float j = Mathf.SmoothStep(0, 1, (float)k); p += new Vector3(-.12f * j, .16f * j, -.16f * j); r = Quaternion.Euler(-18 * j, 0, 0); break; }
            }
            // held things live in eye space: put them in front of the camera, whatever it does
            hands.SetPositionAndRotation(EyePos, EyeRot); x.localPosition = p; x.localRotation = r;
            if (want == "carry" && tl.carriedName != carryProp)
            {
                if (tl.carried) UnityEngine.Object.Destroy(tl.carried); tl.carriedName = carryProp; var cp = carryProp != null ? Library.I.Prop(carryProp) : null; if (cp) { tl.carried = UnityEngine.Object.Instantiate(cp, x, false); tl.carried.transform.localPosition = CarryAt(carryProp); tl.carried.transform.localRotation = Quaternion.Euler(0, 12, 0); Held.Dress(tl.carried); }
            }
        }
        static double raise;
        static Vector3 CarryAt(string p) => p == "trash_bin" ? new Vector3(0, -.86f, .74f) : p == "bundle" ? new Vector3(0, -.44f, .74f) : p == "dog_food" ? new Vector3(0, -.44f, .62f) : new Vector3(0, -.42f, .62f);
    }

    /// <summary>Makes a prop draw as something in your hands: its own lens, never cut off by a wall.</summary>
    public static class Held
    {
        static readonly Dictionary<Material, Material> cache = new Dictionary<Material, Material>();
        public static void Dress(GameObject o)
        {
            foreach (var r in o.GetComponentsInChildren<Renderer>(true))
            {
                var m = r.sharedMaterials; for (int i = 0; i < m.Length; i++) { if (!m[i]) continue; if (!cache.TryGetValue(m[i], out var h) || !h) { h = new Material(Library.I.held) { name = m[i].name, mainTexture = m[i].mainTexture }; h.SetColor("_Color", m[i].GetColor("_Color")); if (m[i].HasFloat("_Glow")) h.SetFloat("_Glow", m[i].GetFloat("_Glow")); cache[m[i]] = h; } m[i] = h; }
                r.sharedMaterials = m; r.localBounds = new Bounds(Vector3.zero, Vector3.one * 1000);
            }
        }
    }
}
