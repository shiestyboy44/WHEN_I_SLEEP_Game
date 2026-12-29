using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace WIS
{
    /// <summary>A block of pixel letters. Its rect decides where it wraps; everything stays on whole pixels.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public class PixelText : MaskableGraphic
    {
        public enum Align { Left, Center, Right }
        [SerializeField] string _text = ""; public Align align; public int size = 1, spacing = 1, leading = 0; public bool shadow = true, wrap = true;
        [Tooltip("Letters wander off the line, as if someone else wrote it.")] public float scrawl;
        public Color ink = new Color(0, 0, 0, .8f); int _shown = -1; float _strike; List<string> lines; int laidOut = -1;

        public override Texture mainTexture => Library.I ? PixelFont.Atlas : Texture2D.whiteTexture;
        public string text { get => _text; set { value = value ?? ""; if (_text == value) return; _text = value; lines = null; SetVerticesDirty(); } }
        /// <summary>How many letters are visible; -1 for all.</summary>
        public int shown { get => _shown; set { if (_shown != value) { _shown = value; SetVerticesDirty(); } } }
        /// <summary>A line through the text, 0 to 1.</summary>
        public float strike { get => _strike; set { if (_strike != value) { _strike = value; SetVerticesDirty(); } } }
        List<string> Lines { get { int w = wrap ? Mathf.RoundToInt(rectTransform.rect.width) / Mathf.Max(1, size) : 0; if (lines == null || laidOut != w) { lines = PixelFont.Wrap(_text, w); laidOut = w; } return lines; } }
        public int Height => Lines.Count * (PixelFont.Line + leading) * size;
        public int Widest { get { int w = 0; foreach (var l in Lines) w = Mathf.Max(w, LineW(l)); return w * size; } }
        int LineW(string l) => PixelFont.Width(l) + Mathf.Max(0, l.Length - 1) * (spacing - 1);

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); if (string.IsNullOrEmpty(_text)) return; var r = rectTransform.rect; float y = Mathf.Round(r.yMax); int n = 0; var L = Lines;
            foreach (var l in L)
            {
                int w = LineW(l) * size; float x = align == Align.Left ? r.xMin : align == Align.Right ? r.xMax - w : r.center.x - w / 2f; x = Mathf.Round(x); float x0 = x;
                foreach (var c in l)
                {
                    if (_shown >= 0 && n >= _shown) break;
                    var g = PixelFont.Get(c); float dx = 0, dy = 0; if (scrawl > 0) { int h = (n * 7919 + c * 31) % 97; dx = 0; dy = Mathf.Round((h / 48f - 1) * scrawl); }
                    if (c != ' ') { if (shadow) Quad(vh, x + dx + size, y + dy - size, g, ink); Quad(vh, x + dx, y + dy, g, color); }
                    x += (g.w + spacing) * size; n++;
                }
                if (_strike > 0) { float ly = y - 4 * size; Box(vh, x0 - 1, ly - size, x0 + (w + 2) * _strike, ly, color); }
                n++; y -= (PixelFont.Line + leading) * size;
            }
        }
        void Quad(VertexHelper vh, float x, float y, PixelFont.Glyph g, Color c)
        {
            int i = vh.currentVertCount; float w = g.w * size, h = PixelFont.Rows * size; Color32 k = c; k.a = (byte)(k.a * color.a);
            vh.AddVert(new Vector3(x, y - h), k, new Vector2(g.uv.xMin, g.uv.yMin)); vh.AddVert(new Vector3(x, y), k, new Vector2(g.uv.xMin, g.uv.yMax)); vh.AddVert(new Vector3(x + w, y), k, new Vector2(g.uv.xMax, g.uv.yMax)); vh.AddVert(new Vector3(x + w, y - h), k, new Vector2(g.uv.xMax, g.uv.yMin));
            vh.AddTriangle(i, i + 1, i + 2); vh.AddTriangle(i, i + 2, i + 3);
        }
        void Box(VertexHelper vh, float x0, float y0, float x1, float y1, Color c)
        {
            int i = vh.currentVertCount; var u = PixelFont.Solid; vh.AddVert(new Vector3(x0, y0), c, u); vh.AddVert(new Vector3(x0, y1), c, u); vh.AddVert(new Vector3(x1, y1), c, u); vh.AddVert(new Vector3(x1, y0), c, u); vh.AddTriangle(i, i + 1, i + 2); vh.AddTriangle(i, i + 2, i + 3);
        }
    }
}
