using System.Linq;
using UnityEditor;
using UnityEngine;
namespace WIS.Editor
{
    public static class BuildGame
    {
        [MenuItem("When I Sleep/5. Build for Windows")]
        public static void Windows()
        {
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(), locationPathName = "Builds/Windows/When I Sleep.exe", target = BuildTarget.StandaloneWindows64, targetGroup = BuildTargetGroup.Standalone, options = BuildOptions.None });
            Debug.Log($"BUILD {r.summary.result}: {r.summary.totalErrors} errors, {r.summary.totalSize / 1048576} MB, {r.summary.totalTime.TotalSeconds:0} s"); foreach (var s in r.steps) foreach (var m in s.messages) if (m.type == LogType.Error) Debug.Log("BUILD ERROR " + m.content);
        }
    }
}
