using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>Hands the nearest lamps to the shaders every frame.</summary>
    public static class LightRig
    {
        const int Max = 24, Spots = 4;
        static readonly Vector4[] pos = new Vector4[Max], col = new Vector4[Max], lo = new Vector4[Max], hi = new Vector4[Max];
        static readonly Vector4[] sp = new Vector4[Spots], sd = new Vector4[Spots], sc = new Vector4[Spots];
        static readonly List<(float k, PsxLight l)> near = new List<(float, PsxLight)>();
        static readonly int Count = Shader.PropertyToID("_WisLightCount"), Pos = Shader.PropertyToID("_WisLightPos"), Col = Shader.PropertyToID("_WisLightCol"),
            Lo = Shader.PropertyToID("_WisLightMin"), Hi = Shader.PropertyToID("_WisLightMax"), SP = Shader.PropertyToID("_WisSpotPos"), SD = Shader.PropertyToID("_WisSpotDir"), SC = Shader.PropertyToID("_WisSpotCol");

        public class Aim { public readonly Vec position = new Vec(); }
        public class Spot
        {
            public double intensity, angle = .42, distance = 26;
            public readonly Vec position = new Vec();
            public readonly Aim target = new Aim();
            public Color tint = new Color(1, .95f, .75f);
        }
        public static readonly Spot[] spots = { new Spot(), new Spot(), new Spot(), new Spot() };

        public static void Upload(Vector3 eye, float dt)
        {
            near.Clear();
            foreach (var l in PsxLight.All)
            {
                if (!l.lit || l.intensity <= 0) continue;
                l.Flicker(dt);
                float d = Vector3.Distance(l.transform.position, eye);
                if (d - l.range > 60) continue;
                near.Add((d - l.range * .8f, l)); // a street lamp outranks a bedside bulb at the same distance
            }
            near.Sort((a, b) => a.k.CompareTo(b.k));
            int n = Mathf.Min(near.Count, Max);
            for (int i = 0; i < n; i++)
            {
                var l = near[i].l; var p = l.transform.position; var c = l.color * (l.intensity * l.now);
                pos[i] = new Vector4(p.x, p.y, p.z, l.range); col[i] = c;
                if (l.HasRoom) { var a = l.room.min; var b = l.room.max; const float e = .22f; lo[i] = new Vector4(a.x - e, a.y - e, a.z - e, 1); hi[i] = new Vector4(b.x + e, b.y + e, b.z + e, 1); }
                else lo[i] = Vector4.zero;
            }
            Shader.SetGlobalInt(Count, n); Shader.SetGlobalVectorArray(Pos, pos); Shader.SetGlobalVectorArray(Col, col); Shader.SetGlobalVectorArray(Lo, lo); Shader.SetGlobalVectorArray(Hi, hi);
            for (int i = 0; i < Spots; i++)
            {
                var s = spots[i]; var a = Space.U(s.position); var d = (Space.U(s.target.position) - a).normalized; var c = s.tint * (float)s.intensity;
                sp[i] = new Vector4(a.x, a.y, a.z, s.intensity > 0 ? (float)s.distance : 0);
                sd[i] = new Vector4(d.x, d.y, d.z, Mathf.Cos((float)s.angle));
                sc[i] = new Vector4(c.r, c.g, c.b, Mathf.Cos((float)s.angle * .55f));
            }
            Shader.SetGlobalVectorArray(SP, sp); Shader.SetGlobalVectorArray(SD, sd); Shader.SetGlobalVectorArray(SC, sc);
        }
        public static void Reset() { foreach (var s in spots) { s.intensity = 0; s.angle = .42; s.distance = 26; s.tint = new Color(1, .95f, .75f); } }
    }
}
