using System.Collections.Generic;
namespace WIS
{
    /// <summary>Finds a way round the furniture for the test player: a search over a coarse grid around him.</summary>
    public static class Walker
    {
        const double Cell = .3; static List<(double x, double z)> way = new List<(double, double)>(); static double gx, gz, age; public static void Forget() => way.Clear();
        static bool Free(double x, double z) { var b = G.map.bounds; if (b != null && !b.Has(x, z)) return false; if (Solids.Blocked(x, z, .29)) return false; foreach (var n in G.npcs.Values) if (n.solid && n.id != "_self" && n.p.g.visible && Math.hypot(n.p.g.position.x - x, n.p.g.position.z - z) < n.r + .31) return false; return true; }
        public static Pt Next(double x, double z, double tx, double tz)
        {
            age += G.dt; if (way.Count == 0 || Math.hypot(gx - tx, gz - tz) > .6 || age > 3) { var shut = new List<Solid>(); foreach (var d in G.map.doors.Values) if (d.auto && d.solid != null && !d.solid.off) { d.solid.off = true; shut.Add(d.solid); } way = Find(x, z, tx, tz); foreach (var q in shut) q.off = false; gx = tx; gz = tz; age = 0; }
            while (way.Count > 1 && Math.hypot(way[0].x - x, way[0].z - z) < .35) way.RemoveAt(0); return way.Count > 0 ? new Pt { x = way[0].x, z = way[0].z } : new Pt { x = tx, z = tz };
        }
        static List<(double, double)> Find(double sx, double sz, double tx, double tz)
        {
            var open = new SortedSet<(double f, int id)>(); var at = new List<(int x, int z)>(); var id = new Dictionary<(int, int), int>(); var g = new List<double>(); var from = new List<int>(); var shut = new HashSet<int>();
            int Id(int x, int z) { if (!id.TryGetValue((x, z), out var i)) { i = at.Count; id[(x, z)] = i; at.Add((x, z)); g.Add(1e9); from.Add(-1); } return i; }
            double H(int x, int z) => Math.hypot(sx + x * Cell - tx, sz + z * Cell - tz); int s = Id(0, 0); g[s] = 0; open.Add((H(0, 0), s)); int best = s; double bh = H(0, 0); int n = 0;
            while (open.Count > 0 && n++ < 26000)
            {
                var c = open.Min; open.Remove(c); int i = c.id; if (!shut.Add(i)) continue; var (x, z) = at[i]; double h = H(x, z); if (h < bh) { bh = h; best = i; if (h < .45) break; }
                for (int k = 0; k < 8; k++) { int dx = k < 3 ? 1 : k < 5 ? 0 : -1, dz = k == 0 || k == 3 || k == 5 ? 1 : k == 1 || k == 6 ? 0 : -1; if (!Free(sx + (x + dx) * Cell, sz + (z + dz) * Cell)) continue; if (dx != 0 && dz != 0 && (!Free(sx + (x + dx) * Cell, sz + z * Cell) || !Free(sx + x * Cell, sz + (z + dz) * Cell))) continue; int j = Id(x + dx, z + dz); if (shut.Contains(j)) continue; double ng = g[i] + (dx != 0 && dz != 0 ? 1.414 : 1) * Cell; if (ng < g[j]) { g[j] = ng; from[j] = i; open.Add((ng + H(x + dx, z + dz), j)); } }
            }
            var o = new List<(double, double)>(); for (int i = best; i >= 0; i = from[i]) o.Add((sx + at[i].x * Cell, sz + at[i].z * Cell)); o.Reverse(); if (o.Count > 2) { var q = new List<(double, double)>(); for (int i = 1; i < o.Count; i += 2) q.Add(o[i]); if (bh < .45) q.Add((tx, tz)); return q; } return o;
        }
    }
}
