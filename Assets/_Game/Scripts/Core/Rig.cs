using UnityEngine;
using UnityEngine.UI;

namespace WIS
{
    /// <summary>The picture: the world is drawn very small, the text onto a second small picture, and both are blown up to the screen without smoothing.</summary>
    public class Rig : MonoBehaviour
    {
        public static Rig I; public static int W = 426, H = 240, Scale = 3; public Camera world, ui; RenderTexture worldRT, uiRT; Material screen; Transform sky; int sw, sh; RawImage present;
        public const int UiLayer = 5;

        public static Rig Make()
        {
            var o = new GameObject("Rig"); DontDestroyOnLoad(o); I = o.AddComponent<Rig>(); I.Build(); return I;
        }
        void Build()
        {
            world = new GameObject("World camera").AddComponent<Camera>(); world.transform.SetParent(transform); world.clearFlags = CameraClearFlags.SolidColor; world.nearClipPlane = .05f; world.farClipPlane = 260; world.cullingMask = ~(1 << UiLayer); world.allowHDR = world.allowMSAA = false; world.depth = -3; world.gameObject.AddComponent<AudioListener>();
            ui = new GameObject("Text camera").AddComponent<Camera>(); ui.transform.SetParent(transform); ui.transform.position = new Vector3(0, -500, 0); ui.orthographic = true; ui.clearFlags = CameraClearFlags.SolidColor; ui.backgroundColor = Color.clear; ui.cullingMask = 1 << UiLayer; ui.nearClipPlane = .1f; ui.farClipPlane = 20; ui.allowHDR = ui.allowMSAA = false; ui.depth = -2;
            var last = new GameObject("Screen camera").AddComponent<Camera>(); last.transform.SetParent(transform); last.cullingMask = 0; last.clearFlags = CameraClearFlags.SolidColor; last.backgroundColor = Color.black; last.depth = 0; last.allowHDR = last.allowMSAA = false;
            var c = new GameObject("Screen", typeof(Canvas)); c.transform.SetParent(transform); var cv = c.GetComponent<Canvas>(); cv.renderMode = RenderMode.ScreenSpaceOverlay; screen = new Material(Library.I.screen);
            present = new GameObject("Picture").AddComponent<RawImage>(); present.transform.SetParent(c.transform, false); present.rectTransform.anchorMin = Vector2.zero; present.rectTransform.anchorMax = Vector2.one; present.rectTransform.sizeDelta = Vector2.zero; present.material = screen; present.raycastTarget = false;
            var d = new GameObject("Sky", typeof(MeshFilter), typeof(MeshRenderer)); d.transform.SetParent(transform); d.GetComponent<MeshFilter>().sharedMesh = Library.I.dome; d.GetComponent<MeshRenderer>().sharedMaterial = Library.I.sky; sky = d.transform; Fit();
        }
        void Fit()
        {
            sw = Screen.width; sh = Screen.height; Scale = Mathf.Max(1, Mathf.RoundToInt(sh / 250f)); H = Mathf.Max(200, sh / Scale); W = Mathf.Max(H * 4 / 3, sw / Scale); W -= W % 2; H -= H % 2;
            foreach (var r in new[] { worldRT, uiRT }) if (r) r.Release(); worldRT = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Point, name = "World" }; uiRT = new RenderTexture(W, H, 16, RenderTextureFormat.ARGB32) { filterMode = FilterMode.Point, name = "Text" };
            world.targetTexture = worldRT; ui.targetTexture = uiRT; ui.orthographicSize = H / 2f; present.texture = worldRT; screen.SetTexture("_World", worldRT); screen.SetTexture("_Ui", uiRT);
            Shader.SetGlobalVector("_WisGrid", new Vector4(W / 2f, H / 2f, 1, 1)); Hud.Fit();
        }
        static readonly int HeldProj = Shader.PropertyToID("_WisHeldProj");
        public void Draw(float dt)
        {
            if (Screen.width != sw || Screen.height != sh) Fit();
            world.transform.SetPositionAndRotation(G.EyePos, G.EyeRot); if (G.EyeFov > 1) world.fieldOfView = G.EyeFov; world.backgroundColor = G.skyBg; sky.position = G.EyePos; LightRig.Upload(G.EyePos, dt);
            var p = Matrix4x4.Perspective(57, W / (float)H, .02f, 6); Shader.SetGlobalMatrix(HeldProj, GL.GetGPUProjectionMatrix(p, true)); Shader.SetGlobalVector("_WisGrid", new Vector4(W / 2f, H / 2f, Settings.warp ? 1 : 0, Settings.warp ? 1 : 0));
            var q = G.post; var tint = q.uTint; screen.SetVector("_Tint", new Vector4((float)tint.x, (float)tint.y, (float)tint.z, 1)); screen.SetVector("_Fx", new Vector4((float)q.uWobble.value, (float)q.uChroma.value, (float)q.uPulse.value, (float)q.uNoise.value));
            screen.SetVector("_Fx2", new Vector4((float)q.uFade.value, (float)G.bars, (float)(G.t % 1000), (float)G.breath.value)); screen.SetVector("_Look", new Vector4(Settings.dither ? 1 : 0, Settings.crt ? 1 : 0, Settings.crt ? 1 : 0, (float)Settings.brightness));
            var f = G.flashCol; screen.SetVector("_Flash", new Vector4(f.r, f.g, f.b, (float)G.flashK)); screen.SetVector("_Tug", new Vector4(G.tugSide < 0 ? (float)G.tug : 0, G.tugSide > 0 ? (float)G.tug : 0, G.tugRed ? 1 : 0, (float)G.detect));
        }
        /// <summary>The picture exactly as the player sees it, for test screenshots.</summary>
        public Texture2D Shot(int scale = 2)
        {
            if (Application.isBatchMode) { world.Render(); if (ui) ui.Render(); } // the test player has no window, so nothing is drawn unless asked
            var rt = RenderTexture.GetTemporary(W * scale, H * scale, 0, RenderTextureFormat.ARGB32); var old = RenderTexture.active; Graphics.Blit(worldRT, rt, screen); RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); t.Apply(); RenderTexture.active = old; RenderTexture.ReleaseTemporary(rt); return t;
        }
        /// <summary>The mouse in the small picture's pixels, from the top left.</summary>
        public static Vector2 Mouse { get { var m = In.Mouse01; return new Vector2(m.x * W, (1 - m.y) * H); } }
    }
}
