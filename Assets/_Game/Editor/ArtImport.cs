using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace WIS.Editor
{
    /// <summary>How everything in Assets/_Game/Art and Assets/_Game/Audio comes in: hard pixels, our own materials, our own clips.</summary>
    public class ArtImport : AssetPostprocessor
    {
        public const string Art = "Assets/_Game/Art/", Mats = "Assets/_Game/Materials/";
        bool Ours => assetPath.StartsWith(Art);
        static readonly string[] Clamp = { "sign_", "tv_", "paper_", "title_", "drawing", "poster_", "win_", "glow", "flame", "smoke", "blob", "leaf.", "mote", "pull_mark", "ring", "spark", "rain", "clockface", "seal" };

        [Serializable] class ClipRow { public string name; public float start, end; public bool loop; }
        [Serializable] class ClipSheet { public float fps, hips; public ClipRow[] clips; }

        void OnPreprocessTexture()
        {
            if (!Ours) return; var t = (TextureImporter)assetImporter; var n = Path.GetFileName(assetPath); bool skin = assetPath.Contains("/Skins/");
            t.textureType = TextureImporterType.Default; t.filterMode = FilterMode.Point; t.textureCompression = TextureImporterCompression.Uncompressed; t.npotScale = TextureImporterNPOTScale.None; t.maxTextureSize = 2048; t.alphaIsTransparency = false; t.anisoLevel = 0;
            t.wrapMode = skin || Clamp.Any(n.StartsWith) ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; bool flat = n.StartsWith("title_") || n.StartsWith("tv_") || n.StartsWith("screen_"); t.mipmapEnabled = !flat; t.mipMapBias = -.35f; t.mipmapFilter = TextureImporterMipFilter.BoxFilter;
            if (Materials.CutOut(Path.GetFileNameWithoutExtension(n))) { t.mipMapsPreserveCoverage = true; t.alphaTestReferenceValue = .5f; }
        }

        void OnPreprocessModel()
        {
            if (!Ours) return; var m = (ModelImporter)assetImporter; bool who = assetPath.Contains("/Characters/"), clips = assetPath.EndsWith("/anims.fbx");
            m.globalScale = 1; m.useFileScale = true; m.importCameras = m.importLights = m.importBlendShapes = m.importVisibility = m.importConstraints = false; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.meshCompression = ModelImporterMeshCompression.Off; m.addCollider = false; m.swapUVChannels = false; m.generateSecondaryUV = false; m.isReadable = false;
            m.materialImportMode = clips ? ModelImporterMaterialImportMode.None : ModelImporterMaterialImportMode.ImportStandard; m.materialLocation = ModelImporterMaterialLocation.InPrefab; m.preserveHierarchy = true;
            if (!who) { m.animationType = ModelImporterAnimationType.None; m.importAnimation = false; return; }
            m.animationType = ModelImporterAnimationType.Generic; m.avatarSetup = ModelImporterAvatarSetup.NoAvatar; m.optimizeGameObjects = false; m.importAnimation = clips; if (!clips) return;
            m.animationCompression = ModelImporterAnimationCompression.Off; m.resampleCurves = true; m.removeConstantScaleCurves = true; var sheet = JsonUtility.FromJson<ClipSheet>(File.ReadAllText(Art + "Characters/anims.json"));
            var take = m.defaultClipAnimations.FirstOrDefault()?.takeName ?? ""; m.clipAnimations = sheet.clips.Select(c => new ModelImporterClipAnimation { name = c.name, takeName = take, firstFrame = c.start, lastFrame = c.end, loopTime = c.loop, wrapMode = c.loop ? WrapMode.Loop : WrapMode.ClampForever, keepOriginalOrientation = true, keepOriginalPositionXZ = true, keepOriginalPositionY = true }).ToArray();
        }
        /// <summary>The models only carry material names; the look comes from our own materials.</summary>
        Material OnAssignMaterialModel(Material material, Renderer renderer)
        {
            if (!Ours) return null; var n = material.name.Split('.')[0]; var m = AssetDatabase.LoadAssetAtPath<Material>(Mats + n + ".mat"); if (!m && !assetPath.Contains("/Characters/")) Debug.LogWarning($"{Path.GetFileName(assetPath)} wants a material \"{n}\" that doesn't exist"); return m ? m : AssetDatabase.LoadAssetAtPath<Material>(Mats + "plain.mat");
        }
        void OnPostprocessModel(GameObject g)
        {
            if (!Ours) return; foreach (var r in g.GetComponentsInChildren<Renderer>(true)) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; }
        }
        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith("Assets/_Game/Audio/")) return; var a = (AudioImporter)assetImporter; bool big = Path.GetFileName(assetPath).StartsWith("music_") || Path.GetFileName(assetPath).StartsWith("amb_"); var s = a.defaultSampleSettings;
            s.loadType = big ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = big ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; s.quality = .6f; s.preloadAudioData = !big; a.loadInBackground = big; a.defaultSampleSettings = s; a.forceToMono = false;
        }
    }
}
