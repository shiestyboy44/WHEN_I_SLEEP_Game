using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Newtonsoft.Json.Linq;

namespace WIS.Editor
{
    /// <summary>
    /// Builds one scene per map from what Blender exported. Everything it makes hangs under "Generated" and is replaced on
    /// the next build; anything you put in the scene yourself, next to it, is left alone.
    /// </summary>
    public static class MapSceneBuilder
    {
        const string World = "Assets/_Game/Art/World/", Out = "Assets/_Game/Scenes/Maps/"; public static readonly string[] Maps = { "town", "redstreet", "grove", "housedream", "labdream", "office", "child", "papers", "court", "cellblock", "roof", "tina", "d2" };
        [MenuItem("When I Sleep/3. Build All Maps")] public static void All() { foreach (var m in Maps) Build(m); GameScene(); }

        static float F(JToken t) => (float)t; static Vector3 U(JToken p) => new Vector3(F(p[0]), F(p[1]), -F(p[2])); static float Y(JToken o) => o["ry"] != null ? -F(o["ry"]) * Mathf.Rad2Deg : 0;
        static Transform Group(string n, Transform p) { var t = new GameObject(n).transform; t.SetParent(p, false); return t; }
        public static void Build(string map)
        {
            var path = Out + "Map_" + map + ".unity"; Directory.CreateDirectory(Out); var s = File.Exists(path) ? EditorSceneManager.OpenScene(path, OpenSceneMode.Single) : EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); RenderSettings.skybox = null; RenderSettings.fog = false; RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = Color.black;
            var J = JObject.Parse(File.ReadAllText(World + map + ".json")); var root = s.GetRootGameObjects().FirstOrDefault(g => g.GetComponent<MapInfo>())?.transform; if (!root) root = new GameObject("Map").AddComponent<MapInfo>().transform; var info = root.GetComponent<MapInfo>(); info.mapName = map; if (J["bounds"] is JArray b && b.Count == 4) { info.boundsMin = new Vector2(F(b[0]), -F(b[3])); info.boundsMax = new Vector2(F(b[2]), -F(b[1])); }
            var old = root.Find("Generated"); if (old) Object.DestroyImmediate(old.gameObject); var gen = Group("Generated", root); var fbx = AssetDatabase.LoadAssetAtPath<GameObject>(World + map + ".fbx"); var model = (GameObject)PrefabUtility.InstantiatePrefab(fbx, s); model.name = "Model"; model.transform.SetParent(gen, false); var kids = model.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
            foreach (var d in J["dyn"] ?? new JArray())
            {
                var n = (string)d["name"]; var k = (string)d["kind"] ?? ""; if (!kids.TryGetValue(n, out var t)) { t = Group(n, model.transform); t.localPosition = U(d["pos"]); t.localRotation = Quaternion.Euler(0, Y(d), 0); if (k != "leaves" && k != "") Debug.LogWarning($"{map}: no model for {n} ({k})"); }
                if (k == "door" || k == "slide") { var q = t.gameObject.AddComponent<Door>(); q.width = d["width"] != null ? F(d["width"]) : .9f; q.swing = d["swing"] != null ? F(d["swing"]) : 1; q.auto = (d["auto"] == null || (bool)d["auto"]) && !(d["locked"] != null && (bool)d["locked"]) && k == "door"; q.slides = k == "slide"; }
                var part = t.gameObject.AddComponent<MapPart>(); part.kind = k; part.house = (string)d["house"] ?? ""; part.startHidden = d["hidden"] != null && (bool)d["hidden"]; if (d["size"] is JArray z) part.blocks = new Vector3(F(z[0]), F(z[1]), F(z[2]));
            }
            var g0 = Group("Solids", gen); foreach (var q in J["solids"] ?? new JArray()) { var o = new GameObject((string)q["tag"] ?? "solid"); o.transform.SetParent(g0, false); o.transform.localPosition = U(q["c"]); o.transform.localRotation = Quaternion.Euler(0, Y(q), 0); o.AddComponent<BoxCollider>().size = new Vector3(F(q["s"][0]), F(q["s"][1]), F(q["s"][2])); }
            g0 = Group("Lights", gen); foreach (var q in J["lights"] ?? new JArray())
            {
                var l = Group((string)q["name"], g0).gameObject.AddComponent<PsxLight>(); l.transform.localPosition = U(q["p"]); ColorUtility.TryParseHtmlString((string)q["color"], out l.color); l.intensity = F(q["i"]); l.range = F(q["r"]); l.kind = (string)q["kind"] ?? "always"; l.flicker = q["flicker"] == null ? 0 : q["flicker"].Type == JTokenType.Boolean ? ((bool)q["flicker"] ? .25f : 0) : F(q["flicker"]); l.lit = q["on"] == null || (bool)q["on"];
                if (q["box"] is JArray x) { var a = new Vector3(F(x[0]), F(x[1]), -F(x[5])); var c = new Vector3(F(x[3]), F(x[4]), -F(x[2])); var r = new Bounds(); r.SetMinMax(a, c); l.room = r; }
            }
            g0 = Group("Places", gen); foreach (var q in (JObject)J["anchors"] ?? new JObject()) { var a = Group(q.Key, g0).gameObject.AddComponent<MapAnchor>(); a.transform.localPosition = U(q.Value["p"]); a.reach = F(q.Value["r"]); }
            g0 = Group("Zones", gen); foreach (var q in (JObject)J["zones"] ?? new JObject()) { var a = Group(q.Key, g0).gameObject.AddComponent<MapZone>(); var v = q.Value; a.transform.localPosition = new Vector3((F(v[0]) + F(v[2])) / 2, 0, -(F(v[1]) + F(v[3])) / 2); a.size = new Vector2(Mathf.Abs(F(v[2]) - F(v[0])), Mathf.Abs(F(v[3]) - F(v[1]))); }
            g0 = Group("Spawns", gen); foreach (var q in (JObject)J["spawns"] ?? new JObject()) { var a = Group(q.Key, g0).gameObject.AddComponent<MapSpawn>(); a.transform.localPosition = U(q.Value["p"]); a.transform.localRotation = Quaternion.Euler(0, -F(q.Value["yaw"]) * Mathf.Rad2Deg, 0); }
            g0 = Group("Marks", gen); if (J["marks"] is JObject mk) foreach (var q in mk) { var a = Group(q.Key, g0).gameObject.AddComponent<MapMark>(); a.transform.localPosition = U(q.Value); }
            if (J["paths"] is JObject ps && ps.Count > 0)
            {
                g0 = Group("Paths", gen); foreach (var q in ps) { var lines = q.Value.HasValues && q.Value[0].HasValues && q.Value[0][0] is JArray ? q.Value.ToArray() : new[] { q.Value }; foreach (var line in lines) { var a = Group(q.Key, g0).gameObject.AddComponent<MapPath>(); foreach (var v in line) a.points.Add(v.Count() > 2 ? U(v) : new Vector3(F(v[0]), 0, -F(v[1]))); } }
            }
            EditorSceneManager.SaveScene(s, path); Debug.Log($"Map {map}: {J["solids"]?.Count()} solids, {J["lights"]?.Count()} lights, {J["dyn"]?.Count()} parts, {model.GetComponentsInChildren<Renderer>(true).Length} meshes");
        }
        [MenuItem("When I Sleep/4. Game Scene and Build List")]
        public static void GameScene()
        {
            const string P = "Assets/_Game/Scenes/Game.unity"; if (!File.Exists(P)) { var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); RenderSettings.skybox = null; new GameObject("Game").AddComponent<Game>(); EditorSceneManager.SaveScene(s, P); }
            EditorBuildSettings.scenes = new[] { P }.Concat(Maps.Select(m => Out + "Map_" + m + ".unity")).Where(File.Exists).Select(p => new EditorBuildSettingsScene(p, true)).ToArray(); EditorSceneManager.OpenScene(P);
        }
    }
}
