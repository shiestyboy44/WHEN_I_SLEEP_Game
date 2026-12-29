using System.Collections.Generic;
using UnityEngine;
namespace WIS
{
    /// <summary>Muldoon's house, burning: ragged flame cards on the porch and the roof, sparks, smoke, light that never holds still.</summary>
    public class Fire : MonoBehaviour
    {
        class Lick { public Transform t; public float h, w, ph; }
        class Spark { public Transform t; public Vector3 v; public float life, max; }
        readonly List<Lick> licks = new List<Lick>(); readonly List<Spark> sparks = new List<Spark>(); readonly List<PsxLight> lights = new List<PsxLight>(); float hold;
        Transform Card(string mat, float s) { var o = new GameObject(mat, typeof(MeshFilter), typeof(MeshRenderer)); o.transform.SetParent(transform, false); o.GetComponent<MeshFilter>().sharedMesh = Library.I.UprightQuad; o.GetComponent<MeshRenderer>().sharedMaterial = Library.I.Mat(mat); o.transform.localScale = Vector3.one * s; return o.transform; }
        public void Build(GameObject house)
        {
            var b = new Bounds(Space.U(34, 1.5, 8), new Vector3(10, 4, 8));
            if (house) { bool f = true; foreach (var r in house.GetComponentsInChildren<Renderer>()) { if (f) b = r.bounds; else b.Encapsulate(r.bounds); f = false; } }
            Random.InitState(7);
            for (int i = 0; i < 46; i++)
            {
                float x = Random.Range(b.min.x + .4f, b.max.x - .4f); bool roof = i % 3 == 0, front = i % 3 == 1; float h = roof ? Random.Range(1.6f, 3.4f) : Random.Range(1.1f, 2.4f);
                var t = Card("flame", 1); t.localPosition = new Vector3(x, roof ? b.max.y - Random.Range(1f, 1.9f) : front ? 0 : .8f, front ? b.min.z - Random.Range(-.1f, .5f) : roof ? Random.Range(b.min.z + 1, b.max.z - 1) : b.min.z - .06f);
                licks.Add(new Lick { t = t, h = h, w = h * Random.Range(.42f, .62f), ph = Random.value * 9 });
            }
            for (int i = 0; i < 40; i++) sparks.Add(new Spark { t = Card("spark", .06f), max = .01f });
            for (int i = 0; i < 9; i++) { var t = Card("smoke", 4); licks.Add(new Lick { t = t, h = -1, ph = i, w = 5 }); t.localPosition = new Vector3(Mathf.Lerp(b.min.x, b.max.x, i / 8f), b.max.y + 1.5f + (i % 3) * 1.8f, b.center.z); }
            for (int i = 0; i < 4; i++) { var o = new GameObject("Fire light").AddComponent<PsxLight>(); o.transform.SetParent(transform, false); o.transform.position = new Vector3(Mathf.Lerp(b.min.x, b.max.x, (i + .5f) / 4), 1.6f + (i % 2) * 2, b.min.z - 1.6f); o.color = new Color(1, .46f, .14f); o.range = 17; o.intensity = 1.5f; lights.Add(o); }
        }
        void Update()
        {
            float dt = (float)G.dt; hold += dt; if (hold < 1 / 12f) return; float s = hold; hold = 0; float t = (float)G.t; var cam = G.EyePos;
            foreach (var l in licks)
            {
                var d = l.t.position - cam; d.y = 0; l.t.rotation = Quaternion.LookRotation(d);
                if (l.h < 0) { l.t.localScale = Vector3.one * (l.w + Mathf.Sin(t * .4f + l.ph)); l.t.localPosition += new Vector3(.02f, .012f * Mathf.Sin(t + l.ph), 0); continue; }
                float k = .72f + .28f * Mathf.Sin(t * 7 + l.ph) * Mathf.Sin(t * 11.3f + l.ph * 2); bool flip = ((int)(t * 9 + l.ph)) % 2 == 0; l.t.localScale = new Vector3(l.w * (flip ? 1 : -1), l.h * k, 1);
            }
            foreach (var p in sparks)
            {
                p.life += s; if (p.life > p.max) { p.life = 0; p.max = Random.Range(1f, 3f); p.t.localPosition = new Vector3(Random.Range(28.5f, 39.5f), Random.Range(.4f, 3.5f), Random.Range(-13f, -9f)); p.v = new Vector3(Random.Range(-.4f, .8f), Random.Range(1.2f, 2.8f), Random.Range(-.6f, .2f)); }
                p.v += new Vector3(Random.Range(-1f, 1f), 0, Random.Range(-1f, 1f)) * s; p.t.localPosition += p.v * s; p.t.rotation = Quaternion.LookRotation(p.t.position - cam); p.t.localScale = Vector3.one * .07f * (1 - p.life / p.max);
            }
            foreach (var l in lights) l.intensity = Random.Range(1.05f, 1.65f);
        }
    }
}
