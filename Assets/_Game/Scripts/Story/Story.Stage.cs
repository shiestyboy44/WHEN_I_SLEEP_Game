using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using UnityEngine;
using static WIS.JS;

namespace WIS
{
    /// <summary>
    /// The story of When I Sleep, Monday to the last night and the three endings. This file holds what all the days
    /// share: where the pull leads for every task, the chapters, the endings and the title. The days themselves are in
    /// the other Story files, one per day.
    /// </summary>
    public partial class Story
    {
        public static Story I { get; private set; }
        public static void Make() { I = new Story(); G.taskTo = id => I.TO.TryGetValue(id, out var f) ? f() ?? Opt.Nowhere : null; }

        // ---------------- short ways to say things
        static Task say(string who, string text, Opt o = null) => G.say(who, text, o);
        static Task note(string text, Opt o = null) => G.note(text, o);
        static Task<int> choose(string[] opts, Opt o = null) => G.choose(opts, o);
        static Node prop(string name, double x, double y, double z, double ry = 0, double scale = 1) => G.prop(name, x, y, z, ry, scale);
        /// <summary>Something to look at.</summary>
        static void ex(string id, string label, string text, Opt o = null) => G.on(id, label, () => note(text), o);
        static void ex(string id, string label, Func<string> text, Opt o = null) => G.on(id, label, () => note(text()), o);
        /// <summary>Something that happens one time.</summary>
        static void once(string id, string label, Func<Task> fn, Opt o = null) => G.on(id, label, fn, Opt.merge(new Opt { once = true, pri = .8 }, o));
        static void once(string id, string label, Action fn, Opt o = null) => G.on(id, label, fn, Opt.merge(new Opt { once = true, pri = .8 }, o));
        /// <summary>Your eyes go to whoever's talking: a short turn, not a cut.</summary>
        static void lookAt(string id, double pitch = -.04) { var q = G.npcPos(id); if (q != null && P.riding == null) G.lookEase(q.x, q.z, pitch, 700); }
        static void face(string id) { G.faceOwen(id); lookAt(id); }
        /// <summary>Where the strip (photo lab, Qwik Stop) starts on Route 9.</summary>
        const double SX = 72, SZ = 88;
        static Npc spawnS(string id, string cast, double x, double z, double rot = 0, string pose = "stand") => G.spawn(id, cast, SX + x, SZ + z, rot, pose);
        static Task walkS(string id, double[][] pts, double sp = 0) => G.walkPath(id, pts.Select(p => new[] { SX + p[0], SZ + p[1] }).ToArray(), sp);
        static void faceS(string id, double x, double z) => G.faceTo(id, SX + x, SZ + z);
        static void saveCh(string k) { if (G.replaying) return; var s = Save.I; s.chapter = k; s.flags = F.Raised(); if (!s.reached.Contains(k)) s.reached.Add(k); s.Write(); }

        // ---------------- where the pull takes Ray for each task: the first of a list that is there right now. Nothing at all: nothing pulls
        static object homeRoute()
        {
            // from the strip or the far end of the street, follow Maple Court home instead of cutting through the neighbours' houses
            if (G.map.name != "town") return null; var p = P.pos; if (p.x > 24 || p.z > 19.6) return p.x > 16 || p.z > 22.5 ? new Pt { x = 14, z = 21.4 } : new Pt { x = 9, z = 14.2 }; return "zone:house";
        }
        /// <summary>Out through the kitchen's back door, then across the yard to the three of them.</summary>
        static readonly Func<object> toTheFence = () => G.inZone("kitchen") ? new Pt { x = 13, z = -1.2 } : G.inZone("house") ? "zone:kitchen" : (object)new Pt { x = 2.1, z = -9.3 };
        static object[] L(params object[] l) => l;
        static Func<object> S(object o) => () => o;
        readonly Dictionary<string, Func<object>> TO = new Dictionary<string, Func<object>> {
            { "getup", S(null) }, { "buswait", S("busdoor") }, { "wait", S("ab_rest") }, { "kitchen", S("zone:kitchen") }, { "fridge", S("fridge") }, { "breakfast", S(new Regex("^Eat")) }, { "dinner", S("table") }, { "machine", S("phone") }, { "call", S("phone") },
            { "rake", S("leaves*") }, { "dishes", S("sink") }, { "mail", S("mailbox") }, { "umbrella", S("umbrella") }, { "rusty", S("rusty") }, { "lily", S("lily") }, { "mom", S("carol") },
            { "trash", () => G.carrying == "Trash bin" ? "curb" : "bins" }, { "feed", () => G.carrying == "Dog food" ? "bowl" : (object)L("dogfood", "bowl", "rusty") }, { "bulb", () => G.handlers["bulbdrawer"] ? "bulbdrawer" : "garage_light" }, { "bed", S(L("owen_bed", "zone:owen")) }, { "fire1", () => G.handlers["leafporch"] || !G.npcs["man"] ? null : new Pt { x = 30.5, z = 23 } }, { "rest", S("owen_bed") },
            { "bus", S("stop_*") }, { "work", S("zone:lab") }, { "gohome", homeRoute }, { "store", S(new Pt { x = SX - 3, z = SZ + 3.5 }) }, { "restock", () => G.carrying == "Film carton" ? "film_shelf" : (object)L("carton", "film_shelf") }, { "paper", () => G.carrying == "Paper ream" ? "paper" : (object)L("ream", "paper") },
            { "sort", S("drawer") }, { "register", S("register") }, { "close", S("register") }, { "customer", S(new Regex("^Help the customer")) }, { "milk", () => G.handlers["milk"] ? "milk" : "benny" }, { "mop", S("mud*") }, { "office", S("officedoor") }, { "look", S("clipboard") }, { "leave", () => G.handlers["backdoor"] ? "backdoor" : (object)new Pt { x = SX + 11.8, z = SZ + 11 } },
            { "flee", () => G.inZone("house") ? new Pt { x = 13.2, z = -.4 } : new Pt { x = 10.6, z = -10.8 } }, { "shed", S("zone:shed") }, { "hide", S("shed_hide") }, { "tunnel", S("zone:tunnel") }, { "sleep", S("tunnel_sleep") }, { "food", S(L("pantry", "zone:abhouse")) }, { "hide2", S("ab_closet") }, { "gas", S("zone:gasStore") }, { "tv", S("gas_tv") }, { "hide3", S("gas_closet") }, { "cot", S("gas_cot") },
            { "shots", S("f_*") }, { "radio", S("carradio") }, { "pics", S("polaroids") },
            { "walk", () => { if (G.map.name != "grove") return null; double z = Math.max(-12, P.pos.z - 7); return new Pt { x = G.map.pathX(z), y = .9, z = z }; } },
            // out of the house means the front door first, not the nearest wall
            { "him", S("center") }, { "out", () => G.handlers["stairdoor"] ? "stairdoor" : G.map.name == "town" && G.inZone("house") ? new Pt { x = 9, z = 12.7 } : (object)"zone:frontyard" }, { "edge", S("anchor:edge") } };

        // ---------------- the three endings
        public class EndInfo { public string k, n, t, d, hint; }
        public static readonly EndInfo[] ENDS = {
            new EndInfo { k = "good", n = "ENDING 1 OF 3", t = "Wake Up", d = "You never did what they said, not once. It's Monday again, and everybody on Maple Court is still here.", hint = "Refuse them. Every time." },
            new EndInfo { k = "bad", n = "ENDING 2 OF 3", t = "When I Sleep", d = "You did everything they asked. Twenty years later, Tina is still writing it down.", hint = "Do everything they ask." },
            new EndInfo { k = "weird", n = "ENDING 3 OF 3", t = "Half Measures", d = "Some of what they asked, not all of it. The one you spared was the one who stopped you.", hint = "Do some of what they ask. Not all of it." } };
        static readonly string[] CHOICES = { "OBEYED_WOMAN_D3", "OBEYED_MAN_D3", "OBEYED_FIRE_D3", "OBEYED_OFFICE_D4", "OBEYED_LISTEN_D4" }, REFUSALS = { "DEFIED_WOMAN_D3", "DEFIED_MAN_D3", "DEFIED_FIRE_D3", "DEFIED_OFFICE_D4", "DEFIED_LISTEN_D4" };
        static readonly Dictionary<string, string> SPARE_FLAGS = new Dictionary<string, string> { { "kessler", "OBEYED_OFFICE_D4" }, { "muldoon", "OBEYED_FIRE_D3" }, { "dad", "OBEYED_LISTEN_D4" } };
        /// <summary>How much of what they asked he did.</summary>
        static int T() => CHOICES.Count(F.Get);
        // refuse them every time (it was all a dream), do all of it (the grove, the papers, then Tina), or something in between (somebody you spared stops you, and there's a trial)
        static bool weirdRoute() => T() > 0 && T() < 5;
        /// <summary>On the weird route, the one you didn't do it to is still around to stop you.</summary>
        static string spared() => !F.OBEYED_OFFICE_D4 || !F.OBEYED_MAN_D3 ? "kessler" : !F.OBEYED_FIRE_D3 ? "muldoon" : "dad";
        static bool alive(string who) => weirdRoute() && spared() == who;
        public static readonly Dictionary<string, string[]> SPARED = new Dictionary<string, string[]> { { "kessler", new[] { "MR. KESSLER", "Mr. Kessler" } }, { "muldoon", new[] { "MR. MULDOON", "Mr. Muldoon" } }, { "dad", new[] { "DAD", "Dad" } } };
        static string sparedDef() => spared() == "kessler" ? C.kessler : spared() == "muldoon" ? C.muldoon : C.ray;
        static readonly string[] FOLK = { C.rider2, C.customer, C.walker, C.jogger, C.rider1, C.halloran, C.ferris, C.dorsey };
        static class PEOPLE { public const string judge = C.judge, prosecutor = C.prosecutor, lawyer = C.lawyer, bailiff = C.bailiff, guard = C.guard, tinaOld = C.tinaOld; }

        static void recordEnd(string kind) { if (G.replaying) return; var s = Save.I; var e = s.Of(kind); if (e == null) s.ends.Add(e = new Save.End { kind = kind }); e.seen++; if (kind == "weird" && !e.who.Contains(spared())) e.who.Add(spared()); s.Write(); }
        public void playEnding(string kind, string who = null) => Begin(async () =>
        {
            G.replaying = true; foreach (var k in kind == "good" ? REFUSALS : CHOICES) F.Set(k, true); if (kind == "weird") F.Set(SPARE_FLAGS[who ?? "kessler"], false);
            await (kind == "good" ? goodWake() : kind == "bad" ? ending() : kind == "tree" ? grove() : replayWeird());
        });

        static void showEnd(string kind)
        {
            recordEnd(kind); LastEnd = kind;
            var (a, b) = kind == "good" ? ("It was all a dream.", "Ending 1 of 3: Wake Up. You never did what they said, not once. It's Monday again, and everybody on Maple Court is still here.") : kind == "bad" ? ("", "Ending 2 of 3: When I Sleep. You did everything they asked. Twenty years later, Tina is still writing it down. There are two other endings.") : ("Hold still.", "Ending 3 of 3: Half Measures. You did some of what they asked, not all of it. " + SPARED[spared()][1] + " was the one you spared, and the one who stopped you. There are two other endings.");
            string row(bool did, bool not, string x, string y) => did ? x : not ? y : "—"; var teas = string.Join(" ", new[] { F.PLAYED_LILY_D1 ? "Mon" : null, F.PLAYED_LILY_D2 ? "Tue" : null, F.PLAYED_LILY_D5 ? "Fri" : null }.Where(x => x != null));
            Menus.End(a, b, "\nBreakfast: " + row(F.OBEYED_WOMAN_D3, F.DEFIED_WOMAN_D3, "refused it", "ate it") + "   Office key: " + row(F.OBEYED_MAN_D3, F.DEFIED_MAN_D3, "taken", "left it") + "\nMr. Muldoon's porch: " + row(F.OBEYED_FIRE_D3, F.DEFIED_FIRE_D3, "burned", "went home") + "   After close: " + row(F.OBEYED_OFFICE_D4, F.DEFIED_OFFICE_D4, "stayed", "went home") + "\nTheir door: " + row(F.OBEYED_LISTEN_D4, F.DEFIED_LISTEN_D4, "listened", "went to bed") + "   Tea with Sarah: " + (teas == "" ? "never" : teas));
            G.started = false; G.cut(); Menus.Cursor();
        }
        public static string LastEnd = "";

        // ---------------- chapters
        Func<Task> Chapter(string k) => k == "day2" ? day2 : k == "day3" ? day3 : k == "day4" ? day4 : k == "day5" ? day5 : k == "nowhere" ? () => nowhere(false) : k == "lastnight" ? lastNight : k == "grove" ? grove : (Func<Task>)day1;
        /// <summary>Begin a day. Later chapters picked by hand take it that you did everything they asked; going on from a save remembers what you really did.</summary>
        public void start(string key, bool saved = false) => Begin(async () =>
        {
            if (saved) foreach (var f in Save.I.flags) F.Set(f, true); else if (key == "day5" || key == "nowhere" || key == "lastnight" || key == "grove") foreach (var k in CHOICES) F.Set(k, true); await Chapter(key)();
        });
        /// <summary>For the tests: straight into one scene.</summary>
        public void jump(Func<Task> scene, params string[] flags) => Begin(async () => { foreach (var f in flags) F.Set(f, true); await scene(); });
        async void Begin(Func<Task> what)
        {
            try { Menus.Close(); double from = G.post.uFade.value; A.music(null, new Opt { fade = 1.4 }); await G.fade(0, 600); await G.Abandon(); G.post.uFade.value = 0; F.Clear(); G.replaying = false; G.started = true; Menus.Cursor(); await what(); } catch (Exception e) { Debug.LogException(e); }
        }

        /// <summary>The title: a slow pull back from Ray's face. Chin down, eyes up, straight into the lens.</summary>
        public async Task title()
        {
            await G.Abandon(); G.post.uFade.value = 0; F.Clear(); await G.load("town", "front_walk", new Opt { time = "title", noTraffic = true, raked = true }); G.map.setNight(true); G.setSky("title", 1);
            var n = G.spawn("stare", C.owenStare, 15, 22.6, 0); n.anim = "stare"; n.unblinking = true; G.lightSrc(15, 1.75, 23.7, 0xd2e2e6, 1.15, 3.5); double t0 = G.t; var head = n.body.transform.GetComponentsInChildren<Transform>().First(x => x.name == "Head");
            G.camOverride = cam =>
            {
                var h = Space.M(head.position); double k = Math.min(1, (G.t - t0) / 80), e = k * k * (3 - 2 * k), dist = .74 + e * 9, lift = e * 1.1, side = -.16 * (1 - e) - e * 1.2; // he sits right of the middle: the menu needs its corner
                cam.position.set(h.x + side + Math.sin(G.t * .21) * .006, h.y + .08 + lift, h.z + dist); cam.lookAt(h.x + side, h.y + .04 - e * .9 + lift * .4, h.z); cam.fov = 34 + e * 20;
            };
            G.post.uChroma.value = .25; G.cineHold = 0; Menus.Title(); A.amb("title"); await G.fade(1, 5000);
        }

        /// <summary>Somebody out on a lawn on the last night, and the house that goes dark after their picture.</summary>
        class Fig { public string id, def, house; public double x, z, rot; public void Deconstruct(out string i, out string d, out double a, out double b, out double r) { i = id; d = def; a = x; b = z; r = rot; } public void Deconstruct(out string i, out string d, out double a, out double b, out double r, out string h) { i = id; d = def; a = x; b = z; r = rot; h = house; } }
        static Fig fig(string id, string def, double x, double z, double rot, string house) => new Fig { id = id, def = def, x = x, z = z, rot = rot, house = house };
        class News { public double x, z, r; public string mast, date, head, sub, cap; }
        class Stalk { public double z, back; public string def; }
        class Stalker { public double t, seen; }

        // ---------------- first person things the days share
        static async Task getUp()
        {
            G.task("getup", "Get up."); await G.waitFor(() => G.busy == 0 && In.Move.sqrMagnitude > .1f); await G.fade(.15, 200); P.pos.set(1.7, 0, 10.4); P.yaw = -PI / 2; P.pitch = 0; G.eye = 1.62; G.lockMove = false; await G.fade(1, 350); G.done("getup");
        }
        /// <summary>Eating. Later in the week the food stops cooperating.</summary>
        static async Task eat(Opt o = null)
        {
            o = o ?? new Opt(); G.showTool = "fork"; G.forkEmpty = false; await G.timing(new Opt { label = o.label ?? "Take a bite", n = o.n ?? 4, drift = o.drift ?? 0, onHit = i => { G.forkLift = 1; A.chew(); o.onBite?.Invoke(i); } }); G.showTool = null;
        }
        /// <summary>A plate of something on the table in front of you.</summary>
        static Node plateAt(double x, double z, string what = "plate_food") => prop(what, x, .76, z);
        static void dragSoundWhileCarrying(string name, string snd = "drag") { double last = P.moved; G.map.updates.push(() => { if (G.carrying != name) { last = P.moved; return; } if (P.moved - last > .9) { last = P.moved; A.Named(snd); } }); }
        static Npc seatOnBus(string id, string cast, double x, double z) { var n = G.spawn(id, cast, 0, 0, 0, "sit"); n.attach(G.map.bus.obj, x, .5, z, 0); return n; }
    }
}
