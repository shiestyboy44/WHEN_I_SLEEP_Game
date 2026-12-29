using System.Collections.Generic;
using UnityEngine;
namespace WIS
{
    /// <summary>Leaves kicked up by the rake: they flutter, land and are gone.</summary>
    public static class Puffs
    {
        class Bit { public Transform t; public Vector3 v; public float life, spin; }
        static readonly List<Bit> bits = new List<Bit>(); static readonly Stack<Bit> free = new Stack<Bit>(); static readonly Color[] tones = { Space.Hex("#d0602c"), Space.Hex("#e0983a"), Space.Hex("#a07a3c"), Space.Hex("#c86a2c") }; static MaterialPropertyBlock mpb;
        public static void Leaves(double x, double y, double z, int n) => Throw("leaf", x, y, z, n, 1.6f, .09f, true);
        public static void Throw(string mat, double x, double y, double z, int n, float up, float size, bool tint)
        {
            for (int i = 0; i < n; i++)
            {
                var b = free.Count > 0 ? free.Pop() : null; if (b == null || !b.t) { var o = new GameObject("Bit", typeof(MeshFilter), typeof(MeshRenderer)); Object.DontDestroyOnLoad(o); o.GetComponent<MeshFilter>().sharedMesh = Library.I.UprightQuad; b = new Bit { t = o.transform }; }
                b.t.gameObject.SetActive(true); var r = b.t.GetComponent<MeshRenderer>(); r.sharedMaterial = Library.I.Mat(mat); if (mpb == null) mpb = new MaterialPropertyBlock(); mpb.SetColor("_Color", tint ? tones[Random.Range(0, 4)] : Color.white); r.SetPropertyBlock(mpb);
                b.t.position = Space.U(x, y, z) + new Vector3(Random.Range(-.3f, .3f), 0, Random.Range(-.3f, .3f)); b.t.rotation = Random.rotation; b.t.localScale = Vector3.one * size * Random.Range(.8f, 1.3f); b.v = new Vector3(Random.Range(-.7f, .7f), up + Random.value, Random.Range(-.7f, .7f)); b.life = Random.Range(1f, 1.7f); b.spin = Random.Range(-500f, 500f); bits.Add(b);
            }
        }
        public static void Tick(float dt)
        {
            for (int i = bits.Count - 1; i >= 0; i--)
            {
                var b = bits[i]; b.life -= dt; if (!b.t) { bits.RemoveAt(i); continue; } if (b.life <= 0) { b.t.gameObject.SetActive(false); bits.RemoveAt(i); free.Push(b); continue; }
                b.v.y = Mathf.Max(-.9f, b.v.y - 5.5f * dt); b.v.x *= 1 - dt * 1.5f; b.v.z *= 1 - dt * 1.5f; var p = b.t.position + b.v * dt; if (p.y < .03f) { p.y = .03f; b.v = Vector3.zero; b.spin = 0; b.t.rotation = Quaternion.Euler(90, b.life * 0 + i * 40, 0); } else b.t.Rotate(b.spin * dt, 0, b.spin * .6f * dt); b.t.position = p;
            }
        }
        public static void Clear() { foreach (var b in bits) if (b.t) { b.t.gameObject.SetActive(false); free.Push(b); } bits.Clear(); }
    }
}
