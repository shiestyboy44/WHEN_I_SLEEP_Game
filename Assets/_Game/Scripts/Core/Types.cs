using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using System.Threading.Tasks;
using UnityEngine;

namespace WIS
{
    /// <summary>
    /// A point in map space: x east, y up, z south. That is how the town is drawn on paper, so the story can say
    /// "(9, 14)" and mean the front walk. Unity's z points the other way; <see cref="Space"/> converts.
    /// </summary>
    public class Vec
    {
        double _x, _y, _z;
        internal Action changed;
        public Vec(double x = 0, double y = 0, double z = 0) { _x = x; _y = y; _z = z; }
        public double x { get => _x; set { _x = value; changed?.Invoke(); } }
        public double y { get => _y; set { _y = value; changed?.Invoke(); } }
        public double z { get => _z; set { _z = value; changed?.Invoke(); } }
        public Vec set(double x, double y, double z) { _x = x; _y = y; _z = z; changed?.Invoke(); return this; }
        public Vec copy(Vec o) => set(o._x, o._y, o._z);
        public Vec clone() => new Vec(_x, _y, _z);
        public override string ToString() => $"({_x:0.00}, {_y:0.00}, {_z:0.00})";
    }

    /// <summary>A spot on the map with a reach, for things you can use.</summary>
    public class Pt { public double x, y = double.NaN, z, r; }

    public static class Space
    {
        public static Vector3 U(double x, double y, double z) => new Vector3((float)x, (float)y, -(float)z);
        public static Vector3 U(Vec v) => U(v.x, v.y, v.z);
        public static Vec M(Vector3 v) => new Vec(v.x, v.y, -v.z);
        const float D = Mathf.Rad2Deg;
        /// <summary>Turns in map space (applied x, then y, then z, like the original) as a Unity rotation.</summary>
        public static Quaternion Q(double rx, double ry, double rz) =>
            Quaternion.Euler(-(float)rx * D, 0, 0) * Quaternion.Euler(0, -(float)ry * D, 0) * Quaternion.Euler(0, 0, (float)rz * D);
        public static Color Hex(int c) => new Color32((byte)(c >> 16), (byte)(c >> 8), (byte)c, 255);
        public static Color Hex(string c) => ColorUtility.TryParseHtmlString(c, out var k) ? k : Color.white;
    }

    /// <summary>A dictionary that answers with nothing instead of an error when something isn't there (any more).</summary>
    public class Dict<T>
    {
        readonly Dictionary<string, T> d = new Dictionary<string, T>();
        public T this[string k] { get => k != null && d.TryGetValue(k, out var v) ? v : default; set => d[k] = value; }
        public bool Has(string k) => k != null && d.ContainsKey(k);
        public bool Remove(string k) => d.Remove(k);
        public void Clear() => d.Clear();
        public int Count => d.Count;
        public List<string> Keys => new List<string>(d.Keys);
        public List<T> Values => new List<T>(d.Values);
    }
    public class Strs : HashSet<string> { }
    public class Strmap : Dictionary<string, string> { }

    /// <summary>
    /// Every optional setting the story can pass to something. Unset is not the same as zero or false, so the values
    /// live in a dictionary and two sets of options can be merged.
    /// </summary>
    public class Opt
    {
        readonly Dictionary<string, object> d = new Dictionary<string, object>();
        double? N([CallerMemberName] string k = null) => d.TryGetValue(k, out var v) ? (double?)v : null;
        bool B([CallerMemberName] string k = null) => d.TryGetValue(k, out var v) && (bool)v;
        T R<T>([CallerMemberName] string k = null) where T : class => d.TryGetValue(k, out var v) ? (T)v : null;
        void S(object v, [CallerMemberName] string k = null) { if (v == null) d.Remove(k); else d[k] = v; }
        public bool Has(string k) => d.ContainsKey(k);

        public double? r { get => N(); set => S(value); }
        public double? pri { get => N(); set => S(value); }
        public double? scrub { get => N(); set => S(value); }
        public double? hold { get => N(); set => S(value); }
        public double? sndEvery { get => N(); set => S(value); }
        public double? speed { get => N(); set => S(value); }
        public double? range { get => N(); set => S(value); }
        public double? slow { get => N(); set => S(value); }
        public double? width { get => N(); set => S(value); }
        public double? drift { get => N(); set => S(value); }
        public double? accel { get => N(); set => S(value); }
        public double? fade { get => N(); set => S(value); }
        public double? fadeIn { get => N(); set => S(value); }
        public double? auto { get => N(); set => S(value); }
        public double? n { get => N(); set => S(value); }
        public double? y { get => N(); set => S(value); }
        public double? z { get => N(); set => S(value); }
        public double? tally { get => N(); set => S(value); }
        public int day { get => (int)(N() ?? 0); set => S((double?)value); }

        public bool any { get => B(); set => S(value); }
        public bool rake { get => B(); set => S(value); }
        public bool riding { get => B(); set => S(value); }
        public bool once { get => B(); set => S(value); }
        public bool noTraffic { get => B(); set => S(value); }
        public bool raked { get => B(); set => S(value); }
        public bool binsCurb { get => B(); set => S(value); }
        public bool wrong { get => B(); set => S(value); }
        public bool quiet { get => B(); set => S(value); }
        public bool after { get => B(); set => S(value); }
        public bool child { get => B(); set => S(value); }
        public bool rain { get => B(); set => S(value); }
        public bool noLie { get => B(); set => S(value); }
        public bool restart { get => B(); set => S(value); }
        public bool leaves1 { get => B(); set => S(value); }
        public bool leaves2 { get => B(); set => S(value); }
        public bool abRakeOnGrass { get => B(); set => S(value); }
        public bool silent { get => B(); set => S(value); }
        /// <summary>Come to a halt at the end of the road (vehicles). On unless said otherwise.</summary>
        public bool stop { get => !Has("stop") || B(); set => S(value); }
        public bool riders { get => !Has("riders") || B(); set => S(value); }

        public string tool { get => R<string>(); set => S(value); }
        public string sound { get => R<string>(); set => S(value); }
        public string time { get => R<string>(); set => S(value); }
        public string dream { get => R<string>(); set => S(value); }
        public string label { get => R<string>(); set => S(value); }
        public string col { get => R<string>(); set => S(value); }
        public string hello { get => R<string>(); set => S(value); }
        public string key { get => R<string>(); set => S(value); }
        public string chapter { get => R<string>(); set => S(value); }
        public string chapterSub { get => R<string>(); set => S(value); }
        public string card { get => R<string>(); set => S(value); }
        public string sub { get => R<string>(); set => S(value); }
        public string spawn { get => R<string>(); set => S(value); }
        public string title { get => R<string>(); set => S(value); }
        public string order { get => R<string>(); set => S(value); }
        public string target { get => R<string>(); set => S(value); }
        public string zone { get => R<string>(); set => S(value); }
        public string prompt { get => R<string>(); set => S(value); }
        public string[] items { get => R<string[]>(); set => S(value); }
        public Opt opts { get => R<Opt>(); set => S(value); }
        /// <summary>Where the pull leads for a task. Set to null on purpose: nowhere.</summary>
        public object to { get => R<object>(); set => d["to"] = value ?? Nowhere; }
        public static readonly object Nowhere = new object();

        public Func<Pt> at { get => R<Func<Pt>>(); set => S(value); }
        public Func<Task> during { get => R<Func<Task>>(); set => S(value); }
        public Action<double> progress { get => R<Action<double>>(); set => S(value); }
        public Action<int> onHit { get => R<Action<int>>(); set => S(value); }
        public Action<int> onMiss { get => R<Action<int>>(); set => S(value); }
        public Action<int> onBite { get => R<Action<int>>(); set => S(value); }
        public Action<string, int> onWrong { get => R<Action<string, int>>(); set => S(value); }
        public Func<int, int, string> subFn { get => R<Func<int, int, string>>(); set => S(value); }

        public static Opt merge(params Opt[] all)
        {
            var o = new Opt();
            foreach (var a in all) if (a != null) foreach (var kv in a.d) o.d[kv.Key] = kv.Value;
            return o;
        }
    }
}
