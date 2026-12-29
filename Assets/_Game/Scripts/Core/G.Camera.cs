using System;
using UnityEngine;

namespace WIS
{
    /// <summary>Camera direction. Quiet on purpose: looks turn instead of snapping, the frame drifts a hair while someone talks, and only the visitors get bars and a slow push in.</summary>
    public static partial class G
    {
        class Ease { public double y0, dy, p0, p1, t, d, ly = double.NaN, lp; } static Ease ease; static double push, sway, sy, sp, offT; public static double bars { get; private set; } static bool cine;
        public static bool lookEasing => ease != null;

        public static void look(double dx, double dy)
        {
            if (scrubbing || lockLook || camOverride != null) return; if (Math.abs(dx) + Math.abs(dy) > 0) Stir();
            if (P.riding != null) P.relYaw -= dx; else P.yaw -= dx; P.pitch = Math.clamp(P.pitch - dy, -1.35, 1.3); if (P.yawLimit != null && P.riding == null) P.yaw = Math.clamp(P.yaw, P.yawLimit[0], P.yawLimit[1]);
        }
        /// <summary>Turn your head toward a point; anything else that turns it wins.</summary>
        public static void lookEase(double x, double z, double pitch = double.NaN, double ms = 650)
        {
            if (P.riding != null) return; double y1 = Math.atan2(-(x - P.pos.x), -(z - P.pos.z));
            ease = new Ease { y0 = P.yaw, dy = Math.wrap(y1 - P.yaw), p0 = P.pitch, p1 = double.IsNaN(pitch) ? P.pitch : pitch, d = Math.max(.05, ms / 1000) };
        }
        /// <summary>A cut to black that lands like a slammed door: a shudder of the picture, then nothing.</summary>
        public static void sting()
        {
            A.clash(); double c = post.uChroma.value, n = post.uNoise.value, s = shake; post.uChroma.value = c + 1.4; post.uNoise.value = Math.min(1, n + .22); shake = .05;
            JS.setTimeout(() => { post.uChroma.value = c; post.uNoise.value = n; shake = s; }, 230);
        }
        static void ResetCamera() { ease = null; push = sway = sy = sp = 0; cineHold = 0; camOverride = null; cine = false; bars = 0; }

        static void TickCine()
        {
            if (ease != null)
            {
                if (!double.IsNaN(ease.ly) && (Math.abs(P.yaw - ease.ly) > 1e-6 || Math.abs(P.pitch - ease.lp) > 1e-6)) ease = null;
                else { ease.t += dt; double k = Math.min(1, ease.t / ease.d), e = k * k * (3 - 2 * k); P.yaw = ease.y0 + ease.dy * e; P.pitch = ease.p0 + (ease.p1 - ease.p0) * e; if (P.yawLimit != null) P.yaw = Math.clamp(P.yaw, P.yawLimit[0], P.yawLimit[1]); ease.ly = P.yaw; ease.lp = P.pitch; if (k >= 1) ease = null; }
            }
            bool visitor = dlg.open && dlg.cls == "visitor", want = camOverride != null || visitor || cineHold > 0; if (want) { offT = 0; cine = true; } else if (cine && (offT += dt) > 1.3) cine = false;
            bars += ((cine ? 1 : 0) - bars) * Math.min(1, dt * 4); double to = visitor && camOverride == null ? -7 : 0; push += (to - push) * Math.min(1, dt * (to < push ? .35 : .8));
            double sw = (busy > 0 || dlg.open) && camOverride == null && P.riding == null ? 1 : 0; sway += (sw - sway) * Math.min(1, dt * .8); double a = .006 * sway;
            sy = a * (Math.sin(t * .37) * .6 + Math.sin(t * .71 + 1.3) * .4); sp = a * .7 * (Math.sin(t * .53 + 2.1) * .6 + Math.sin(t * .29 + .4) * .4);
        }
        static double R() => Math.random() - .5;
        static void TickCamera()
        {
            if (camOverride != null)
            {
                cam.roll = 0; try { camOverride(cam); } catch (Exception e) { Debug.LogException(e); camOverride = null; }
                EyePos = Space.U(cam.position) + new Vector3((float)(R() * shake), (float)(R() * shake), 0); EyeRot = cam.rot * Quaternion.Euler(0, 0, (float)(cam.roll + roll) * Mathf.Rad2Deg); EyeFov = (float)cam.fov; return;
            }
            EyePos = Space.U(P.pos.x + R() * shake, P.eyeY + R() * shake, P.pos.z); EyeRot = Quaternion.Euler(-(float)(P.pitch + sp) * Mathf.Rad2Deg, -(float)(P.yaw + sy) * Mathf.Rad2Deg, (float)roll * Mathf.Rad2Deg); EyeFov = (float)(fov + push);
        }
    }
}
