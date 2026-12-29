using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace WIS.Editor
{
    /// <summary>One material per picture. A few get special treatment by name: glass, flames, lamps, leaves.</summary>
    public static class Materials
    {
        static readonly string[] Cut = { "foliage", "pine", "branches", "tuft", "cornrow", "chainlink", "razor", "grate", "leaf", "print_", "polaroid_edge", "fire_" }, Alpha = { "glass", "carglass", "shopglass", "blob", "smoke", "ring", "wet_" }, Add = { "flame", "glow", "mote", "spark", "rain", "light_cone" };
        public static bool CutOut(string n) => n != "leafpile" && Cut.Any(n.StartsWith);
        [MenuItem("When I Sleep/1. Make Materials")]
        public static void Make()
        {
            Directory.CreateDirectory(ArtImport.Mats); var world = Shader.Find("WIS/World"); int made = 0;
            foreach (var g in AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/_Game/Art/Textures" }))
            {
                var p = AssetDatabase.GUIDToAssetPath(g); var n = Path.GetFileNameWithoutExtension(p); if (n.StartsWith("title_") || n.StartsWith("tv_")) continue; var m = Get(n, world, out bool fresh); if (fresh) made++; m.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(p); Dress(m, n); EditorUtility.SetDirty(m);
            }
            // the ones that aren't surfaces
            var fig = Get("_figure", world, out _); fig.SetFloat("_Wrap", .35f); fig.SetFloat("_Sky", 1); EditorUtility.SetDirty(fig); var held = Get("_held", Shader.Find("WIS/Held"), out _); EditorUtility.SetDirty(held);
            var sh = Get("_shadow", world, out _); sh.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(ArtImport.Art + "Textures/blob.png"); Dress(sh, "blob"); sh.SetColor("_Color", new Color(0, 0, 0, .5f)); EditorUtility.SetDirty(sh);
            Get("_screen", Shader.Find("WIS/Screen"), out _); Get("_ui", Shader.Find("WIS/UI"), out _); Get("_sky", Shader.Find("WIS/Sky"), out _); AssetDatabase.SaveAssets(); Debug.Log($"Materials ready, {made} new");
        }
        static Material Get(string n, Shader s, out bool fresh) { var p = ArtImport.Mats + n + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); fresh = !m; if (!m) { m = new Material(s); AssetDatabase.CreateAsset(m, p); } else if (m.shader != s) m.shader = s; return m; }
        static void Blend(Material m, float src, float dst, int q) { m.SetFloat("_Src", src); m.SetFloat("_Dst", dst); m.SetFloat("_ZW", 0); m.renderQueue = q; m.SetFloat("_Cut", 0); }
        static void Dress(Material m, string n)
        {
            m.SetFloat("_Src", 1); m.SetFloat("_Dst", 0); m.SetFloat("_ZW", 1); m.SetFloat("_Cut", 0); m.SetFloat("_Cull", 2); m.SetFloat("_Glow", 0); m.SetFloat("_NightGlow", 0); m.SetFloat("_Alpha", 1); m.SetFloat("_Off", 0); m.SetFloat("_FogK", 1); m.SetFloat("_Sky", -1); m.SetFloat("_Wrap", 0); m.SetColor("_Color", Color.white); m.renderQueue = -1;
            if (CutOut(n)) { m.SetFloat("_Cut", .5f); m.renderQueue = 2450; if (n != "chainlink" && n != "razor" && n != "grate") { m.SetFloat("_Cull", 0); m.SetFloat("_Wrap", .45f); } else m.SetFloat("_Cull", 0); }
            if (Alpha.Any(a => n == a || a.EndsWith("_") && n.StartsWith(a))) { Blend(m, 5, 10, 3000); m.SetFloat("_Cull", n == "carglass" ? 2 : 0); if (n.EndsWith("glass")) m.SetFloat("_Alpha", n == "glass" ? .22f : n == "shopglass" ? .5f : .55f); if (n == "smoke" || n == "ring") m.SetFloat("_Wrap", 1); }
            if (Add.Contains(n)) { Blend(m, 1, 1, 3050); m.SetFloat("_Cull", 0); m.SetFloat("_Glow", 1); }
            if (n == "pull_mark") { Blend(m, 1, 1, 3400); m.SetFloat("_Cull", 0); m.SetFloat("_Glow", 1); m.SetFloat("_FogK", 0); }
            if (n == "blob" || n.StartsWith("print_") || n.StartsWith("paper_")) m.SetFloat("_Off", -1);
            if (n == "lamp_glow" || n == "clockface" || n == "sign_exit") m.SetFloat("_Glow", 1); if (n == "win_lit" || n == "win_lit_curtain" || n == "win_figure" || n == "stained") m.SetFloat("_NightGlow", .95f); if (n == "win_day" || n.StartsWith("fire_")) m.SetFloat("_Glow", 1); if (n == "keys" || n == "mirror") m.SetFloat("_Glow", .25f); if (n == "win_prison") m.SetFloat("_Glow", .45f); if (n == "screen_static") m.SetFloat("_Glow", 1);
        }
    }
}
