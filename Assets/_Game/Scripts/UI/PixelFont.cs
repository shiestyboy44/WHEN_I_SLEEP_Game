using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>The game's own letters: drawn by hand on a small grid (Resources/font.txt), every letter as wide as it needs to be.</summary>
    public static class PixelFont
    {
        public class Glyph { public int w; public int[] rows; public Rect uv; }
        public const int Rows = 10, Base = 7, Line = 11;
        static readonly Dictionary<char, Glyph> g = new Dictionary<char, Glyph>(); static Texture2D atlas;
        public static Texture2D Atlas { get { if (!atlas) Build(); return atlas; } }
        const int Size = 256;

        static void Build()
        {
            g.Clear(); var lines = Library.I.font.text.Replace("\r", "").Split('\n'); int i = 0;
            while (i < lines.Length)
            {
                var h = lines[i++]; if (!h.StartsWith("=") || h.Length < 2) continue; char c = h[1]; var rows = new List<string>();
                while (i < lines.Length && !lines[i].StartsWith("=")) { if (lines[i].Length > 0) rows.Add(lines[i]); i++; }
                int w = 0; foreach (var r in rows) w = Mathf.Max(w, r.Length); var gl = new Glyph { w = w, rows = new int[Rows] };
                for (int y = 0; y < Rows && y < rows.Count; y++) for (int x = 0; x < rows[y].Length; x++) if (rows[y][x] == '#') gl.rows[y] |= 1 << x;
                g[c] = gl;
            }
            g[' '] = new Glyph { w = 3, rows = new int[Rows] };
            atlas = new Texture2D(Size, Size, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = "Pixel font" }; var px = new Color32[Size * Size];
            for (int k = 0; k < px.Length; k++) px[k] = new Color32(255, 255, 255, 0);
            for (int y = Size - 4; y < Size; y++) for (int x = 0; x < 4; x++) px[y * Size + x] = Color.white; // a solid patch for boxes and bars
            int cx = 1, cy = 1;
            foreach (var gl in g.Values)
            {
                if (cx + gl.w + 2 > Size) { cx = 1; cy += Rows + 2; }
                for (int y = 0; y < Rows; y++) for (int x = 0; x < gl.w; x++) if ((gl.rows[y] >> x & 1) != 0) px[(cy + Rows - 1 - y) * Size + cx + x] = Color.white;
                gl.uv = new Rect(cx / (float)Size, cy / (float)Size, gl.w / (float)Size, Rows / (float)Size); cx += gl.w + 2;
            }
            atlas.SetPixels32(px); atlas.Apply();
        }
        public static readonly Vector2 Solid = new Vector2(2f / Size, (Size - 2f) / Size);
        public static Glyph Get(char c) { if (!atlas) Build(); if (g.TryGetValue(c, out var v)) return v; if (c == '\u00a0') return g[' ']; return g.TryGetValue(char.ToUpperInvariant(c), out v) ? v : g['?']; }
        public static int Width(string s) { int w = 0; foreach (var c in s) w += Get(c).w + 1; return Mathf.Max(0, w - 1); }

        /// <summary>Break a text into lines that fit.</summary>
        public static List<string> Wrap(string s, int max)
        {
            var o = new List<string>();
            foreach (var para in (s ?? "").Split('\n'))
            {
                var line = ""; foreach (var word in para.Split(' ')) { var n = line == "" ? word : line + " " + word; if (max > 0 && line != "" && Width(n) > max) { o.Add(line); line = word; } else line = n; }
                o.Add(line);
            }
            return o;
        }
        /// <summary>Words painted on a small picture, for screens inside the game ("|" starts a new line).</summary>
        public static Texture2D Render(string s, int w, int h, Color ink, Color paper)
        {
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; var px = new Color[w * h]; for (int i = 0; i < px.Length; i++) px[i] = paper;
            var l = s.Split('|'); int y0 = h / 2 + l.Length * Line / 2 - 2;
            for (int k = 0; k < l.Length; k++) { int x = (w - Width(l[k])) / 2; foreach (var c in l[k]) { var gl = Get(c); for (int y = 0; y < Rows; y++) for (int i = 0; i < gl.w; i++) if ((gl.rows[y] >> i & 1) != 0) { int X = x + i, Y = y0 - k * Line - y; if (X >= 0 && X < w && Y >= 0 && Y < h) px[Y * w + X] = ink; } x += gl.w + 1; } }
            t.SetPixels(px); t.Apply(); return t;
        }
    }
}
