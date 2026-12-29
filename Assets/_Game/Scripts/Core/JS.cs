using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading.Tasks;

namespace WIS
{
    /// <summary>Maths in double precision under the short names the story uses.</summary>
    public static class Math
    {
        public const double PI = 3.14159265358979;
        static readonly System.Random rng = new System.Random();
        public static double random() => rng.NextDouble();
        public static double sin(double a) => System.Math.Sin(a);
        public static double cos(double a) => System.Math.Cos(a);
        public static double atan2(double a, double b) => System.Math.Atan2(a, b);
        public static double sqrt(double a) => System.Math.Sqrt(a);
        public static double abs(double a) => System.Math.Abs(a);
        public static double pow(double a, double b) => System.Math.Pow(a, b);
        public static double hypot(double a, double b) => System.Math.Sqrt(a * a + b * b);
        public static int floor(double a) => (int)System.Math.Floor(a);
        public static int round(double a) => (int)System.Math.Floor(a + .5);
        public static double min(double a, double b) => a < b ? a : b;
        public static double max(double a, double b) => a > b ? a : b;
        public static int min(int a, int b) => a < b ? a : b;
        public static int max(int a, int b) => a > b ? a : b;
        public static double clamp(double v, double a, double b) => v < a ? a : v > b ? b : v;
        /// <summary>Shortest way round between two angles.</summary>
        public static double wrap(double a) { while (a > PI) a -= PI * 2; while (a < -PI) a += PI * 2; return a; }
    }

    /// <summary>Small helpers that let the story read like a script: wait, do this, then that.</summary>
    public static class JS
    {
        public const double PI = Math.PI;
        public static readonly double[] none = new double[0];

        public static Task sl(double ms) { var t = new TaskCompletionSource<bool>(); Clock.After(ms / 1000, () => t.TrySetResult(true)); return t.Task; }
        public static Task promise(Action<Action> body) { var t = new TaskCompletionSource<bool>(); body(() => t.TrySetResult(true)); return t.Task; }
        public static Task<bool> promiseB(Action<Action<bool>> body) { var t = new TaskCompletionSource<bool>(); body(v => t.TrySetResult(v)); return t.Task; }
        public static Clock.Timer setTimeout(Action fn, double ms = 0) => Clock.After(ms / 1000, fn);
        public static Clock.Timer setTimeout(Func<Task> fn, double ms = 0) => Clock.After(ms / 1000, () => Run(fn));
        public static Clock.Timer setInterval(Action fn, double ms) => Clock.Every(ms / 1000, fn);
        public static void clearInterval(Clock.Timer t) { if (t != null) t.dead = true; }

        /// <summary>Start something and don't wait for it. Anything that goes wrong is logged, never swallowed.</summary>
        public static async void Run(Func<Task> fn)
        {
            try { await fn(); } catch (Exception e) { UnityEngine.Debug.LogException(e); }
        }
        public static async void then(Task t, Action fn) { try { await t; fn(); } catch (Exception e) { UnityEngine.Debug.LogException(e); } }
        public static async void then(Task t, Func<Task> fn) { try { await t; await fn(); } catch (Exception e) { UnityEngine.Debug.LogException(e); } }
        public static Task race(params Task[] t) => Task.WhenAny(t);

        public static void each<T>(IEnumerable<T> a, Action<T> fn) { foreach (var x in a.ToArray()) fn(x); }
        public static void each<T>(IEnumerable<T> a, Action<T, int> fn) { int i = 0; foreach (var x in a.ToArray()) fn(x, i++); }
        public static T pick<T>(IList<T> a, double i, T other) { int k = (int)i; return k >= 0 && k < a.Count && a[k] != null ? a[k] : other; }
        public static T[] join<T>(params IEnumerable<T>[] parts) => parts.Where(p => p != null).SelectMany(p => p).ToArray();
        public static void shuffle<T>(IList<T> a) { for (int i = a.Count - 1; i > 0; i--) { int k = Math.floor(Math.random() * (i + 1)); (a[i], a[k]) = (a[k], a[i]); } }
        /// <summary>The value, or a fallback when it is zero.</summary>
        public static double nz(double v, double other) => v == 0 ? other : v;

        public static int len<T>(this ICollection<T> a) => a.Count;
        public static int len(this string a) => a.Length;
        public static bool every<T>(this IEnumerable<T> a, Func<T, bool> f) => a.All(f);
        public static void push<T>(this List<T> a, T x) => a.Add(x);
        public static bool test(this Regex r, string s) => r.IsMatch(s ?? "");
        public static void Deconstruct(this string[] a, out string x, out string y) { x = a[0]; y = a.Length > 1 ? a[1] : null; }
        public static void Deconstruct(this double[] a, out double x, out double y) { x = a[0]; y = a[1]; }
    }

    /// <summary>Game time. Everything the story waits for runs on this, so pausing the game pauses the story.</summary>
    public static class Clock
    {
        public class Timer { public double at, every; public Action fn; public bool dead; }
        static readonly List<Timer> timers = new List<Timer>();
        static readonly List<Timer> due = new List<Timer>();
        public static double now { get; private set; }
        public static Timer After(double s, Action fn) { var t = new Timer { at = now + System.Math.Max(0, s), fn = fn }; timers.Add(t); return t; }
        public static Timer Every(double s, Action fn) { var t = new Timer { at = now + s, every = System.Math.Max(.01, s), fn = fn }; timers.Add(t); return t; }
        public static void Clear() { foreach (var t in timers) t.dead = true; timers.Clear(); }
        public static int Count => timers.Count;

        public static void Tick(double dt)
        {
            now += dt;
            due.Clear();
            foreach (var t in timers) if (!t.dead && t.at <= now) due.Add(t);
            due.Sort((a, b) => a.at.CompareTo(b.at));
            foreach (var t in due)
            {
                if (t.dead) continue;
                if (t.every > 0) { t.at += t.every; if (t.at < now) t.at = now + t.every; } else t.dead = true;
                try { t.fn(); } catch (Exception e) { UnityEngine.Debug.LogException(e); }
            }
            timers.RemoveAll(t => t.dead);
        }
    }
}
