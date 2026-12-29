using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace WIS
{
    /// <summary>
    /// Everything you hear. The sounds themselves are made by ArtSource/sounds.py; here they are played: a little higher
    /// or lower each time, from the right place, in the room you're in, with the music and the room tone underneath.
    /// </summary>
    public static class A
    {
        class Loop { public AudioSource s; public float to, k, rate = 1; public bool music, dying; }
        static readonly List<AudioSource> pool = new List<AudioSource>(); static readonly Dictionary<string, Loop> loops = new Dictionary<string, Loop>(); static readonly List<Loop> fading = new List<Loop>(); static readonly Dictionary<string, List<AudioClip>> sets = new Dictionary<string, List<AudioClip>>(); static Transform root; static AudioLowPassFilter muffle; static AudioReverbFilter room; static System.Random rng = new System.Random();
        static double R() => rng.NextDouble(); static double Rnd(double a, double b) => a + (b - a) * R(); static float hush = 22000;

        public static void Make()
        {
            root = new GameObject("Sound").transform; Object.DontDestroyOnLoad(root.gameObject); var ear = Rig.I.world.gameObject; muffle = ear.AddComponent<AudioLowPassFilter>(); muffle.cutoffFrequency = 22000; room = ear.AddComponent<AudioReverbFilter>(); room.reverbPreset = AudioReverbPreset.User; Space_("outside", true);
            for (int i = 0; i < 28; i++) { var s = new GameObject("Voice " + i).AddComponent<AudioSource>(); s.transform.SetParent(root); s.playOnAwake = false; s.dopplerLevel = 0; pool.Add(s); }
            sets.Clear(); foreach (var c in Library.I.sounds) { if (!c) continue; var n = c.name; int u = n.LastIndexOf('_'); if (u > 0 && int.TryParse(n.Substring(u + 1), out _)) n = n.Substring(0, u); if (!sets.TryGetValue(n, out var l)) sets[n] = l = new List<AudioClip>(); l.Add(c); }
        }
        static AudioClip Pick(string n) { if (sets.TryGetValue(n, out var l)) return l[rng.Next(l.Count)]; Library.I.Sound(n); return null; }
        static AudioSource Free() { foreach (var s in pool) if (!s.isPlaying) return s; return pool.OrderByDescending(s => s.clip ? s.time / s.clip.length : 1).First(); }

        /// <summary>Play a sound once. With a place, it comes from there.</summary>
        public static AudioSource Play(string n, double vol = 1, double vary = .06, double pitch = 1, Vector3? at = null, double reach = 5, double pan = 0, double delay = 0, bool dry = false)
        {
            if (!root) return null; var c = Pick(n); if (!c) return null; var s = Free(); s.Stop(); s.clip = c; s.loop = false; s.volume = (float)(vol * Settings.volume); s.pitch = (float)(pitch * (1 + Rnd(-vary, vary))); s.panStereo = (float)pan; s.bypassListenerEffects = dry; s.spatialBlend = at.HasValue ? 1 : 0; s.rolloffMode = AudioRolloffMode.Logarithmic; s.minDistance = (float)reach; s.maxDistance = 200; if (at.HasValue) s.transform.position = at.Value; if (delay > 0) s.PlayDelayed((float)delay); else s.Play(); return s;
        }
        public static void At(string n, Vector3 p, double vol = 1, double reach = 2.5) => Play(n, vol, .07, 1, p, reach);
        static void After(double s, System.Action f) => Clock.After(s, f);
        /// <summary>By its name, for chores that say which sound they make.</summary>
        public static void Named(string n) => Play(n == "rake" || n == "mop" || n == "water" || n == "brush" ? n : n, .8, .1);

        // ---- one after the other, everything the story can ask for
        static int foot; public static string ground = "grass";
        public static void step(bool soft) { foot = -foot; if (foot == 0) foot = 1; Play("step_" + Surface(), soft ? .3 : .62, .1, 1, null, 5, foot * .12); if (Surface() == "wood" && R() < .05) Play("creak", .12, .15); }
        static string Surface()
        {
            var m = G.map; if (m == null) return "hard"; if (m.name == "grove") return "leaves"; if (m.name == "town")
            { if (G.inZone("house")) return G.inZone("kitchen") || G.inZone("bath") || G.inZone("garage") ? "hard" : "wood"; if (m.Indoor(P.pos.x, P.pos.z)) return "hard"; double x = P.pos.x, z = P.pos.z; bool road = z > 21.8 && z < 29.6 && x < 60 || x > 49 && x < 59.5; return road ? "hard" : G.inZone("woods") ? "leaves" : "grass"; }
            return m.name == "housedream" || m.name == "d2" || m.name == "child" ? "wood" : m.name == "redstreet" ? "grass" : "hard";
        }
        public static void thud() => Play("thud"); public static void creak() => Play("creak", .7, .15); public static void click() => Play("click", .8); public static void clink() => Play("clink", .7); public static void tick() => Play("tick", .9, .02); public static void pour() => Play("pour", .7); public static void hiss() => Play("hiss", .7); public static void beep() => Play("beep", .55, 0); public static void buzz() => Play("buzz", .6, 0); public static void ding() => Play("ding", .6, 0);
        public static void shutter() => Play("shutter", .9, .02); public static void shout() => Play("shout", .8); public static void gag() => Play("gag", .8); public static void drag() => Play("drag", .8, .12); public static void dragHeavy() => Play("drag_heavy", .9, .1); public static void dog() => Play("dog", .7); public static void scream() => Play("scream", .8, .02); public static void rub() => Play("rub", .55, .12); public static void match() => Play("match", .8); public static void leafPile() => Play("leaf_pile", .9); public static void knock() => Play("knock", .95, .03); public static void dumpster() => Play("dumpster", 1); public static void box() => Play("box", .8, .1); public static void laugh() => Play("laugh", .6, .04); public static void whoosh() => Play("whoosh", .9, .02); public static void clash() => Play("clash", 1, .02); public static void whine() => Play("whine", .6, .05); public static void chew() => Play("chew", .7, .12); public static void chatter() => Play("chatter", .7, .04); public static void leaves() => Play("rake", .7, .12);
        public static void heart() => Play("heart", 1, .02); public static void whisper() => Play("whisper", .55, .1); public static void radioStatic(double d = .8) { var s = Play("radio_static", .6, .05); if (s) After(d, () => { if (s.clip && s.clip.name.StartsWith("radio_static")) s.Stop(); }); }
        public static void watchTick(double x, double z) => Play("tick", .9, .02, 1.25, Space.U(x, 1, z), 2.5); public static void phoneRing(double x, double z) => Play("phone_ring", .8, 0, 1, Space.U(x, 1.2, z), 4); public static void bell(double x, double z) => Play("bell", .6, .03, 1, Space.U(x, 2, z), 8);
        /// <summary>Voices through a wall: syllables you can't make out.</summary>
        public static void muffled(int n = 14, double f0 = 330, double x = double.NaN, double z = 0) { double at = 0; var p = double.IsNaN(x) ? (Vector3?)null : Space.U(x, 1.4, z); for (int i = 0; i < n; i++) { var k = f0 / 330 * Rnd(.9, 1.2); After(at, () => Play("murmur", .5, .05, k, p, 4)); at += R() < .2 ? Rnd(.35, .7) : Rnd(.12, .28); } }
        public static void blip(double f, double v = .03, double d = .04, string type = "square") => Play("blip", Math.min(1, v * 12), 0, f / 440);
        public static void song(double[] notes, double gap = .38) { for (int i = 0; i < notes.Length; i++) { double f = notes[i]; After(i * gap, () => Play("blip_soft", .4, 0, f / 440)); } }

        // ---- voices: a short note for every other letter, each person at their own height
        public static void voice(double f, string cls) { if (cls == "radio") Play("voice_radio", .28, .03, f / 400); else Play(f > 400 ? "voice_high" : "voice_low", cls == "muffled" ? .14 : .3, .05, f / (f > 400 ? 560 : 240)); }
        public static void visitorVoice(string who) => Play("voice_visitor", .32, .06, who == "THE CHILD" ? 1.5 : who == "THE WOMAN" ? 1.15 : who == "MR. PATCHES" ? 1.3 : .85);
        public static void drone(bool on) => Hold("drone", on ? .5 : 0, on ? .8f : 1.6f);

        // ---- the interface: small, dry, never cheerful
        static void Ui(string n, double v = .5, double p = 1) => Play(n, v, .01, p, null, 5, 0, 0, true);
        public static void uiTick() => Ui("ui_tick", .35); public static void uiPick(int i) => Ui("ui_pick", .5, 1 + i * .05); public static void uiWrong() => Ui("ui_wrong", .6); public static void uiChoice() => Ui("ui_choice", .5); public static void uiCard() => Ui("ui_card", .9); public static void uiProgress() => Ui("ui_progress", .35, Rnd(.97, 1.03)); public static void uiTask(bool wrong) => Ui(wrong ? "ui_task_wrong" : "ui_task", wrong ? .7 : .45); public static void uiDone(string how) => Ui(how == "wrong" ? "ui_task_wrong" : "ui_done", .5); public static void uiGive() => Ui("ui_give", .5); public static void uiHit(int i, int n, bool dread) => Ui(dread ? "ui_hit_dread" : "ui_hit", .5, dread ? 1 - i * .04 : 1 + i * .06);

        // ---- things that go on
        static void Hold(string key, double vol, float fade = 1.2f, string clip = null, double pitch = 1, bool music = false)
        {
            if (loops.TryGetValue(key, out var l) && l.s) { l.to = (float)vol; l.rate = 1 / Mathf.Max(.02f, fade); l.s.pitch = (float)pitch; if (vol <= 0) { l.dying = true; loops.Remove(key); fading.Add(l); } return; }
            if (vol <= 0 || !root) return; var c = Pick(clip ?? key); if (!c) return; var s = new GameObject(key).AddComponent<AudioSource>(); s.transform.SetParent(root); s.clip = c; s.loop = true; s.volume = 0; s.pitch = (float)pitch; s.spatialBlend = 0; s.time = music ? 0 : (float)(R() * c.length * .9); s.bypassListenerEffects = music; s.Play(); loops[key] = new Loop { s = s, to = (float)vol, rate = 1 / Mathf.Max(.02f, fade), music = music };
        }
        public static void @static(bool on) => Hold("static", on ? .5 : 0, .1f); public static void siren(bool on) => Hold("siren", on ? .32 : 0, 1.5f); public static void rainLoop(bool on) => Hold("rain", on ? .7 : 0, 1.5f); public static void offhook(bool on) => Hold("offhook", on ? .3 : 0, .05f); public static void engine(double level) => Hold("engine", level > 0 ? .25 + level * .45 : 0, .35f, null, .85 + level * .4);

        // ---- music
        static string tune = ""; static bool keep; public static string musicName => tune; static readonly HashSet<string> Once = new HashSet<string> { "morning", "endBad", "endGood", "fire" };
        public static void music(string name, Opt o = null)
        {
            if (name == tune && !(o?.restart ?? false) && name != null) return; foreach (var k in loops.Keys.Where(k => k.StartsWith("music:")).ToArray()) Hold(k, 0, (float)(o?.fade ?? 2.5)); tune = name ?? ""; keep = name == "endBad" || name == "endGood"; if (name == null) return;
            var clip = name == "morning" ? "music_morning" + Mathf.Clamp(o != null && o.Has("day") ? o.day : F.day, 1, 5) : "music_" + name; Hold("music:" + clip, .85, (float)(o?.fadeIn ?? 2.5), clip, 1, true); if (loops.TryGetValue("music:" + clip, out var l)) l.s.loop = !Once.Contains(name);
        }

        // ---- the sound of a place
        static readonly Dictionary<string, string> MusicFor = new Dictionary<string, string> { { "title", "title" }, { "dream", "dread" }, { "hall", "dread" }, { "redtown", "redtown" }, { "grove", "grove" }, { "fire", "fire" } }; static readonly HashSet<string> Dreamy = new HashSet<string> { "dread", "redtown", "grove", "fire", "title", "nursery" }, Daily = new HashSet<string> { "house", "work", "outside", "evening", "night", "room", "woods" };
        static string place = "", wantPlace = ""; static bool auto_; static double wantT, tickT, spaceT, heartT; static readonly Dictionary<string, double> next = new Dictionary<string, double>();
        public static void amb(string kind) { auto_ = Daily.Contains(kind); wantPlace = ""; SetPlace(kind); }
        static bool Night => G.skyName == "night" || G.skyName == "deepnight" || G.skyName == "evening";
        static void SetPlace(string k)
        {
            if (k == place) return; place = k; foreach (var n in loops.Keys.Where(n => n.StartsWith("amb:")).ToArray()) Hold(n, 0, k == "none" ? .1f : 1.4f); next.Clear(); if (MusicFor.TryGetValue(k, out var m)) music(m); else if (k == "none") { if (!keep) music(null, new Opt { fade = .1 }); } else if (Dreamy.Contains(tune)) music(null, new Opt { fade = 2 });
            if (k == "heli") siren(true); var c = k == "evening" ? "night" : k; if (k != "none") Hold("amb:" + c, 1, 1.6f, "amb_" + c);
        }
        static string DailyPlace() { if (G.inZone("house")) return "house"; foreach (var z in new[] { "lab", "qwik", "backroom", "office" }) if (G.inZone(z)) return "work"; if (G.inZone("gasStore") || G.inZone("church")) return "room"; if (G.inZone("woods") || G.inZone("clearing") || G.inZone("tunnel")) return "woods"; return Night ? "night" : "outside"; }
        static void Now_(string key, double every, double chance, System.Action f) { if (!next.TryGetValue(key, out var t)) { next[key] = Clock.now + Rnd(.3, 1) * every; return; } if (Clock.now < t) return; next[key] = Clock.now + every * Rnd(.8, 1.2); if (R() < chance) f(); }
        static Vector3 Around(double a, double b) { double r = Rnd(a, b), g = Rnd(0, 6.28); return G.EyePos + new Vector3((float)(Math.sin(g) * r), 1.5f, (float)(Math.cos(g) * r)); }
        static void Live()
        {
            int day = Mathf.Max(1, F.day);
            switch (place)
            {
                case "house": Now_("creak", 9, .45, () => Play("creak", .3, .2, 1, Around(3, 7), 3)); Now_("car", 14, .4, () => Play("car_pass", .3, .1)); if (day >= 3) Now_("wh", 31, .35, () => Play("whisper", .12, .1)); break;
                case "outside": if (day < 4) Now_("bird", 2.2, .45, () => Play("bird", .5, .15, 1, Around(8, 30), 10)); Now_("crow", 9, .35, () => Play("crow", .5, .08, 1, Around(12, 40), 12)); Now_("car", 11, .3, () => Play("car_pass", .4, .1)); Now_("dog", 17, .25, () => Play("dog", .35, .1, 1, Around(50, 110), 14)); break;
                case "night": Now_("cricket", .8, .6, () => Play("cricket", .3, .06, 1, Around(3, 14), 5)); Now_("far", 16, .5, () => { double r = R(); if (r < .25) Play("train", .35, .02); else if (r < .6) Play("dog", .3, .1, 1, Around(50, 110), 14); else Play("owl", .5, .05, 1, Around(25, 60), 14); }); Now_("car", 13, .3, () => Play("car_pass", .25, .1)); break;
                case "work": Now_("vent", 12, .35, () => Play("vent", .3, .1)); Now_("car", 10, .4, () => Play("car_pass", .25, .1)); break;
                case "woods": Now_("twig", 1.8, .25, () => Play("twig", .5, .2, 1, Around(6, 18), 6)); if (Night) { Now_("cricket", .8, .5, () => Play("cricket", .3, .06, 1, Around(3, 14), 5)); Now_("owl", 15, .4, () => Play("owl", .5, .05, 1, Around(25, 60), 14)); } else Now_("crow", 9, .3, () => Play("crow", .5, .08, 1, Around(12, 40), 12)); break;
                case "fire": Now_("crack", .22, .8, () => Play("crackle", .4, .3, 1, null, 5, Rnd(-.6, .6))); Now_("beam", 7, .6, () => { Play("thud", .4, .1); Play("creak", .4, .2); }); break;
                case "redtown": Now_("whine", 9, .4, () => Play("whine", .3, .1)); break; case "grove": Now_("wh", 5, .4, () => Play("whisper", .22, .1)); break; case "fluor": Now_("spark", 3.5, .45, () => Play("spark", .4, .2)); break; case "room": Now_("car", 15, .3, () => Play("car_pass", .2, .1)); break; case "hall": case "dream": Now_("swell", 21, .4, () => Play("swell", .3, .1)); break;
            }
        }

        // ---- the room around you
        static string space = "";
        static void Space_(string k, bool now = false)
        {
            if (space == k || !room) return; space = k; var (dry, wet, time, hf, delay) = k == "outside" ? (0f, -2600f, .9f, .4f, .02f) : k == "house" ? (0f, -1700f, .45f, .5f, .004f) : k == "room" ? (0f, -1500f, .6f, .6f, .006f) : k == "hall" ? (-100f, -650f, 2.4f, .5f, .02f) : (-250f, -350f, 4.2f, .4f, .03f);
            room.dryLevel = dry; room.room = wet; room.roomHF = -900; room.decayTime = time; room.decayHFRatio = hf; room.reflectionsLevel = wet - 300; room.reflectionsDelay = delay; room.reverbLevel = wet + 900; room.reverbDelay = delay * 1.4f; room.diffusion = 80; room.density = 80; room.hfReference = 4000; room.lfReference = 250;
        }
        static string PickSpace() { var n = G.map?.name; if (n == null) return "house"; if (n == "town") return G.inZone("tunnel") ? "hall" : G.inZone("house") ? "house" : G.map.Indoor(P.pos.x, P.pos.z) ? "room" : "outside"; return n == "child" || n == "tina" ? "room" : n == "office" || n == "d2" || n == "cellblock" || n == "court" ? "hall" : n == "roof" || n == "grove" ? "outside" : "dream"; }
        public static void StopAll() { foreach (var s in pool) s.Stop(); foreach (var k in loops.Keys.ToArray()) Hold(k, 0, .4f); place = ""; tune = ""; keep = false; auto_ = false; next.Clear(); }

        public static void Tick(double dt)
        {
            if (!root) return; float f = (float)dt; for (int i = fading.Count - 1; i >= 0; i--) { var l = fading[i]; l.k = Mathf.Max(0, l.k - f * l.rate); if (l.s) l.s.volume = l.k * Level(l); if (l.k <= 0) { if (l.s) Object.Destroy(l.s.gameObject); fading.RemoveAt(i); } }
            foreach (var l in loops.Values) { l.k = Mathf.MoveTowards(l.k, l.to, f * l.rate * Mathf.Max(.2f, l.to)); if (l.s) l.s.volume = l.k * Level(l); }
            hush = Mathf.Lerp(hush, G.hidden ? 1400 : 22000, f * (G.hidden ? 4 : 2)); if (muffle) muffle.cutoffFrequency = hush; if (G.map == null) return; Live();
            if ((spaceT -= dt) <= 0) { spaceT = .4; Space_(PickSpace()); if (auto_ && G.map.name == "town") { var w = DailyPlace(); if (w == place) wantPlace = ""; else if (w != wantPlace) { wantPlace = w; wantT = 0; } else if ((wantT += .4) >= .8) { wantPlace = ""; SetPlace(w); } } }
            if (G.searching && tune != "stealth") music("stealth", new Opt { fadeIn = 3 }); else if (!G.searching && tune == "stealth") music(null, new Opt { fade = 4 }); if (G.hidden && (heartT -= dt) <= 0) { heartT = 1.05 - Math.min(1, G.detect) * .35; Play("heart", .45 + G.detect * .5, .01); }
        }
        static float Level(Loop l) => (float)((l.music ? Settings.music : 1) * Settings.volume);
    }
}
