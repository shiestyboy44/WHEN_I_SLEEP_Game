using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
namespace WIS
{
    /// <summary>Walks a camera through a map and puts the pictures on one sheet. Only for checking the art.</summary>
    public static class Tour
    {
        public static bool busy; public static string error = "";
        /// <summary>Views are x, z, yaw in degrees (0 looks north, 90 looks west), pitch in degrees, eye height; map coordinates.</summary>
        public static void Go(string map, string time, string file, int cols, double[] v, Action setup = null) { busy = true; error = ""; Run(map, time, file, cols, v, setup); }
        static async void Run(string map, string time, string file, int cols, double[] v, Action setup)
        {
            try
            {
                Menus.Close(); await G.Abandon(); await G.load(map, null, new Opt { time = time }); Hud.off = true; G.fade(1, 1); G.breath.value = 0; setup?.Invoke(); var shots = new List<Texture2D>(); int f0;
                for (int i = 0; i + 4 < v.Length; i += 5)
                {
                    P.pos.set(v[i], 0, v[i + 1]); P.yaw = v[i + 2] * Math.PI / 180; P.pitch = v[i + 3] * Math.PI / 180; G.eye = P.eye = v[i + 4]; f0 = Time.frameCount; float t0 = Time.realtimeSinceStartup; while (Time.frameCount < f0 + 6 || Time.realtimeSinceStartup < t0 + .25f) await Task.Yield(); shots.Add(Rig.I.Shot(1));
                }
                int w = shots[0].width, h = shots[0].height, rows = (shots.Count + cols - 1) / cols; var s = new Texture2D(w * cols, h * rows, TextureFormat.RGB24, false); s.SetPixels32(new Color32[s.width * s.height]);
                for (int i = 0; i < shots.Count; i++) { s.SetPixels32(i % cols * w, (rows - 1 - i / cols) * h, w, h, shots[i].GetPixels32()); UnityEngine.Object.Destroy(shots[i]); }
                s.Apply(); File.WriteAllBytes(file, s.EncodeToPNG()); UnityEngine.Object.Destroy(s);
            }
            catch (Exception e) { error = e.ToString(); Debug.LogException(e); }
            Hud.off = false; busy = false;
        }
    }
}
