using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace WIS
{
    /// <summary>
    /// The stage: everything the story directs. Where people are, what the player may do, what's on the list, what the
    /// picture looks like. Split over several files by subject.
    /// </summary>
    public static partial class G
    {
        public class Val { public double value; }
        public class Tint { public double x = 1, y = 1, z = 1; public Tint value => this; public void set(double r, double g, double b) { x = r; y = g; z = b; } }
        public class Post { public readonly Tint uTint = new Tint(); public readonly Val uWobble = new Val(), uChroma = new Val(), uPulse = new Val(), uNoise = new Val(), uFade = new Val { value = 1 }; }
        public static readonly Post post = new Post(); public static readonly Val breath = new Val();
        public class Lights { public LightRig.Spot[] spots => LightRig.spots; } public static readonly Lights lights = new Lights();
        public static readonly (double sb, double nb) ROUTE = (51.7, 56.3);

        // ---- time and state
        public static double t, dt; public static bool started, replaying; static int _busy;
        /// <summary>How many things have the player's attention. Above zero they can look, not walk or use anything.</summary>
        public static int busy { get => _busy; set => _busy = value < 0 ? 0 : value; }
        public static bool lockMove, lockLook, hidden, caughtLock, forkEmpty; public static double eye = 1.62, speedMul = 1, roll, shake, fov = 70, detect, cineHold, forkLift;
        public static string showTool, showModel, talker; public static Func<Task> onCaught; public static Action<Vec> loopX;
        public static GMap map; public static readonly Dict<Npc> npcs = new Dict<Npc>(); public static readonly Dict<Tv> tvs = new Dict<Tv>(); public static readonly List<Vehicle> vehicles = new List<Vehicle>();

        /// <summary>A camera the story places itself.</summary>
        public class Cam
        {
            public readonly Vec position = new Vec(); public double fov = 60, roll; public Quaternion rot = Quaternion.identity;
            public void lookAt(double x, double y, double z) { var d = Space.U(x, y, z) - Space.U(position); if (d.sqrMagnitude < 1e-8) return; rot = Quaternion.LookRotation(d, Mathf.Abs(d.normalized.y) > .999f ? Vector3.forward : Vector3.up); }
        }
        public static Action<Cam> camOverride; public static readonly Cam cam = new Cam();
        /// <summary>Where the picture is taken from this frame.</summary>
        public static Vector3 EyePos; public static Quaternion EyeRot; public static float EyeFov;
        /// <summary>Where the player stands, in Unity's space.</summary>
        public static Vector3 P3 => Space.U(P.pos.x, 0, P.pos.z);

        // ---- people
        public static Npc spawn(string id, string cast, double x, double z, double rot = 0, string pose = "stand")
        {
            if (npcs.Has(id)) despawn(id);
            var o = new GameObject(id); o.transform.SetParent(map.root, false); var n = new Npc { id = id, cast = cast, pose = pose };
            if (cast == C.rusty) { var d = o.AddComponent<Dog>(); d.Build(); n.body = d; n.r = .25; n.speed = 1.6; } else { var f = o.AddComponent<Figure>(); f.Build(cast); n.body = f; if (cast == "child" || cast == "sarah" || cast == "kid" || cast == "ray_kid") n.r = .22; }
            n.body.g = n.p.g = new Node(o.transform, true); n.p.g.position.set(x, 0, z); n.p.g.rotation.set(0, rot, 0);
            npcs[id] = n; n.Tick(0); return n;
        }
        public static void despawn(string id) { var n = npcs[id]; if (n == null) return; npcs.Remove(id); n.Remove(); }
        public static Vec npcPos(string id) { var n = npcs[id]; return n == null ? null : n.attached ? n.p.g.world : n.p.g.position; }
        public static Task walkTo(string id, double x, double z, double speed = 0) { var n = npcs[id]; if (n == null) return Task.CompletedTask; if (speed > 0) n.speed = speed; return n.GoTo(x, z); }
        public static async Task walkPath(string id, double[][] pts, double speed = 0) { foreach (var p in pts) { if (!npcs.Has(id)) return; await walkTo(id, p[0], p[1], speed); } }
        public static void loopPath(string id, double[][] pts, double speed = 0) => npcs[id]?.Loop(pts, speed);
        public static void faceTo(string id, double x, double z) => npcs[id]?.FaceTo(x, z);
        public static void faceNow(string id, double x, double z) => npcs[id]?.FaceNow(x, z);
        /// <summary>Turn somebody to the player.</summary>
        public static void faceOwen(string id) => faceTo(id, P.pos.x, P.pos.z);

        // ---- things
        /// <summary>A printed page lying flat.</summary>
        public static Node paper(double x, double y, double z, double ry, string mat, double w = .42, double h = .54) { var o = new GameObject(mat, typeof(MeshFilter), typeof(MeshRenderer)); o.GetComponent<MeshFilter>().sharedMesh = Library.I.FlatQuad; o.GetComponent<MeshRenderer>().sharedMaterial = Library.I.Mat(mat); o.transform.SetParent(map.root, false); o.transform.localScale = new Vector3((float)w, 1, (float)h); var n = new Node(o.transform); n.position.set(x, y, z); n.rotation.y = ry; return n; }
        public static Node prop(string name, double x, double y, double z, double ry = 0, double scale = 1)
        {
            var m = Library.I.Prop(name); var o = m ? UnityEngine.Object.Instantiate(m) : new GameObject(name); o.name = name; o.transform.SetParent(map.root, false);
            var n = new Node(o.transform); n.position.set(x, y, z); n.rotation.set(0, ry, 0); if (scale != 1) n.setScale(scale); return n;
        }
        /// <summary>His bear. Mr. Patches, before and after.</summary>
        public static Node bear(double x, double y, double z, double rot = 0, bool torn = false) => prop(torn ? "bear_torn" : "bear", x, y, z, rot);
        public static Node parkedCar(double x, double z, double rot, string color) { var n = prop("sedan", x, 0, z, rot); n.tint(Space.Hex(color), "paint"); bool s = Math.abs(Math.sin(rot)) > .7; solid(x - (s ? 2.2 : .95), z - (s ? .95 : 2.2), x + (s ? 2.2 : .95), z + (s ? .95 : 2.2)); return n; }
        public static Solid solid(double x0, double z0, double x1, double z1) { var s = new Solid(); s.box(x0, z0, x1, z1); return Solids.Add(s, true); }
        public static Lamp lightSrc(double x, double y, double z, int color = 0xffd9a0, double intensity = 1, double dist = 9)
        {
            var o = new GameObject("Light"); o.transform.SetParent(map.root, false); o.transform.position = Space.U(x, y, z); var l = o.AddComponent<PsxLight>(); l.color = Space.Hex(color); l.intensity = (float)intensity; l.range = (float)dist;
            var room = map.RoomAt(o.transform.position); if (room != null) l.room = room.Value; return new Lamp(l);
        }

        // ---- where the player is
        public static bool inZone(string name) { var z = map?.zones[name]; return z != null && z.Has(P.pos.x, P.pos.z); }
        public static bool near(double x, double z, double r) => Math.hypot(P.pos.x - x, P.pos.z - z) < r;
        public static Pt fwd() => new Pt { x = -Math.sin(P.yaw), z = -Math.cos(P.yaw) };
        public static void faceDir(double x, double z) { ease = null; P.yaw = Math.atan2(-(x - P.pos.x), -(z - P.pos.z)); }

        // ---- riding
        public static void board(Vehicle v, Vec seat, double eye = 1.2) { P.riding = v; P.seat = seat; P.seatEye = eye; P.relYaw = 0; P.pitch = 0; }
        public static void alight(double x, double z, double yaw = double.NaN) { P.riding = null; P.pos.set(x, 0, z); if (!double.IsNaN(yaw)) P.yaw = yaw; }
        public static Task drive(Vehicle v, double[][] pts, Opt o = null) { o = o ?? new Opt(); return v.Drive(pts, o.speed ?? 10, o.stop, o.accel ?? 2.6); }
        /// <summary>One of the army trucks of the last night.</summary>
        public static Vehicle addTruck()
        {
            var n = prop("army_truck", 56.3, 0, 140); var v = new Vehicle { obj = n, halfW = 1.3, halfL = 3.6, yields = true, col = Solids.Add(new Solid(), true) }; foreach (var w in new[] { "wheel_f", "wheel_b", "wheel_m" }) { var q = n.part(w); if (q) v.wheels.Add(q); }
            vehicles.Add(v); return v;
        }

        // ---- the searchers of the last nights
        public static bool searching => guards.Count > 0;
        class Guard { public Npc n; public LightRig.Spot spot; public double sweep, range; public Transform cone; }
        static readonly List<Guard> guards = new List<Guard>();
        public static void addGuard(string id, string cast, double[][] pts, Opt o = null)
        {
            var n = spawn(id, cast, pts[0][0], pts[0][1]); n.speed = o?.speed ?? 1.2; n.Loop(pts, n.speed); var s = LightRig.spots[guards.Count % 3]; s.intensity = 2.2; s.tint = new Color(1, .95f, .75f);
            var c = Library.I.HasProp("light_cone") ? prop("light_cone", 0, 0, 0) : null; guards.Add(new Guard { n = n, spot = s, sweep = Math.random() * 6, range = o?.range ?? 15, cone = c?.t });
        }
        public static void clearGuards() { foreach (var g in guards) { despawn(g.n.id); g.spot.intensity = 0; if (g.cone) UnityEngine.Object.Destroy(g.cone.gameObject); } guards.Clear(); detect = 0; }
        static void TickGuards()
        {
            if (guards.Count == 0) return; bool seen = false;
            foreach (var g in guards)
            {
                var p = g.n.p.g.position; g.sweep += dt; double ang = g.n.p.g.rotation.y + Math.sin(g.sweep * .9) * .45, fx = Math.sin(ang), fz = Math.cos(ang);
                g.spot.position.set(p.x + fx * .3, 1.45, p.z + fz * .3); g.spot.target.position.set(p.x + fx * 8, 0, p.z + fz * 8);
                if (g.cone) { g.cone.position = Space.U(g.spot.position); g.cone.rotation = Quaternion.LookRotation(Space.U(g.spot.target.position) - g.cone.position, EyePos - g.cone.position); }
                if (hidden || P.riding != null) continue;
                double dx = P.pos.x - p.x, dz = P.pos.z - p.z, d = Math.hypot(dx, dz), cos = d > .01 ? (dx * fx + dz * fz) / d : 1, range = g.range * (P.crouch ? .6 : 1);
                if ((d < range && cos > .9 || d < 2.2 || P.running && d < 8) && Solids.Clear(p.x, p.z, P.pos.x, P.pos.z)) { seen = true; detect += dt * (d < 4 ? 2.6 : 1.1) * (P.crouch ? .6 : 1); }
            }
            if (!seen) detect = Math.max(0, detect - dt * .35); else detect = Math.min(1.2, detect);
            if (detect >= 1 && onCaught != null && !caughtLock) { caughtLock = true; JS.Run(onCaught); }
        }
    }
}
