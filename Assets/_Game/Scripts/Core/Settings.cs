using UnityEngine;
namespace WIS
{
    /// <summary>What the player can change in the options.</summary>
    public static class Settings
    {
        public static double mouse = 1, volume = .9, music = .8, brightness = 1; public static bool dither = true, crt = true, warp = true, pull = true, full = true; public static int text = 1;
        public static void Load()
        {
            mouse = PlayerPrefs.GetFloat("mouse", 1); volume = PlayerPrefs.GetFloat("volume", .9f); music = PlayerPrefs.GetFloat("music", .8f); brightness = PlayerPrefs.GetFloat("brightness", 1);
            dither = PlayerPrefs.GetInt("dither", 1) > 0; crt = PlayerPrefs.GetInt("crt", 1) > 0; warp = PlayerPrefs.GetInt("warp", 1) > 0; pull = PlayerPrefs.GetInt("pull", 1) > 0; full = PlayerPrefs.GetInt("full", 1) > 0; text = PlayerPrefs.GetInt("text", 1);
        }
        public static void Save()
        {
            if (In.bot) return;
            PlayerPrefs.SetFloat("mouse", (float)mouse); PlayerPrefs.SetFloat("volume", (float)volume); PlayerPrefs.SetFloat("music", (float)music); PlayerPrefs.SetFloat("brightness", (float)brightness);
            PlayerPrefs.SetInt("dither", dither ? 1 : 0); PlayerPrefs.SetInt("crt", crt ? 1 : 0); PlayerPrefs.SetInt("warp", warp ? 1 : 0); PlayerPrefs.SetInt("pull", pull ? 1 : 0); PlayerPrefs.SetInt("full", full ? 1 : 0); PlayerPrefs.SetInt("text", text); PlayerPrefs.Save();
        }
        /// <summary>How fast the letters come: slow, normal, fast.</summary>
        public static double TextSpeed => text == 0 ? 1.45 : text == 1 ? 1 : .55;
        public static void ApplyScreen()
        {
            if (Application.isEditor || In.bot) return;
            if (full) { var r = Screen.currentResolution; Screen.SetResolution(r.width, r.height, FullScreenMode.FullScreenWindow); } else Screen.SetResolution(1280, 720, FullScreenMode.Windowed);
        }
    }
}
