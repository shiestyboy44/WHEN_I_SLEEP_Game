using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WIS
{
    /// <summary>The loaded map: every named place, door, lamp and moving part, collected from the scene.</summary>
    public class GMap
    {
        public string name; public Opt opts; public Transform root; public Scene scene;
        public readonly Dict<Pt> anchors = new Dict<Pt>(); public readonly Dict<Zone> zones = new Dict<Zone>(); public readonly Dict<MapSpawn> spawns = new Dict<MapSpawn>();
        public readonly Dict<Vec> marks = new Dict<Vec>(); public readonly Dict<Transform> parts = new Dict<Transform>(); public readonly Dict<Door> doors = new Dict<Door>();
        public readonly Updates updates = new Updates(); public Zone bounds; public readonly Dict<House> houses = new Dict<House>(); public readonly List<MapPath> paths = new List<MapPath>();
        readonly Dictionary<string, List<PsxLight>> byKind = new Dictionary<string, List<PsxLight>>(), byName = new Dictionary<string, List<PsxLight>>();
        readonly List<Bounds> rooms = new List<Bounds>(); readonly List<(Tv tv, string id)> tvs = new List<(Tv, string)>(); readonly List<Door> doorList = new List<Door>();
        readonly Dictionary<string, Node> nodes = new Dictionary<string, Node>();

        // ---- what the story asks for by name
        public List<Lamp> houseLights = new List<Lamp>(); public Lamp garageLight, qwikLight, labLight, backLight, gasLight;
        public StoryDoor officeDoor, backDoor, backGate, stairDoor, hutDoor; public bool blinking, trafficOn; public double swingK;
        public Node machineLight, sillLeaf, bowlFood, keyring, dumpLid, book, cellDoor, rope; public List<Node> bins = new List<Node>(), cups = new List<Node>(), swings = new List<Node>(), blockLamps = new List<Node>();
        public Vehicle bus; public Clockface clock; public List<LeafZone> leafZones = new List<LeafZone>(); public Solid stairBlock = new Solid(), cellCol = new Solid();
        public List<Candle> candles = new List<Candle>(); public List<Lamp> redLights = new List<Lamp>(), blockLights = new List<Lamp>(); public double[][] jurySeats = new double[0][];
        public WindowTint copyWin, winMat; Material tally;
        public class WindowTint { public Paint color, emissive; }
        public class Clockface { readonly Action<string> f; public Clockface(Action<string> f) { this.f = f; } public void set(string s) => f(s); }

        static readonly string[] Indoors = { "house", "lab", "backroom", "office", "qwik", "gasStore", "shed", "abhouse", "tunnel", "hall", "owen", "room", "court", "cell", "corridor" };
        static readonly HashSet<string> Inside = new HashSet<string> { "d2", "office", "child", "papers", "court", "cellblock", "tina" }, Outside = new HashSet<string> { "grove", "roof" };
        public double pathX(double z) => Math.sin(z * .085) * 1.5 + Math.sin(z * .21 + 1) * .3;
        public bool Indoor(double x, double z)
        {
            if (Inside.Contains(name)) return true; if (Outside.Contains(name)) return false;
            foreach (var k in Indoors) { var q = zones[k]; if (q != null && q.Has(x, z)) return true; }
            return false;
        }
        /// <summary>How much daylight reaches somebody standing there.</summary>
        public double SkyAt(Vector3 p) => Indoor(p.x, -p.z) ? .06 : 1;

        public Node node(string n)
        {
            if (nodes.TryGetValue(n, out var q)) return q; var t = parts[n]; if (!t) { return null; }
            return nodes[n] = new Node(t);
        }
        List<PsxLight> Kind(string k) => byKind.TryGetValue(k, out var l) ? l : new List<PsxLight>();
        Lamp Named(params string[] n) => new Lamp(n.SelectMany(k => byName.TryGetValue(k, out var l) ? l : new List<PsxLight>()).ToArray());
        T[] Find<T>() where T : Component => scene.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<T>(true)).ToArray();

        public GMap(string name, Scene scene, Opt opts) { this.name = name; this.scene = scene; this.opts = opts; }

        /// <summary>Read the scene, then set it up for this day and hour.</summary>
        public void Gather()
        {
            var info = Find<MapInfo>().First(); root = info.transform; bounds = new Zone { x0 = info.boundsMin.x, x1 = info.boundsMax.x, z0 = -info.boundsMax.y, z1 = -info.boundsMin.y };
            foreach (var a in Find<MapAnchor>()) { var p = Space.M(a.transform.position); anchors[a.name] = new Pt { x = p.x, y = p.y, z = p.z, r = a.reach }; }
            foreach (var a in Find<MapZone>()) { var p = Space.M(a.transform.position); zones[a.name] = new Zone { x0 = p.x - a.size.x / 2, x1 = p.x + a.size.x / 2, z0 = p.z - a.size.y / 2, z1 = p.z + a.size.y / 2 }; }
            foreach (var a in Find<MapSpawn>()) spawns[a.name] = a;
            foreach (var a in Find<MapMark>()) marks[a.name] = Space.M(a.transform.position);
            paths.AddRange(Find<MapPath>());
            Solids.Clear();
            foreach (var b in Find<BoxCollider>()) { var s = Solids.Add(Solids.FromCollider(b), b.name == "stair_block" || b.name == "cell_col"); if (s.tag == "stair_block") stairBlock = s; if (s.tag == "cell_col") cellCol = s; b.enabled = false; }
            foreach (var l in Find<PsxLight>())
            {
                if (!byKind.TryGetValue(l.kind, out var k)) byKind[l.kind] = k = new List<PsxLight>(); k.Add(l);
                if (!byName.TryGetValue(l.name, out var n)) byName[l.name] = n = new List<PsxLight>(); n.Add(l);
                if (l.HasRoom) rooms.Add(l.room);
            }
            foreach (var p in Find<MapPart>())
            {
                parts[p.name] = p.transform; if (p.startHidden) p.gameObject.SetActive(false);
                if (p.kind == "housewin") { if (!houses.Has(p.house)) houses[p.house] = new House { name = p.house }; houses[p.house].windows.AddRange(p.GetComponentsInChildren<Renderer>(true)); }
                if (p.kind == "tv") { var tv = new Tv(p.transform); var id = p.name.Substring(3); G.tvs[id] = tv; tvs.Add((tv, id)); }
            }
            foreach (var d in Find<Door>()) { doors[d.name] = d; doorList.Add(d); d.solid = Solids.Add(DoorSolid(d), true); }
            if (houses.Has("muldoon")) { var h = houses["muldoon"]; h.ok = parts["muldoon_ok"]?.gameObject; h.ash = parts["muldoon_ash"]?.gameObject; }

            houseLights = new[] { "house_kitchen", "house_living", "house_owen", "house_lily", "house_hall", "house_parents", "house_table", "house_bath" }.Select(n => Named(n)).Where(l => l.all.Count > 0).ToList();
            garageLight = Named("garage"); qwikLight = Named("qwik1", "qwik2"); labLight = Named("lab1", "lab2"); backLight = Named("back"); gasLight = Named("gas_in", "gas_office");
            officeDoor = Story("door_office"); backDoor = Story("door_backdoor"); backGate = Story("back_gate"); stairDoor = Story("door_stair"); hutDoor = Story("door_hut");
            machineLight = node("machine_light"); if (machineLight) machineLight.visible = false; sillLeaf = node("sill_leaf"); if (sillLeaf) sillLeaf.visible = opts.leaves1;
            bowlFood = node("bowl_food"); keyring = node("keyring"); dumpLid = node("dump_lid"); if (dumpLid) dumpLid.visible = name != "labdream"; book = node("book"); cellDoor = node("cell_door");
            foreach (var n in new[] { "bin0", "bin1" }) if (parts.Has(n)) { var b = node(n); b.col = Solids.Add(new Solid { y1 = 1.1 }, true); var p = b.position; b.col.box(p.x - .28, p.z - .28, p.x + .28, p.z + .28); bins.Add(b); }
            foreach (var n in new[] { "cup0", "cup1", "cup2" }) if (parts.Has(n)) { cups.Add(node(n)); node(n).visible = name == "housedream" || opts.day == 5 || opts.day == 6; }
            foreach (var n in new[] { "swing0", "swing1" }) if (parts.Has(n)) swings.Add(node(n));
            Shader.SetGlobalVector("_WisTunnel", name == "town" ? new Vector4(54, 7, 122, 22) : Vector4.zero);
            var cf = parts["clock"]; if (cf) { clock = new Clockface(s => Face(cf, s)); clock.set(name == "d2" ? "3:12" : name == "tina" ? "6:46" : "6:47"); } else clock = new Clockface(s => { });
            if (name == "town") Town(); if (name == "redstreet") Redstreet(); if (name == "labdream") Labdream(); if (name == "grove") Grove(); if (name == "cellblock") Cellblock(); if (name == "housedream") Housedream(); if (name == "d2") D2();
            if (name == "court") jurySeats = marks.Keys.Where(k => k.StartsWith("jury")).OrderBy(k => k).Select(k => new[] { marks[k].x, marks[k].z }).ToArray();
            if (name == "roof") { hutDoor.visible = true; }
        }

        StoryDoor Story(string n) { var d = doors[n]; return d ? new StoryDoor { d = d, col = d.solid } : new StoryDoor(); }
        static Solid DoorSolid(Door d)
        {
            var m = d.Middle; var f = d.transform.right;
            return new Solid { cx = m.x, cz = -m.z, hx = d.width / 2, hz = d.slides ? .1 : .06, ca = f.x, sa = -f.z, tag = d.name };
        }
        /// <summary>Swing a door open and leave it open.</summary>
        public void openDoor(string n) { var d = doors[n]; if (!d) return; d.auto = false; d.open = true; d.solid.off = true; A.At("door_open", d.Middle, .7); }
        /// <summary>Shut an ordinary door for good.</summary>
        public void shutDoor(string n) { var d = doors[n]; if (!d) return; d.auto = false; d.open = false; d.solid.off = false; }

        public void setHouseLights(bool on, double k = 1) { foreach (var l in houseLights) { l.on = on; l.dim(k); } }
        public void setNight(bool on, Opt o = null)
        {
            Shader.SetGlobalFloat("_WisNight", on ? 1 : 0);
            foreach (var l in Kind("night")) l.lit = on;
            foreach (var k in new[] { "lab", "back", "office", "qwik", "sign" }) foreach (var l in Kind(k)) l.lit = true;
            foreach (var h in houses.Values) h.setLit(on ? "lit" : "dark");
        }

        void Town()
        {
            bus = Bus(); foreach (var t in new[] { "leaves1", "leaves2", "leaves3", "leaves4" }) { var z = new LeafZone(parts[t]); if (opts.raked) z.set(1); leafZones.Add(z); }
            if (opts.binsCurb) for (int i = 0; i < bins.Count; i++) { bins[i].position.set(22.6 + i * .7, 0, 19.9); bins[i].col.box(22.3 + i * .7, 19.6, 22.9 + i * .7, 20.2); }
            if (opts.abRakeOnGrass) { var r = G.prop("rake", -2.4, .05, 15.6, .6); r.rotation.set(-Math.PI / 2, .6, 0); }
            trafficOn = !opts.noTraffic; if (trafficOn) Traffic();
            updates.push((dt, t) => { for (int i = 0; i < swings.Count; i++) swings[i].rotation.z = Math.sin(t * 1.6 + i) * .35 * (i == 0 ? swingK : .06); });
            if (sillLeaf && !opts.leaves1) sillLeaf.visible = false;
            setNight(opts.time == "night" || opts.time == "evening" || opts.time == "deepnight");
        }
        Vehicle Bus()
        {
            var n = G.prop("bus", 51.7, 0, -100); n.visible = false; var v = new Vehicle { obj = n, col = Solids.Add(new Solid { off = true }, true), doorA = n.part("door_a"), doorB = n.part("door_b"), yields = true };
            G.vehicles.Add(v); return v;
        }
        void Traffic()
        {
            var cars = new List<(Vehicle v, bool nb)>(); int i = 0;
            foreach (var (c, nb) in new[] { ("#a83a34", false), ("#4a74a0", true), ("#d8d0b0", false) })
            {
                var n = G.prop("sedan", nb ? G.ROUTE.nb : G.ROUTE.sb, 0, nb ? 150 : -120 + i * 80, nb ? Math.PI : 0); n.tint(Space.Hex(c), "paint"); cars.Add((new Vehicle { obj = n, speed = 12, halfW = .92, halfL = 2.3, col = Solids.Add(new Solid { off = true, y1 = 1.4 }, true) }, nb)); i++;
            }
            updates.push(dt =>
            {
                foreach (var (v, nb) in cars)
                {
                    if (v.obj.visible != trafficOn) v.obj.visible = trafficOn; v.col.off = !trafficOn; if (!trafficOn) continue;
                    double dir = nb ? -1 : 1, z = v.obj.position.z, x = v.obj.position.x, ahead = (P.pos.z - z) * dir, ba = (bus.obj.position.z - z) * dir;
                    bool stop = P.riding == null && v.InWay() || bus.obj.visible && ba > 0 && ba < 16 && Math.abs(bus.obj.position.x - x) < 1;
                    v.speed += Math.clamp((stop ? 0 : 12) - v.speed, -14 * dt, 3 * dt); z += dir * v.speed * dt; if (z > 190) z = -140; if (z < -140) z = 190; v.obj.position.z = z; v.Block();
                }
            });
        }
        void Redstreet()
        {
            setHouseLights(false); var w = parts.Keys.Where(k => k.StartsWith("win_copy")).SelectMany(k => parts[k].GetComponentsInChildren<Renderer>(true)).ToList(); var m = new Material(Library.I.Mat("win_dark")); m.color = Space.Hex("#5a2020");
            foreach (var r in w) r.sharedMaterials = r.sharedMaterials.Select(x => x && x.name.StartsWith("win_") ? m : x).ToArray();
            copyWin = new WindowTint { color = new Paint(c => { m.mainTexture = Library.I.Tex("win_lit"); m.SetColor("_Color", c); }), emissive = new Paint(c => m.SetFloat("_Glow", 1)) };
            // the street has no end: walk far enough and you are back in front of the same house
            G.loopX = p => { if (p.z > 12.4) { if (p.x > 25) p.x -= 28; else if (p.x < -3) p.x += 28; } };
        }
        void Housedream() { setHouseLights(false); foreach (var i in new[] { 0, 6 }) if (houseLights.Count > i) { houseLights[i].on = true; houseLights[i].color.set(0xc8e8c0); } }
        void Labdream() { foreach (var l in new[] { qwikLight, labLight, backLight }) { l.color.set(0xff1a0a); l.dim(1.25); } officeDoor.visible = false; officeDoor.col.off = true; }
        void D2()
        {
            // the drawings along the hall change while you walk past them
            var rs = Find<Renderer>().Where(r => r.sharedMaterials.Any(m => m && m.name.StartsWith("drawing"))).ToArray(); int last = -1;
            updates.push(() =>
            {
                double k = (8 - P.pos.z) / 46; int st = k < .3 ? 0 : k < .55 ? 1 : k < .78 ? 2 : 3; if (st == last) return; last = st; var m = Library.I.Mat("drawing" + st);
                foreach (var r in rs) r.sharedMaterials = r.sharedMaterials.Select(x => x && x.name.StartsWith("drawing") ? m : x).ToArray();
            });
        }
        void Grove()
        {
            foreach (var k in marks.Keys.Where(k => k.StartsWith("candle")).OrderBy(k => k)) { var p = marks[k]; var g = G.prop("candle_flame", p.x, .30, p.z); candles.Add(new Candle { g = g, z = p.z, s = G.lightSrc(p.x, .95, p.z, 0xff8a4a, 2.1, 8.5) }); candles[candles.Count - 1].s.flicker = .2; }
            for (int i = 0; i < 6; i++) redLights.Add(G.lightSrc(Math.cos(i * Math.PI / 3 + .5) * 9, 3, -22 + Math.sin(i * Math.PI / 3 + .5) * 9, 0x9a2c2c, .9, 14));
            redLights.Add(G.lightSrc(1.4, .7, -19.6, 0xc03a30, 1.2, 8)); var q = marks["rope"]; rope = G.prop("rope", q.x, q.y, q.z);
            updates.push((dt, t) => { foreach (var c in candles) if (c.lit) { c.g.scale.set(1, .85 + .2 * Math.sin(t * 9 + c.z), 1); c.g.rotation.y = Math.floor(t * 8 + c.z) * 1.3; } });
        }
        void Cellblock()
        {
            foreach (var l in Kind("block")) blockLights.Add(new Lamp(l)); foreach (var l in Kind("red")) redLights.Add(new Lamp(l)); for (int i = 0; i < 5; i++) if (parts.Has("block_lamp" + i)) blockLamps.Add(node("block_lamp" + i));
            var w = parts["cell_window"]; Material m = null; if (w) foreach (var r in w.GetComponentsInChildren<Renderer>()) { m = m ? m : new Material(r.sharedMaterial); r.sharedMaterial = m; }
            winMat = new WindowTint { color = new Paint(c => { if (m) { m.SetColor("_Color", c); m.SetFloat("_Glow", .3f); } }) };
            if (opts.tally != null) setTally((int)opts.tally.Value); if (doors["door_stair"]) { doors["door_stair"].auto = false; } var cd = doors["cell_door"]; if (cd) { cd.auto = false; cd.solid.off = true; /* the bars block through cellCol, which the story switches off */ }
        }
        /// <summary>Scratch marks on the cell wall, one for every night. 10,950 of them cover everything.</summary>
        public void setTally(int n)
        {
            var t = parts["tally"]; if (!t) return; const int W = 256, H = 128; var tex = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point }; var px = new Color32[W * H]; var rng = new System.Random(5);
            int cols = 25, rows = 16, shown = n < 60 ? n : Math.min(cols * rows * 5, n);
            for (int i = 0; i < shown; i++)
            {
                int g = i / 5, k = i % 5, gx = 3 + g % cols * 10, gy = H - 8 - g / cols * 8; if (gy < 0) break; byte v = (byte)rng.Next(150, 225);
                for (int s = 0; s < 6; s++) { int x = k < 4 ? gx + k * 2 : gx - 1 + s * 9 / 6, y = k < 4 ? gy - s + rng.Next(2) : gy - 1 - s * 4 / 6; if (x >= 0 && x < W && y >= 0 && y < H) px[y * W + x] = new Color32(v, v, (byte)(v - 12), 255); }
            }
            tex.SetPixels32(px); tex.Apply(); foreach (var r in t.GetComponentsInChildren<Renderer>()) { if (!tally) tally = new Material(r.sharedMaterial); tally.mainTexture = tex; tally.SetFloat("_Cut", .5f); tally.SetFloat("_Off", -1); tally.renderQueue = 2450; r.sharedMaterial = tally; }
        }
        void Face(Transform t, string s) { foreach (var r in t.GetComponentsInChildren<Renderer>()) r.sharedMaterials = r.sharedMaterials.Select(m => m && m.name.StartsWith("clockface") ? new Material(m) { name = "clockface", mainTexture = PixelFont.Render(s, 32, 12, new Color(1, .23f, .16f), new Color(.04f, .02f, .02f)) } : m).ToArray(); }
        public void screenText(string s) { var t = parts["laptop"]; if (!t) return; foreach (var r in t.GetComponentsInChildren<Renderer>()) r.sharedMaterials = r.sharedMaterials.Select(m => m && (m.name.StartsWith("manuscript") || m.name.StartsWith("screen")) ? new Material(m) { mainTexture = PixelFont.Render(s, 64, 40, new Color(.1f, .1f, .12f), new Color(.91f, .91f, .93f)) } : m).ToArray(); }

        public Bounds? RoomAt(Vector3 p) { foreach (var b in rooms) if (b.Contains(p)) return b; return null; }
        public void Tick(double dt, double t) { foreach (var d in doorList) if (d.gameObject.activeInHierarchy) d.Tick((float)dt); foreach (var (tv, _) in tvs) tv.Tick(dt); updates.Tick(dt, t); }
        public static implicit operator bool(GMap m) => m != null;
    }
}
