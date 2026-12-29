using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>A box you can't walk through, seen from above (map space). May be turned.</summary>
    public class Solid
    {
        public double cx, cz, hx, hz, ca = 1, sa, y0, y1 = 2.4;
        public bool off;
        public string tag = "";
        public double reach => hx + hz;
        /// <summary>Move it to a new rectangle.</summary>
        public void box(double x0, double z0, double x1, double z1) { cx = (x0 + x1) / 2; cz = (z0 + z1) / 2; hx = Math.abs(x1 - x0) / 2; hz = Math.abs(z1 - z0) / 2; ca = 1; sa = 0; }
        public bool Low => y1 < 1.15;
    }

    /// <summary>What blocks the way and the view. No physics engine: a circle against boxes, like the old consoles did it.</summary>
    public static class Solids
    {
        const double Cell = 8;
        static readonly Dictionary<long, List<Solid>> grid = new Dictionary<long, List<Solid>>();
        static readonly List<Solid> moving = new List<Solid>();
        public static readonly List<Solid> All = new List<Solid>();
        static readonly HashSet<Solid> seen = new HashSet<Solid>();

        public static void Clear() { grid.Clear(); moving.Clear(); All.Clear(); }
        static long Key(int x, int z) => ((long)x << 32) ^ (uint)z;

        public static Solid Add(Solid s, bool moves = false)
        {
            All.Add(s);
            if (moves) { moving.Add(s); return s; }
            double ex = Math.abs(s.ca) * s.hx + Math.abs(s.sa) * s.hz, ez = Math.abs(s.sa) * s.hx + Math.abs(s.ca) * s.hz;
            for (int x = Math.floor((s.cx - ex) / Cell); x <= Math.floor((s.cx + ex) / Cell); x++)
                for (int z = Math.floor((s.cz - ez) / Cell); z <= Math.floor((s.cz + ez) / Cell); z++)
                {
                    if (!grid.TryGetValue(Key(x, z), out var l)) grid[Key(x, z)] = l = new List<Solid>();
                    l.Add(s);
                }
            return s;
        }
        public static Solid FromCollider(BoxCollider b)
        {
            var t = b.transform; var c = t.TransformPoint(b.center); var k = t.lossyScale; var f = t.right;
            // map space mirrors z, so the turn mirrors with it
            return new Solid
            {
                cx = c.x, cz = -c.z, hx = Mathf.Abs(b.size.x * k.x) / 2, hz = Mathf.Abs(b.size.z * k.z) / 2, ca = f.x, sa = -f.z,
                y0 = c.y - Mathf.Abs(b.size.y * k.y) / 2, y1 = c.y + Mathf.Abs(b.size.y * k.y) / 2, tag = b.name
            };
        }

        static void Push(Solid s, ref double x, ref double z, double r)
        {
            if (s.off || s.y1 < .28 || s.y0 > 1.7) return;
            double dx = x - s.cx, dz = z - s.cz, u = dx * s.ca + dz * s.sa, v = -dx * s.sa + dz * s.ca;
            if (Math.abs(u) > s.hx + r || Math.abs(v) > s.hz + r) return;
            double qu = Math.clamp(u, -s.hx, s.hx), qv = Math.clamp(v, -s.hz, s.hz), eu = u - qu, ev = v - qv, d2 = eu * eu + ev * ev;
            if (d2 >= r * r) return;
            if (d2 > 1e-9) { double d = Math.sqrt(d2); u = qu + eu / d * r; v = qv + ev / d * r; }
            else if (s.hx - Math.abs(u) < s.hz - Math.abs(v)) u = u < 0 ? -s.hx - r : s.hx + r;
            else v = v < 0 ? -s.hz - r : s.hz + r;
            x = s.cx + u * s.ca - v * s.sa; z = s.cz + u * s.sa + v * s.ca;
        }

        /// <summary>Slide a circle out of everything it touches.</summary>
        public static void Slide(ref double x, ref double z, double r)
        {
            for (int it = 0; it < 3; it++)
            {
                double ox = x, oz = z;
                for (int gx = Math.floor((x - r) / Cell); gx <= Math.floor((x + r) / Cell); gx++)
                    for (int gz = Math.floor((z - r) / Cell); gz <= Math.floor((z + r) / Cell); gz++)
                        if (grid.TryGetValue(Key(gx, gz), out var l)) for (int i = 0; i < l.Count; i++) Push(l[i], ref x, ref z, r);
                for (int i = 0; i < moving.Count; i++) Push(moving[i], ref x, ref z, r);
                if (Math.abs(ox - x) + Math.abs(oz - z) < 1e-6) break;
            }
        }
        public static bool Blocked(double x, double z, double r) { double a = x, b = z; Slide(ref a, ref b, r); return Math.hypot(a - x, b - z) > .02; }

        static bool Cuts(Solid s, double ax, double az, double bx, double bz)
        {
            if (s.off || s.Low) return false;
            double px = (ax - s.cx) * s.ca + (az - s.cz) * s.sa, pz = -(ax - s.cx) * s.sa + (az - s.cz) * s.ca;
            double qx = (bx - s.cx) * s.ca + (bz - s.cz) * s.sa, qz = -(bx - s.cx) * s.sa + (bz - s.cz) * s.ca;
            double t0 = 0, t1 = 1;
            return Clip(px, qx - px, s.hx, ref t0, ref t1) && Clip(pz, qz - pz, s.hz, ref t0, ref t1) && t0 <= t1;
        }
        static bool Clip(double p, double d, double h, ref double t0, ref double t1)
        {
            if (Math.abs(d) < 1e-9) return Math.abs(p) <= h;
            double a = (-h - p) / d, b = (h - p) / d; if (a > b) (a, b) = (b, a);
            t0 = Math.max(t0, a); t1 = Math.min(t1, b); return t0 <= t1;
        }
        /// <summary>Can you see from here to there, over the furniture but not through walls?</summary>
        public static bool Clear(double ax, double az, double bx, double bz)
        {
            seen.Clear();
            double len = Math.hypot(bx - ax, bz - az); int n = Math.max(1, Math.floor(len / (Cell * .5)) + 1);
            for (int i = 0; i <= n; i++)
            {
                double x = ax + (bx - ax) * i / n, z = az + (bz - az) * i / n;
                for (int k = 0; k < 9; k++)
                {
                    int gx = Math.floor(x / Cell) + k % 3 - 1, gz = Math.floor(z / Cell) + k / 3 - 1;
                    if (!grid.TryGetValue(Key(gx, gz), out var l)) continue;
                    foreach (var s in l) if (seen.Add(s) && Cuts(s, ax, az, bx, bz)) return false;
                }
            }
            foreach (var s in moving) if (Cuts(s, ax, az, bx, bz)) return false;
            return true;
        }
    }
}
