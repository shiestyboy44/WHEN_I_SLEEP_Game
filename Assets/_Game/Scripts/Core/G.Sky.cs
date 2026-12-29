using System;
using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>Light and weather: every hour of the day has its own sky, fog and light, and one can turn into the next.</summary>
    public static partial class G
    {
        class Sky { public Color bg, fog, amb, sun, top, hor, cloud, moonCol; public float near, far, sunK, amt, stars, moon; public Vector3 dir; }
        static Sky S(int bg, int fog, float n, float f, int amb, int sun, float k, float x, float y, float z, int top, int hor, int cloud, float amt, float stars = 0, float moon = 0, int moonCol = 0xffffff) => new Sky { bg = Space.Hex(bg), fog = Space.Hex(fog), near = n, far = f, amb = Space.Hex(amb), sun = Space.Hex(sun), sunK = k, dir = new Vector3(x, y, -z), top = Space.Hex(top), hor = Space.Hex(hor), cloud = Space.Hex(cloud), amt = amt, stars = stars, moon = moon, moonCol = Space.Hex(moonCol) };
        static readonly Dictionary<string, Sky> SKIES = new Dictionary<string, Sky> {
            { "morning", S(0xb9cbd8, 0xaebcc4, 14, 78, 0x86868c, 0xfff0d0, .74f, -.5f, 1, .6f, 0x6f8fb0, 0xd6d2c4, 0xe4e0d6, .5f) },
            { "day", S(0xc4d2dc, 0xb4c0c8, 18, 86, 0x8e8e92, 0xffffff, .66f, .3f, 1, .5f, 0x7c9cbc, 0xc8d4dc, 0xf0f0ea, .45f) },
            { "rain", S(0x6e7880, 0x6a747c, 8, 48, 0x6c767c, 0xb8c4cc, .40f, .2f, 1, .3f, 0x3a4046, 0x76808a, 0x4e565c, 1) },
            { "rainlate", S(0x2a3038, 0x2a3038, 6, 42, 0x404650, 0x8a96a4, .28f, .2f, 1, .3f, 0x14181e, 0x323a44, 0x20262e, 1) },
            { "evening", S(0xb8724c, 0x7a5040, 14, 64, 0x5e4a4a, 0xff9a5a, .55f, 1, .4f, .3f, 0x2a2440, 0xd88a58, 0x6a3a3a, .55f) },
            { "night", S(0x0c1510, 0x0f1914, 7, 42, 0x3a4a42, 0x7a9c8c, .32f, -.3f, 1, .2f, 0x010302, 0x16221b, 0x0d140f, .5f, .8f, 1, 0xc8d4c0) },
            { "deepnight", S(0x070d09, 0x09110c, 5, 35, 0x2e3c34, 0x5e7c70, .24f, -.3f, 1, .2f, 0x000100, 0x0c140e, 0x070b08, .6f, 1, .9f, 0xb8c4b0) },
            { "fire", S(0x1a0a04, 0x1a0c06, 6, 40, 0x4a2a1a, 0xff7a30, .35f, .3f, 1, .4f, 0x080200, 0x5a2008, 0x2a0c04, .7f) },
            { "redtown", S(0x2a0202, 0x300404, 5, 48, 0x6a2626, 0xff5040, .45f, .2f, 1, .4f, 0x0c0000, 0x4a0808, 0x1e0202, .6f, 0, 1, 0xd04030) },
            { "title", S(0x030503, 0x030503, 3, 30, 0x1a221a, 0x6a8a6a, .12f, 0, 1, .3f, 0x000000, 0x0a120c, 0x040604, .5f, .6f, .8f, 0xa8b4a0) },
            { "red", S(0x360404, 0x360404, 3, 26, 0x7a3030, 0xff4030, .5f, .2f, 1, .4f, 0x120000, 0x480606, 0x2a0202, .5f) },
            { "dark", S(0, 0, 3, 20, 0x34343e, 0x8090b0, .2f, 0, 1, .3f, 0, 0, 0, 0) },
            { "sick", S(0x0e130e, 0x141a14, 3, 16, 0x5a6656, 0xd0e0c0, .3f, 0, 1, .2f, 0x050805, 0x1a231a, 0x101810, .6f) },
            { "safelight", S(0x0c0000, 0x1a0000, 2, 13, 0x5a0c0c, 0xff2010, .25f, 0, 1, 0, 0x060000, 0x220000, 0x100000, .3f) },
            { "office", S(0, 0x080a08, 3, 22, 0x4a4e44, 0xe0f0d0, .2f, 0, 1, 0, 0, 0x080a08, 0, 0) },
            { "warm", S(0x1a1410, 0x1a1410, 4, 20, 0x8a7a68, 0xffe0b0, .35f, .3f, 1, .4f, 0x0e0a08, 0x2a1e16, 0x1a1410, .3f) },
            { "grove", S(0x220a0a, 0x1c0a0a, 6, 44, 0x7a4650, 0xc05048, .55f, 0, 1, .3f, 0x060101, 0x2a0a0c, 0x140405, .6f, 0, 1, 0xb03030) },
            { "court", S(0x14110e, 0x14110e, 10, 44, 0x8a8274, 0xfff0d8, .42f, .4f, 1, .5f, 0, 0x14110e, 0, 0) },
            { "cell", S(0x050605, 0x07080a, 4, 30, 0x525a62, 0xc8d8e8, .18f, 0, 1, .2f, 0, 0x07080a, 0, 0) },
            { "prison", S(0x080b10, 0x0e1218, 22, 235, 0x4a525e, 0xa0b0c4, .40f, -.2f, 1, .3f, 0x020306, 0x161c24, 0x0e1218, 1) },
            { "paper", S(0, 0, 3, 12, 0x2a2420, 0xffe0b0, .2f, 0, 1, .3f, 0, 0, 0, 0) },
            { "tina", S(0x0c0a08, 0x0c0a08, 4, 18, 0x6a5e50, 0xffe0b0, .25f, .3f, 1, .4f, 0, 0x0c0a08, 0, 0) } };
        static Sky from, to, now = SKIES_first(); static double skyT, skyMs; public static string skyName { get; private set; } = "day"; public static Color skyBg => now.bg;
        static Sky SKIES_first() => new Sky { near = 5, far = 50, dir = Vector3.up };

        /// <summary>Turn the sky into another one, over some time.</summary>
        public static void setSky(string name, double ms = 4000)
        {
            if (!SKIES.TryGetValue(name, out var s)) { Debug.LogWarning("no sky " + name); return; } skyName = name;
            if (ms <= 1) { now = s; to = null; ApplySky(); return; } from = now; to = s; skyT = 0; skyMs = ms;
        }
        static Color L(Color a, Color b, float k) => Color.Lerp(a, b, k); static float F_(float a, float b, float k) => a + (b - a) * k;
        static void TickSky()
        {
            if (to != null)
            {
                skyT += dt * 1000; float k = Mathf.Min(1, (float)(skyT / skyMs)); var a = from; var b = to;
                now = new Sky { bg = L(a.bg, b.bg, k), fog = L(a.fog, b.fog, k), amb = L(a.amb, b.amb, k), sun = L(a.sun, b.sun, k), top = L(a.top, b.top, k), hor = L(a.hor, b.hor, k), cloud = L(a.cloud, b.cloud, k), moonCol = L(a.moonCol, b.moonCol, k), near = F_(a.near, b.near, k), far = F_(a.far, b.far, k), sunK = F_(a.sunK, b.sunK, k), amt = F_(a.amt, b.amt, k), stars = F_(a.stars, b.stars, k), moon = F_(a.moon, b.moon, k), dir = Vector3.Slerp(a.dir, b.dir, k) };
                if (k >= 1) to = null; ApplySky();
            }
            TickRain();
        }
        static void ApplySky()
        {
            var s = now; Shader.SetGlobalColor("_WisSkyAmb", s.amb); Shader.SetGlobalColor("_WisAmb", s.amb * .62f); Shader.SetGlobalVector("_WisSunDir", s.dir.normalized); Shader.SetGlobalColor("_WisSunCol", s.sun * s.sunK);
            Shader.SetGlobalColor("_WisFogCol", s.fog); Shader.SetGlobalVector("_WisFog", new Vector4(s.near, s.far, 1, 0));
            Shader.SetGlobalColor("_SkyTop", s.top); Shader.SetGlobalColor("_SkyHor", s.hor); Shader.SetGlobalColor("_SkyLow", s.fog); Shader.SetGlobalColor("_SkyCloud", s.cloud); Shader.SetGlobalColor("_SkyMoonCol", s.moonCol); Shader.SetGlobalVector("_SkyK", new Vector4(s.amt, s.stars, s.moon, 0));
        }

        // ---- rain: streaks round the camera, rings on the ground
        const int Drops = 700; static GameObject rainObj; static Mesh rainMesh; static readonly Vector3[] drops = new Vector3[Drops], rv = new Vector3[Drops * 4]; static bool raining; static Splashes splash;
        public static void setRain(bool on)
        {
            if (rainObj) UnityEngine.Object.Destroy(rainObj); rainObj = null; if (raining != on) A.rainLoop(on); raining = on; if (!on) return;
            rainObj = new GameObject("Rain", typeof(MeshFilter), typeof(MeshRenderer)); rainMesh = new Mesh { name = "Rain" }; rainMesh.MarkDynamic(); var tri = new int[Drops * 6]; var col = new Color[Drops * 4]; var uv = new Vector2[Drops * 4];
            for (int i = 0; i < Drops; i++) { drops[i] = new Vector3((float)R() * 26, (float)Math.random() * 12, (float)R() * 26); new[] { 0, 1, 2, 0, 2, 3 }.CopyTo(tri, i * 6); for (int k = 0; k < 6; k++) tri[i * 6 + k] += i * 4; var c = new Color(.62f, .68f, .74f, 1); col[i * 4] = col[i * 4 + 1] = col[i * 4 + 2] = col[i * 4 + 3] = c; }
            rainMesh.vertices = rv; rainMesh.colors = col; rainMesh.uv = uv; rainMesh.triangles = tri; rainObj.GetComponent<MeshFilter>().sharedMesh = rainMesh; rainObj.GetComponent<MeshRenderer>().sharedMaterial = Library.I.Mat("rain"); splash = rainObj.AddComponent<Splashes>();
        }
        static void TickRain()
        {
            if (!rainObj) return; var c = EyePos; var side = EyeRot * Vector3.right * .009f; float f = (float)dt * 15; bool indoor = map != null && map.Indoor(P.pos.x, P.pos.z) && camOverride == null;
            for (int i = 0; i < Drops; i++)
            {
                ref var d = ref drops[i]; d.y -= f; if (d.y < -1) { d.y += 12; } // wrap around the camera instead of following it, so running through it feels right
                float x = c.x + Mathf.Repeat(d.x - c.x + 13, 26) - 13, z = c.z + Mathf.Repeat(d.z - c.z + 13, 26) - 13; var p = new Vector3(x, d.y, z); bool hide = p.y < 0 || map != null && map.Indoor(x, -z); int k = i * 4;
                if (hide) { rv[k] = rv[k + 1] = rv[k + 2] = rv[k + 3] = p; continue; } var up = new Vector3(.02f, .42f, 0); rv[k] = p - side; rv[k + 1] = p - side + up; rv[k + 2] = p + side + up; rv[k + 3] = p + side;
            }
            rainMesh.vertices = rv; rainMesh.bounds = new Bounds(c, Vector3.one * 60);
        }
    }
}
