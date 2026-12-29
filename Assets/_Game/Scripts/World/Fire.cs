using System.Collections.Generic;
using UnityEngine;
namespace WIS
{
    /// <summary>Muldoon's house, burning: ragged flame cards in the windows and on the roof, sparks, smoke, light that never holds still.</summary>
    public class Fire : MonoBehaviour
    {
        class Lick { public Transform t; public Renderer r; public float h, w, ph; }
        class Spark { public Transform t; public Vector3 v; public float life, max; }
        readonly List<Lick> licks = new List<Lick>(); readonly List<Spark> sparks = new List<Spark>(); readonly List<PsxLight> lights = new List<PsxLight>(); float hold;
        Transform Card(string mat, float s) { var o = new GameObject(mat, typeof(MeshFilter), typeof(MeshRenderer)); o.transform.SetParent(transform, false); o.GetComponent<MeshFilter>().sharedMesh = Library.I.UprightQuad; o.GetComponent<MeshRenderer>().sharedMaterial = Library.I.Mat(mat); o.transform.localScale = Vector3.one * s; return o.transform; }
        void Lick_(float x, float y, float z, float h, float w) { var t = Card("fire_a", 1); t.localPosition = Space.U(x, y, z); licks.Add(new Lick { t = t, r = t.GetComponent<Renderer>(), h = h, w = w, ph = Random.value * 9 }); }
        /// <summary>The house stands at x 28..40, z 1..11, its front to the south; walls 5.4 high, the ridge at 8. The fire comes out of the windows, up through the roof and over the porch.</summary>
        public void Build()
        {
            Random.InitState(7); float R(float a, float b) => Random.Range(a, b);
            foreach (float x in new[] { 29.5f, 32.5f, 35.5f, 38.5f }) foreach (float y in new[] { .85f, 3.45f }) for (int i = 0; i < 2; i++) Lick_(x + (i - .5f) * .5f + R(-.1f, .1f), y, 11.2f + i * .08f, R(1.5f, 2.5f), R(.8f, 1.15f));
            for (int i = 0; i < 9; i++) Lick_(28.4f + i * 1.4f + R(-.3f, .3f), 5.1f, 11.45f, R(.9f, 1.9f), R(1.1f, 1.6f));
            for (int i = 0; i < 16; i++) { float k = i % 4 / 3.4f + R(0, .08f); Lick_(R(28.4f, 39.6f), Mathf.Lerp(5.3f, 7.9f, k) - .15f, Mathf.Lerp(11.1f, 6.1f, k), R(1.5f, 3.3f), R(1.2f, 2f)); }
            for (int i = 0; i < 4; i++) { Lick_(27.9f, 1f + i * 1.3f, 9.5f - i * 1.7f, R(1.2f, 2f), 1.1f); Lick_(40.1f, 1f + i * 1.3f, 9.5f - i * 1.7f, R(1.2f, 2f), 1.1f); }
            Lick_(32.9f, .12f, 12.3f, 1.7f, 1f); Lick_(35.2f, .12f, 12.4f, 2.1f, 1.2f); Lick_(33.4f, 2.55f, 12.5f, 1.2f, 1f); Lick_(34.8f, 2.55f, 12.4f, 1.5f, 1.2f);
            for (int i = 0; i < 40; i++) sparks.Add(new Spark { t = Card("spark", .06f), max = .01f });
            for (int i = 0; i < 9; i++) { var t = Card("smoke", 4); licks.Add(new Lick { t = t, h = -1, ph = i, w = 5 }); t.localPosition = Space.U(28 + i * 1.5, 9.4 + i % 3 * 1.8, 6); }
            for (int i = 0; i < 4; i++) Glow(28 + (i + .5) * 3, 1.6 + i % 2 * 2.2, 12.8, 15); Glow(31, 9.6, 9, 13); Glow(37, 9.6, 9, 13);
        }
        void Glow(double x, double y, double z, float range) { var o = new GameObject("Fire light").AddComponent<PsxLight>(); o.transform.SetParent(transform, false); o.transform.position = Space.U(x, y, z); o.color = new Color(1, .46f, .14f); o.range = range; o.intensity = 1; lights.Add(o); }
        void Update()
        {
            float dt = (float)G.dt; hold += dt; if (hold < 1 / 12f) return; float s = hold; hold = 0; float t = (float)G.t; var cam = G.EyePos;
            foreach (var l in licks)
            {
                var d = l.t.position - cam; d.y = 0; l.t.rotation = Quaternion.LookRotation(d);
                if (l.h < 0) { l.t.localScale = Vector3.one * (l.w + Mathf.Sin(t * .4f + l.ph)); l.t.localPosition += new Vector3(.02f, .012f * Mathf.Sin(t + l.ph), 0); continue; }
                float k = .72f + .28f * Mathf.Sin(t * 7 + l.ph) * Mathf.Sin(t * 11.3f + l.ph * 2); bool flip = ((int)(t * 9 + l.ph)) % 2 == 0; l.t.localScale = new Vector3(l.w * (flip ? 1 : -1), l.h * k, 1); l.r.sharedMaterial = Library.I.Mat("fire_" + "abc"[(int)(t * 10 + l.ph) % 3]);
            }
            foreach (var p in sparks)
            {
                p.life += s; if (p.life > p.max) { p.life = 0; p.max = Random.Range(1f, 3f); p.t.localPosition = new Vector3(Random.Range(28.5f, 39.5f), Random.Range(.4f, 3.5f), Random.Range(-13f, -9f)); p.v = new Vector3(Random.Range(-.4f, .8f), Random.Range(1.2f, 2.8f), Random.Range(-.6f, .2f)); }
                p.v += new Vector3(Random.Range(-1f, 1f), 0, Random.Range(-1f, 1f)) * s; p.t.localPosition += p.v * s; p.t.rotation = Quaternion.LookRotation(p.t.position - cam); p.t.localScale = Vector3.one * .07f * (1 - p.life / p.max);
            }
            foreach (var l in lights) l.intensity = Random.Range(.7f, 1.15f);
        }
    }
}
