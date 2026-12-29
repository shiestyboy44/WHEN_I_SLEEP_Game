using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace WIS
{
    /// <summary>Somebody in the scene: where they stand, where they are walking, what they are doing.</summary>
    public class Npc
    {
        public class BodyRef { public Node g; }
        public string id, cast, pose = "stand", anim;
        public readonly BodyRef p = new BodyRef();
        public Body body;
        public bool headTrack, solid = true, unblinking, attached;
        public double speed = 1.3, r = .3;
        public bool walking { get; private set; }
        public string toolNow { get; private set; }

        double tx, tz; bool hasTarget; Action arrived;
        double[][] loop; int loopI;
        double? face;

        // how this one stands and walks when the story doesn't say
        static readonly Dictionary<string, string> Idle = new Dictionary<string, string> {
            { "ray", "idle_tired" }, { "ray_work", "idle_tired" }, { "ray_pajama", "idle_tired" }, { "ray_old", "idle_tired" }, { "dad", "idle_tired" }, { "sarah", "idle_kid" }, { "kid", "idle_kid" }, { "ray_kid", "idle_kid" },
            { "man", "stare" }, { "woman", "stare" }, { "child", "stare" }, { "ruiz", "arms_folded" }, { "guard", "arms_folded" }, { "bailiff", "arms_folded" }, { "muldoon_blanket", "hold_hands" } };
        static readonly Dictionary<string, string> Walk = new Dictionary<string, string> {
            { "sarah", "walk_kid" }, { "kid", "walk_kid" }, { "ray_kid", "walk_kid" }, { "child", "walk_kid" }, { "dad", "walk_tired" }, { "abernathy", "walk_tired" }, { "muldoon", "walk_tired" }, { "rider_old", "walk_tired" }, { "ray", "walk_tired" }, { "ray_old", "walk_tired" }, { "man", "walk_creep" }, { "woman", "walk_creep" }, { "muldoon_blanket", "walk_blanket" }, { "officer", "search" } };
        static readonly HashSet<string> Stern = new HashSet<string> { "kessler", "ruiz", "officer", "dad", "judge", "prosecutor", "bailiff", "guard" };

        /// <summary>Which clip suits what they're doing right now.</summary>
        public string ClipNow(bool talking, out float rate)
        {
            rate = 1; toolNow = null;
            if (walking)
            {
                if (speed > 2.05) { rate = (float)(speed / 2.9); return "run"; }
                var w = Walk.TryGetValue(cast, out var x) ? x : "walk";
                rate = (float)Math.clamp(speed / (w == "walk" ? 1.35 : w == "walk_kid" ? 1.2 : w == "search" ? .95 : 1.0), .55, 1.6); return w;
            }
            switch (pose)
            {
                case "sit":
                    if (anim != null && anim != "still" && Library.I.Clip(anim)) return anim;
                    if (anim == "still") return "sit_still";
                    if (cast == "jenkins") return "drive";
                    if (talking) return "sit_talk";
                    return id == "ray" || id == "lily" || id == "carol" ? "sit_eat" : cast == "rider_old" ? "sit_slump" : "sit";
                case "floor": return anim == "hug" ? "floor_hug" : "floor_play";
                case "lie": return anim == "still" ? "lie_dead" : anim ?? "lie_side";
                case "kneel": return "kneel";
            }
            switch (anim)
            {
                case "still": return cast == "mannequin" || cast == "mannequin_broken" ? "still" : "still";
                case "rake": toolNow = "hand_rake"; return "rake";
                case "stir": toolNow = "spoon"; return "stir";
                case "smoke": toolNow = "cigarette"; return "smoke";
                case "mop": toolNow = "hand_mop"; return "mop";
                case "search": toolNow = "flashlight"; return "search";
                case null: break;
                default: return anim;
            }
            if (talking) return Stern.Contains(cast) ? "talk_stern" : "talk";
            return Idle.TryGetValue(cast, out var i) ? i : "idle";
        }

        public Task GoTo(double x, double z)
        {
            if (pose != "stand") pose = "stand";
            face = null; tx = x; tz = z; hasTarget = true;
            var old = arrived; var t = new TaskCompletionSource<bool>(); arrived = () => t.TrySetResult(true); old?.Invoke();
            return t.Task;
        }
        public void Loop(double[][] pts, double sp) { loop = pts; loopI = 0; if (sp > 0) speed = sp; }
        public void FaceTo(double x, double z) { var q = p.g.position; face = Math.atan2(x - q.x, z - q.z); }
        public void FaceNow(double x, double z) { var q = p.g.position; face = null; p.g.rotation.y = Math.atan2(x - q.x, z - q.z); }

        /// <summary>Sit them on something that moves (the bus, a swing).</summary>
        public Npc attach(Node to, double x, double y, double z, double ry)
        {
            attached = true; solid = false; body.transform.SetParent(to.t, false); p.g.position.set(x, y, z); p.g.rotation.set(0, ry, 0); return this;
        }
        public void struggle(double ph) { if (body is Figure f) f.struggle(ph); }

        public void Tick(double dt)
        {
            var pos = p.g.position; walking = false;
            if (!hasTarget && loop != null) { var q = loop[loopI]; loopI = (loopI + 1) % loop.Length; tx = q[0]; tz = q[1]; hasTarget = true; arrived = null; }
            if (hasTarget)
            {
                double dx = tx - pos.x, dz = tz - pos.z, d = Math.hypot(dx, dz);
                if (d < .06) { hasTarget = false; var r_ = arrived; arrived = null; r_?.Invoke(); }
                else
                {
                    // people on a loop wait for you to get out of the way instead of walking through you
                    bool wait = loop != null && solid && Math.hypot(pos.x + dx / d * .5 - P.pos.x, pos.z + dz / d * .5 - P.pos.z) < .62;
                    if (!wait) { double st = Math.min(d, speed * dt); pos.set(pos.x + dx / d * st, pos.y, pos.z + dz / d * st); walking = true; }
                    p.g.rotation.y += Math.wrap(Math.atan2(dx, dz) - p.g.rotation.y) * Math.min(1, dt * 9);
                }
            }
            if (!walking && face != null)
            {
                double dr = Math.wrap(face.Value - p.g.rotation.y);
                if (Math.abs(dr) < .01) { p.g.rotation.y = face.Value; face = null; } else p.g.rotation.y += dr * Math.min(1, dt * 5.5);
            }
            if (body && body.gameObject.activeInHierarchy) body.Tick(this, (float)dt);
        }
        public void Remove() { var a = arrived; arrived = null; hasTarget = false; if (body) UnityEngine.Object.Destroy(body.gameObject); a?.Invoke(); }
        public static implicit operator bool(Npc n) => n != null;
    }

    /// <summary>The cast, by the names the story calls them.</summary>
    public static class C
    {
        public const string owen = "ray", ray = "dad", carol = "mom", lily = "sarah", kessler = "kessler", tina = "tina", muldoon = "muldoon", driver = "jenkins",
            benny = "benny", abernathy = "abernathy", abernathyDoor = "abernathy", customer = "abbott", ferris = "ferris", dorsey = "dorsey", halloran = "halloran", pastor = "pastor",
            rider1 = "rider_old", rider2 = "rider_man", walker = "walker", jogger = "jogger", kidpark = "kid", ruiz = "ruiz", officer = "officer", man = "man", woman = "woman", child = "child",
            mannequin = "mannequin", mannequinBroken = "mannequin_broken", rusty = "dog", muldoonBlanket = "muldoon_blanket",
            owenKid = "ray_kid", owenWork = "ray_work", owenOld = "ray_old", owenPj = "ray_pajama", owenBlank = "ray_blank", owenSmear = "ray_smear", owenStare = "ray_stare", owenJail = "ray_jail", owenSuit = "ray_suit",
            carolBlank = "mom_blank", rayBlank = "dad_blank", lilyBlank = "sarah_blank", judge = "judge", prosecutor = "prosecutor", lawyer = "lawyer", bailiff = "bailiff", guard = "guard", tinaOld = "tina_old", rayGrown = "ray_grown";
        public static string of(string id) => id == "man" ? man : id == "woman" ? woman : id == "child" ? child : id;
    }
}
