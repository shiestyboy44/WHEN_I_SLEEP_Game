using UnityEngine;
namespace WIS
{
    /// <summary>Starts everything and keeps it running. The only object in the "Game" scene.</summary>
    public class Game : MonoBehaviour
    {
        public static bool paused => Menus.current == "pause" || Menus.open && G.started;
        void Awake()
        {
            DontDestroyOnLoad(gameObject); Application.runInBackground = true; QualitySettings.vSyncCount = 1; Application.targetFrameRate = -1; Test.Prepare(); Settings.Load(); Rig.Make(); Hud.Make(); Menus.Make(); A.Make(); Story.Make();
        }
        void Start() { if (!Test.on) Settings.ApplyScreen(); if (Test.on) Test.Begin(); else JS.Run(Story.I.title); }
        void Update()
        {
            In.Read(); if (In.Back && !Menus.open && G.started) { Menus.Pause(); In.Back = false; }
            for (int i = 0; i < Test.speed; i++) if (!paused) { if (Test.on) { if (i > 0) In.Read(); Test.Steer(); } G.Tick(Test.on ? Test.step : Time.unscaledDeltaTime); } else A.Tick(Time.unscaledDeltaTime);
            Rig.I.Draw(Time.unscaledDeltaTime);
        }
        void OnApplicationFocus(bool f) { if (!f && G.started && !Test.on && !Application.isEditor) Menus.Pause(); else if (f) Menus.Cursor(); }
    }
}
