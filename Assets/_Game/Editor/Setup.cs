using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace WIS.Editor
{
    /// <summary>Project settings, the stripped-down render pipeline, and the library the game reads its art from.</summary>
    public static class Setup
    {
        const string S = "Assets/_Game/Settings/";
        [MenuItem("When I Sleep/0. Project Settings")]
        public static void Project()
        {
            PlayerSettings.colorSpace = ColorSpace.Gamma; PlayerSettings.productName = "When I Sleep"; PlayerSettings.companyName = "When I Sleep"; PlayerSettings.bundleVersion = "1.0"; PlayerSettings.runInBackground = true; PlayerSettings.resizableWindow = true; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.defaultScreenWidth = 1280; PlayerSettings.defaultScreenHeight = 720; PlayerSettings.forceSingleInstance = false; PlayerSettings.SplashScreen.show = false; PlayerSettings.SplashScreen.showUnityLogo = false; PlayerSettings.usePlayerLog = true;
            Directory.CreateDirectory(S); var rd = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(S + "PsxRenderer.asset"); if (!rd) { rd = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(rd, S + "PsxRenderer.asset"); ResourceReloader.ReloadAllNullIn(rd, UniversalRenderPipelineAsset.packagePath); }
            var rp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(S + "PsxPipeline.asset"); if (!rp) { rp = UniversalRenderPipelineAsset.Create(rd); AssetDatabase.CreateAsset(rp, S + "PsxPipeline.asset"); }
            rp.supportsCameraDepthTexture = false; rp.supportsCameraOpaqueTexture = false; rp.supportsHDR = false; rp.msaaSampleCount = 1; rp.renderScale = 1; rp.shadowDistance = 0; var so = new SerializedObject(rp); foreach (var (k, v) in new[] { ("m_MainLightRenderingMode", 0), ("m_MainLightShadowsSupported", 0), ("m_AdditionalLightsRenderingMode", 0), ("m_AdditionalLightShadowsSupported", 0), ("m_SoftShadowsSupported", 0) }) { var p = so.FindProperty(k); if (p == null) continue; if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = v != 0; else p.intValue = v; } so.ApplyModifiedPropertiesWithoutUndo();
            GraphicsSettings.defaultRenderPipeline = rp; int was = QualitySettings.GetQualityLevel(); for (int i = 0; i < QualitySettings.names.Length; i++) { QualitySettings.SetQualityLevel(i, false); QualitySettings.renderPipeline = rp; QualitySettings.vSyncCount = 1; QualitySettings.antiAliasing = 0; QualitySettings.anisotropicFiltering = AnisotropicFiltering.Disable; QualitySettings.globalTextureMipmapLimit = 0; } QualitySettings.SetQualityLevel(QualitySettings.names.Length - 1, false);
            AssetDatabase.SaveAssets(); Debug.Log("Project settings done: " + PlayerSettings.colorSpace + ", " + GraphicsSettings.defaultRenderPipeline.name);
        }

        static T[] All<T>(string filter, params string[] dirs) where T : Object => AssetDatabase.FindAssets(filter, dirs.Where(AssetDatabase.IsValidFolder).ToArray()).Select(AssetDatabase.GUIDToAssetPath).Distinct().Select(AssetDatabase.LoadAssetAtPath<T>).Where(x => x).OrderBy(x => x.name).ToArray();
        [MenuItem("When I Sleep/2. Build Library")]
        public static void Library()
        {
            const string P = "Assets/_Game/Resources/Library.asset"; var l = AssetDatabase.LoadAssetAtPath<Library>(P); if (!l) { l = ScriptableObject.CreateInstance<Library>(); AssetDatabase.CreateAsset(l, P); }
            var mats = All<Material>("t:Material", "Assets/_Game/Materials"); Material M(string n) => mats.First(m => m.name == n); l.figure = M("_figure"); l.held = M("_held"); l.shadow = M("_shadow"); l.screen = M("_screen"); l.ui = M("_ui"); l.sky = M("_sky"); l.materials = mats.Where(m => !m.name.StartsWith("_")).ToList(); l.textures = All<Texture2D>("t:Texture2D", "Assets/_Game/Art/Textures").ToList(); l.props = All<GameObject>("t:Model", "Assets/_Game/Art/Props").ToList(); l.sounds = All<AudioClip>("t:AudioClip", "Assets/_Game/Audio").ToList(); l.font = AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/_Game/Resources/font.txt");
            l.clips = AssetDatabase.LoadAllAssetsAtPath("Assets/_Game/Art/Characters/anims.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).OrderBy(c => c.name).ToList(); var rig = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Game/Art/Characters/anims.fbx"); var hips = rig.GetComponentsInChildren<Transform>().First(t => t.name == "Hips"); l.hipsRest = hips.localPosition; l.hips = rig.transform.InverseTransformPoint(hips.position).y;
            Texture2D Face(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Game/Art/Characters/Skins/" + n + ".png"); l.cast = All<GameObject>("t:Model", "Assets/_Game/Art/Characters").Where(g => g.name != "anims").Select(g => new Library.CastEntry { name = g.name, model = g, face = Face(g.name), blink = Face(g.name + "_blink"), talk = Face(g.name + "_talk") }).ToList(); l.dome = Dome();
            EditorUtility.SetDirty(l); AssetDatabase.SaveAssets(); Debug.Log($"Library: {l.materials.Count} materials, {l.textures.Count} pictures, {l.props.Count} props, {l.cast.Count} people, {l.clips.Count} clips, {l.sounds.Count} sounds, hips at {l.hips:0.000}");
        }
        static Mesh Dome()
        {
            const string P = "Assets/_Game/Art/SkyDome.asset"; var m = AssetDatabase.LoadAssetAtPath<Mesh>(P); if (m) return m; const int U = 24, V = 13; var v = new Vector3[(U + 1) * (V + 1)]; var t = new System.Collections.Generic.List<int>();
            for (int j = 0; j <= V; j++) for (int i = 0; i <= U; i++) { float a = i / (float)U * Mathf.PI * 2, b = Mathf.Lerp(-.5f, Mathf.PI / 2, j / (float)V); v[j * (U + 1) + i] = new Vector3(Mathf.Sin(a) * Mathf.Cos(b), Mathf.Sin(b), Mathf.Cos(a) * Mathf.Cos(b)) * 200; }
            for (int j = 0; j < V; j++) for (int i = 0; i < U; i++) { int k = j * (U + 1) + i; t.AddRange(new[] { k, k + 1, k + U + 1, k + 1, k + U + 2, k + U + 1 }); } m = new Mesh { name = "SkyDome", vertices = v, triangles = t.ToArray() }; m.bounds = new Bounds(Vector3.zero, Vector3.one * 1000); AssetDatabase.CreateAsset(m, P); return m;
        }
    }
}
