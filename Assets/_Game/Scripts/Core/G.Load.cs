using System;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WIS
{
    /// <summary>Changing maps, and the heartbeat of the whole thing.</summary>
    public static partial class G
    {
        /// <summary>Goes up when the player leaves for the title: whatever the old story was still waiting for no longer counts.</summary>
        public static int generation { get; private set; }

        public static async Task load(string name, string spawn = null, Opt opts = null)
        {
            opts = opts ?? new Opt(); int gen = generation; ResetStage(); drop(); showTool = null; showModel = null; Puffs.Clear();
            var old = map?.scene; map = null; if (old != null && old.Value.isLoaded) { var u = SceneManager.UnloadSceneAsync(old.Value); while (u != null && !u.isDone) await Task.Yield(); }
            var op = SceneManager.LoadSceneAsync("Map_" + name, LoadSceneMode.Additive); while (!op.isDone) await Task.Yield();
            var scene = SceneManager.GetSceneByName("Map_" + name); SceneManager.SetActiveScene(scene); if (gen != generation) { SceneManager.UnloadSceneAsync(scene); await new TaskCompletionSource<bool>().Task; }
            Resources.UnloadUnusedAssets(); map = new GMap(name, scene, opts); setSky(name == "town" ? opts.time ?? "morning" : name == "redstreet" ? "red" : name == "housedream" ? "sick" : name == "d2" ? "dark" : name == "labdream" ? "safelight" : name == "office" ? "office" : name == "child" ? "warm" : name == "papers" ? "paper" : name == "court" ? "court" : name == "cellblock" ? "cell" : name == "roof" ? "prison" : name, 0);
            Shader.SetGlobalFloat("_WisNight", 0); map.Gather(); var s = map.spawns[spawn];
            if (s) { var p = Space.M(s.transform.position); P.pos.set(p.x, 0, p.z); P.yaw = -s.transform.eulerAngles.y * Mathf.Deg2Rad; } else { if (spawn != null) Debug.LogWarning($"{name} has no spawn {spawn}"); P.pos.set(0, 0, 0); P.yaw = 0; }
            P.pitch = 0; P.eye = eye; P.eyeY = eye; TickCamera();
        }
        static void ResetStage()
        {
            foreach (var n in npcs.Values) n.Remove(); npcs.Clear(); handlers.Clear(); vehicles.Clear(); guards.Clear(); tvs.Clear(); LightRig.Reset(); P.Forget(); ResetCamera(); loopX = null; hot = null; scrubbing = false; onCaught = null;
            hidden = caughtLock = lockMove = lockLook = forkEmpty = false; detect = 0; eye = 1.62; speedMul = 1; roll = shake = 0; fov = 70; post.uWobble.value = post.uNoise.value = post.uChroma.value = post.uPulse.value = breath.value = 0; post.uTint.set(1, 1, 1); strokeT = 0; goal = null;
            A.@static(false); A.engine(0); if (raining) setRain(false); foreach (var m in motes) m.life = 0;
        }
        /// <summary>Stop the story where it is. Everything it waits for is dropped.</summary>
        public static async Task Abandon()
        {
            generation++; busy = 0; started = false; dlg.open = dlg.typing = false; dlg.choices = null; dlg.advance = null; dlg.pick = null; if (dlg.timer != null) dlg.timer.dead = true; talker = null; waiters.Clear(); meter = null; picker = null; clearTasks(); inv.Clear(); dayName = ""; whisperLine.on = cardLine.on = false; flashK = 0; flashing = false; fading = false; fadeDone = null;
            Clock.Clear(); ResetStage(); drop(); await Task.Yield(); await Task.Yield(); Clock.Clear(); waiters.Clear(); busy = 0; A.StopAll();
        }

        public static void Tick(double delta)
        {
            dt = Math.min(.05, delta); t += dt; Clock.Tick(dt); if (map == null) { TickLines(); return; }
            if (started && !Menus.open)
            {
                if (dlg.open && dlg.choices != null) { if (In.Digit >= 0) dlg.pick?.Invoke(In.Digit); else if (In.Up) { dlg.sel = (dlg.sel + dlg.choices.Length - 1) % dlg.choices.Length; A.uiTick(); } else if (In.Down) { dlg.sel = (dlg.sel + 1) % dlg.choices.Length; A.uiTick(); } }
                else if (picker != null) { if (In.Up) picker.Move(-1); else if (In.Down) picker.Move(1); else if (In.Digit >= 0) picker.Choose(In.Digit); }
                if (In.UseDown || In.Click && !In.UseDown) Act(); if (In.PullDown) PullNow();
            }
            if (started) P.Tick(dt); foreach (var n in npcs.Values) n.Tick(dt); if (map == null) return; foreach (var v in vehicles.ToArray()) v.Tick(dt); if (P.riding != null) P.Ride();
            map.Tick(dt, t); TickSky(); TickGuards(); TickCine(); TickCamera(); if (started) TickUse(); TickMeter(); TickPull(); TickHands(); Puffs.Tick((float)dt); TickWaiters(); TickLines();
            foreach (var k in tasks) { k.age += dt; if (k.done) k.doneAge += dt; if (k.bump > 0) k.bump -= dt * 2.5; } if (invBump > 0) invBump -= dt * 1.5;
            if (showModel != null) { var s = P.model; s.n.p.g.visible = true; s.n.anim = showModel; }
            A.Tick(dt);
        }
    }
}
