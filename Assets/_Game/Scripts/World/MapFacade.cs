using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace WIS
{
    /// <summary>One or more lamps that belong together, as the story sees them.</summary>
    public class Lamp
    {
        public readonly List<PsxLight> all = new List<PsxLight>();
        double k = 1; readonly List<float> full = new List<float>();
        public readonly Paint color;
        public Lamp(params PsxLight[] l) { foreach (var x in l) if (x) { all.Add(x); full.Add(x.intensity); } color = new Paint(c => { foreach (var x in all) if (x) x.color = c; }); }
        public bool on { get => all.Count > 0 && all[0] && all[0].lit; set { foreach (var l in all) if (l) l.lit = value; } }
        /// <summary>Brightness of the first lamp; the others keep their share.</summary>
        public double intensity
        {
            get => full.Count > 0 ? full[0] * k : 0;
            set { k = full.Count > 0 && full[0] > 0 ? value / full[0] : 1; for (int i = 0; i < all.Count; i++) if (all[i]) all[i].intensity = full[i] * (float)k; }
        }
        /// <summary>Dim to a share of the full brightness.</summary>
        public void dim(double share) { k = share; for (int i = 0; i < all.Count; i++) if (all[i]) all[i].intensity = full[i] * (float)share; }
        public double flicker { set { foreach (var l in all) if (l) l.flicker = (float)value; } }
        public double x => all.Count > 0 && all[0] ? all[0].transform.position.x : 0;
        public double y => all.Count > 0 && all[0] ? all[0].transform.position.y : 0;
        public double z => all.Count > 0 && all[0] ? -all[0].transform.position.z : 0;
        public static implicit operator bool(Lamp l) => l != null;
    }
    public class Paint { readonly Action<Color> f; public Paint(Action<Color> f) { this.f = f; } public void set(int hex) => f(Space.Hex(hex)); public void set(string hex) => f(Space.Hex(hex)); }

    public class Zone
    {
        public double x0, z0, x1, z1;
        public bool Has(double x, double z) => x >= x0 && x <= x1 && z >= z0 && z <= z1;
        public static implicit operator bool(Zone z) => z != null;
    }
    /// <summary>A door the story opens itself. "Not visible" is the old way of saying "open".</summary>
    public class StoryDoor
    {
        public Door d; public Solid col = new Solid { off = true };
        public bool visible { get => !d || !d.open; set { if (d) { d.auto = false; d.open = !value; } } }
    }
    public class Candle { public Node g; public double z; public bool lit = true; public Lamp s; }

    /// <summary>Things that run every frame while a map is loaded.</summary>
    public class Updates
    {
        readonly List<Action<double, double>> l = new List<Action<double, double>>();
        public void push(Action f) => l.Add((dt, t) => f());
        public void push(Action<double> f) => l.Add((dt, t) => f(dt));
        public void push(Action<double, double> f) => l.Add(f);
        public void Clear() => l.Clear();
        public void Tick(double dt, double t) { for (int i = 0; i < l.Count; i++) try { l[i](dt, t); } catch (Exception e) { Debug.LogException(e); } }
    }

    /// <summary>A neighbour's house: curtains, light, or somebody standing at the window.</summary>
    public class House
    {
        public string name; public readonly List<Renderer> windows = new List<Renderer>(); public GameObject ok, ash; GameObject fire;
        public Func<Vector3> porch;
        public void setLit(string mode)
        {
            var m = Library.I.Mat(mode == "figure" ? "win_figure" : mode == "lit" ? "win_lit_curtain" : "win_dark");
            foreach (var r in windows) r.sharedMaterials = r.sharedMaterials.Select(x => x && x.name.StartsWith("win_") ? m : x).ToArray();
        }
        public void burn(string stage)
        {
            if (fire) UnityEngine.Object.Destroy(fire);
            if (ok) ok.SetActive(stage != "ash"); if (ash) ash.SetActive(stage == "ash");
            if (stage == "ash") foreach (var r in windows) r.gameObject.SetActive(false);
            if (stage != "fire") return;
            fire = new GameObject("Fire"); fire.transform.SetParent(G.map.root, false);
            fire.AddComponent<Fire>().Build(); setLit("lit");
        }
    }

    /// <summary>A television: one screen, a handful of programmes, and the light it throws in a dark room.</summary>
    public class Tv
    {
        readonly Renderer r; readonly Material m; readonly PsxLight glow; string kind = "off";
        static readonly Dictionary<string, Color> Tone = new Dictionary<string, Color> { { "news", new Color(.55f, .65f, .9f) }, { "game", new Color(.9f, .7f, .5f) }, { "sitcom", new Color(.9f, .8f, .55f) }, { "static", new Color(.7f, .75f, .8f) }, { "stare", new Color(.6f, .7f, .95f) }, { "text", new Color(.8f, .3f, .25f) } };
        Texture2D words;
        public Tv(Transform t)
        {
            r = t.GetComponentsInChildren<Renderer>().FirstOrDefault(x => x.sharedMaterials.Any(q => q && q.name.StartsWith("screen"))) ?? t.GetComponentInChildren<Renderer>();
            m = new Material(Library.I.Mat("screen_static")); var o = new GameObject("TV light"); o.transform.SetParent(t, false); o.transform.localPosition = new Vector3(0, .1f, -.55f);
            glow = o.AddComponent<PsxLight>(); glow.kind = "tv"; glow.range = 5.5f; glow.intensity = 0; set("off");
        }
        public void set(string kind, string text = null)
        {
            this.kind = kind; bool off = kind == "off";
            m.mainTexture = off ? Library.I.Tex("screen_off") : kind == "static" ? Library.I.Tex("screen_static") : kind == "text" ? words = PixelFont.Render(text ?? "", 64, 48, new Color(1, .25f, .2f), new Color(.04f, .02f, .02f)) : Library.I.Tex("tv_" + kind);
            m.SetFloat("_Glow", off ? 0 : 1); m.mainTextureOffset = Vector2.zero;
            if (r) r.sharedMaterials = r.sharedMaterials.Select(x => x && (x.name.StartsWith("screen") || x == m) ? m : x).ToArray();
            var c = off ? Color.black : Tone.TryGetValue(kind.Replace("Empty", ""), out var q) ? q : new Color(.6f, .65f, .8f); glow.color = c; glow.lit = !off;
        }
        double t;
        public void Tick(double dt)
        {
            if (kind == "off") return; t += dt; if (t < .066) return; t = 0;
            if (kind == "static") m.mainTextureOffset = new Vector2(UnityEngine.Random.value, UnityEngine.Random.value);
            glow.intensity = (kind == "static" ? .75f : .6f) * UnityEngine.Random.Range(.82f, 1.08f);
        }
    }

    /// <summary>A yard full of leaves that ends up as one pile, leaf by leaf, as fast as you rake.</summary>
    public class LeafZone
    {
        const int N = 130; readonly Mesh mesh; readonly Vector3[] from = new Vector3[N], to = new Vector3[N], v = new Vector3[N * 4]; readonly float[] late = new float[N], turn = new float[N]; readonly Transform pile;
        public double t { get; private set; }
        public LeafZone(Transform at)
        {
            var rng = new System.Random((int)(at.position.x * 100)); float R() => (float)rng.NextDouble();
            var o = new GameObject("Leaves", typeof(MeshFilter), typeof(MeshRenderer)); o.transform.SetParent(at, false); mesh = new Mesh { name = "Leaves" }; mesh.MarkDynamic();
            var uv = new Vector2[N * 4]; var col = new Color[N * 4]; var nrm = new Vector3[N * 4]; var tri = new int[N * 6];
            var tones = new[] { "#a8401c", "#c87a22", "#7a4a1c", "#b85a20", "#8a2a18", "#c89a3a" };
            for (int i = 0; i < N; i++)
            {
                float a = R() * 6.283f, d = Mathf.Sqrt(R()) * 1.75f; from[i] = new Vector3(Mathf.Cos(a) * d, .015f + R() * .02f, Mathf.Sin(a) * d);
                float b = R() * 6.283f, e = Mathf.Sqrt(R()) * .62f; to[i] = new Vector3(Mathf.Cos(b) * e, (.62f - e) * .78f + .04f, Mathf.Sin(b) * e);
                late[i] = R() * .4f; turn[i] = R() * 6.28f; var c = Space.Hex(tones[i % tones.Length]) * 1.35f; c.a = 1;
                for (int k = 0; k < 4; k++) { col[i * 4 + k] = c; nrm[i * 4 + k] = Vector3.up; uv[i * 4 + k] = new Vector2(k == 1 || k == 2 ? 1 : 0, k > 1 ? 1 : 0); }
                new[] { 0, 2, 1, 0, 3, 2 }.Select(x => x + i * 4).ToArray().CopyTo(tri, i * 6);
            }
            mesh.vertices = v; mesh.uv = uv; mesh.colors = col; mesh.normals = nrm; mesh.triangles = tri; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 5);
            o.GetComponent<MeshFilter>().sharedMesh = mesh; o.GetComponent<MeshRenderer>().sharedMaterial = Library.I.Mat("leaf");
            pile = UnityEngine.Object.Instantiate(Library.I.Prop("leaf_heap"), at, false).transform; set(0);
        }
        public void set(double k01)
        {
            t = k01;
            for (int i = 0; i < N; i++)
            {
                float e = Mathf.Clamp01((float)k01 * 1.4f - late[i]), k = e * e * (3 - 2 * e), a = turn[i] + k * 5, s = .085f; var c = Vector3.Lerp(from[i], to[i], k); c.y += Mathf.Sin(k * Mathf.PI) * .16f;
                var x = new Vector3(Mathf.Cos(a), .25f * k, Mathf.Sin(a)) * s; var z = new Vector3(-Mathf.Sin(a), .3f * k, Mathf.Cos(a)) * s;
                v[i * 4] = c - x - z; v[i * 4 + 1] = c + x - z; v[i * 4 + 2] = c + x + z; v[i * 4 + 3] = c - x + z;
            }
            mesh.vertices = v; float p = Mathf.Max(.001f, (float)k01); pile.localScale = new Vector3(.62f * p, .66f * p, .62f * p); pile.gameObject.SetActive(k01 > .02);
        }
    }

    /// <summary>A bus, a truck, a car: follows a line of points, brakes in time, can be ridden.</summary>
    public class Vehicle
    {
        public Node obj; public Solid col; public double speed, max = 10, accel = 2.6; public double halfW = 1.3, halfL = 5.5;
        /// <summary>Brakes for somebody standing in the road in front of it.</summary>
        public bool yields;
        public Action<double, Vehicle> onUpdate; public Node doorA, doorB; public readonly List<Node> wheels = new List<Node>();
        double[][] path; int seg; Action arrived; bool stopAtEnd; double doorK; bool doorOpen;
        public void openDoor(bool on) { doorOpen = on; if (obj.visible) A.At("bus_door", obj.t.TransformPoint(new Vector3(-1.2f, 1.4f, -3.7f)), .6); }
        public Pt doorPoint() { var w = obj.toWorld(-1.3, 0, 3.75); return new Pt { x = w.x, z = w.z, r = 3 }; }
        public System.Threading.Tasks.Task Drive(double[][] pts, double sp, bool stop, double acc)
        {
            var t = new System.Threading.Tasks.TaskCompletionSource<bool>(); path = pts; seg = 0; max = sp; stopAtEnd = stop; accel = acc; arrived = () => t.TrySetResult(true);
            obj.position.set(pts[0][0], 0, pts[0][1]); return t.Task;
        }
        void End(bool snap) { if (snap) { var e = path[path.Length - 1]; obj.position.set(e[0], 0, e[1]); } speed = 0; path = null; var a = arrived; arrived = null; a?.Invoke(); }
        public void Tick(double dt)
        {
            doorK += ((doorOpen ? 1 : 0) - doorK) * Math.min(1, dt * 5); doorA?.rotation.set(0, doorK * 1.45, 0); doorB?.rotation.set(0, -doorK * 1.45, 0);
            if (path != null)
            {
                var p = obj.position; var g = seg + 1 < path.Length ? path[seg + 1] : null;
                if (g == null) { End(false); goto done; }
                double rem = Math.hypot(g[0] - p.x, g[1] - p.z); for (int i = seg + 1; i < path.Length - 1; i++) rem += Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]);
                if (stopAtEnd && rem < .5 && speed < 1.2) { End(true); goto done; }
                double want = max; if (stopAtEnd) want = Math.min(want, Math.max(.8, Math.sqrt(2 * accel * Math.max(0, rem - .3))));
                bool block = yields && P.riding == null && InWay(); if (block) want = 0;
                speed += Math.clamp(want - speed, -(block ? 14 : accel * 1.6) * dt, accel * dt);
                double step = speed * dt, x = p.x, z = p.z;
                while (step > 0 && g != null)
                {
                    double dx = g[0] - x, dz = g[1] - z, d = Math.hypot(dx, dz);
                    if (d <= step) { x = g[0]; z = g[1]; step -= d; seg++; g = seg + 1 < path.Length ? path[seg + 1] : null; } else { x += dx / d * step; z += dz / d * step; step = 0; }
                }
                obj.position.set(x, 0, z);
                if (g != null) obj.rotation.y += Math.wrap(Math.atan2(g[0] - x, g[1] - z) - obj.rotation.y) * Math.min(1, dt * 2.5);
            }
            done:
            foreach (var w in wheels) w.rotation.x += speed * dt / .4;
            Block(); onUpdate?.Invoke(dt, this);
        }
        /// <summary>Is the player in the road just ahead?</summary>
        public bool InWay()
        {
            var p = obj.position; double fx = Math.sin(obj.rotation.y), fz = Math.cos(obj.rotation.y), dx = P.pos.x - p.x, dz = P.pos.z - p.z, ahead = dx * fx + dz * fz;
            return ahead > 0 && ahead < halfL + 6.5 && Math.abs(dx * fz - dz * fx) < halfW + .45;
        }
        /// <summary>Nobody walks through it: its box goes where it goes.</summary>
        public void Block()
        {
            if (col != null) { var p = obj.position; bool side = Math.abs(Math.sin(obj.rotation.y)) > .7; double hw = side ? halfL : halfW, hl = side ? halfW : halfL; col.box(p.x - hw, p.z - hl, p.x + hw, p.z + hl); }
        }
    }
}
