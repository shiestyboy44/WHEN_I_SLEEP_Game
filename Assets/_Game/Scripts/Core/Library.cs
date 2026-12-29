using System;
using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>Every model, picture, clip and sound the game asks for by name. Filled by the menu "When I Sleep/Build Library".</summary>
    public class Library : ScriptableObject
    {
        [Serializable] public class CastEntry { public string name; public GameObject model; public Texture2D face, blink, talk; }
        public Material figure, held, shadow, screen, ui, sky; public float hips = .889f; public Vector3 hipsRest;
        public List<Material> materials = new List<Material>(); public List<Texture2D> textures = new List<Texture2D>(); public List<GameObject> props = new List<GameObject>();
        public List<CastEntry> cast = new List<CastEntry>(); public List<AnimationClip> clips = new List<AnimationClip>(); public List<AudioClip> sounds = new List<AudioClip>(); public Mesh dome; public TextAsset font;

        static Library _i; public static Library I { get { if (!_i) { _i = Resources.Load<Library>("Library"); _i.Index(); } return _i; } }
        Dictionary<string, Material> m; Dictionary<string, Texture2D> t; Dictionary<string, GameObject> p; Dictionary<string, CastEntry> c; Dictionary<string, AnimationClip> a; Dictionary<string, AudioClip> s; Mesh flat, up;
        void Index()
        {
            m = new Dictionary<string, Material>(); foreach (var x in materials) if (x) m[x.name] = x; t = new Dictionary<string, Texture2D>(); foreach (var x in textures) if (x) t[x.name] = x;
            p = new Dictionary<string, GameObject>(); foreach (var x in props) if (x) p[x.name] = x; c = new Dictionary<string, CastEntry>(); foreach (var x in cast) c[x.name] = x;
            a = new Dictionary<string, AnimationClip>(); foreach (var x in clips) if (x) a[x.name] = x; s = new Dictionary<string, AudioClip>(); foreach (var x in sounds) if (x) s[x.name] = x;
        }
        static readonly HashSet<string> told = new HashSet<string>();
        static T Get<T>(Dictionary<string, T> d, string k, string what, bool quiet = false) where T : class { if (k != null && d.TryGetValue(k, out var v)) return v; if (!quiet && told.Add(what + k)) Debug.LogWarning($"Library has no {what} \"{k}\""); return null; }
        public Material Mat(string n) => Get(m, n, "material"); public Texture2D Tex(string n) => Get(t, n, "picture"); public GameObject Prop(string n) => Get(p, n, "prop"); public bool HasProp(string n) => p.ContainsKey(n);
        public CastEntry Cast(string n) => Get(c, n, "person") ?? c["man"]; public AnimationClip Clip(string n) => Get(a, n, "clip"); public AudioClip Sound(string n, bool quiet = false) => Get(s, n, "sound", quiet);

        static Mesh Quad(string n, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 nrm)
        {
            var q = new Mesh { name = n, vertices = new[] { a, b, c, d }, uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }, normals = new[] { nrm, nrm, nrm, nrm }, colors = new[] { Color.white, Color.white, Color.white, Color.white }, triangles = new[] { 0, 2, 1, 0, 3, 2 } }; q.RecalculateBounds(); return q;
        }
        /// <summary>A unit square lying on the ground.</summary>
        public Mesh FlatQuad { get { if (!flat) flat = Quad("Flat", new Vector3(-.5f, 0, -.5f), new Vector3(.5f, 0, -.5f), new Vector3(.5f, 0, .5f), new Vector3(-.5f, 0, .5f), Vector3.up); return flat; } }
        /// <summary>A unit square standing up, its foot at the origin.</summary>
        public Mesh UprightQuad { get { if (!up) up = Quad("Upright", new Vector3(-.5f, 0, 0), new Vector3(.5f, 0, 0), new Vector3(.5f, 1, 0), new Vector3(-.5f, 1, 0), Vector3.up); return up; } }
        public GameObject Sprite(string mat, float size, Transform parent = null)
        {
            var o = new GameObject(mat, typeof(MeshFilter), typeof(MeshRenderer)); o.transform.SetParent(parent, false); o.transform.localScale = Vector3.one * size;
            o.GetComponent<MeshFilter>().sharedMesh = UprightQuad; o.GetComponent<MeshRenderer>().sharedMaterial = Mat(mat); return o;
        }
    }
}
