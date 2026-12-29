using UnityEngine;
using UnityEngine.UI;
namespace WIS
{
    /// <summary>A flat rectangle, with a thin edge if you want one.</summary>
    [RequireComponent(typeof(CanvasRenderer))]
    public class PixelBox : MaskableGraphic
    {
        public Color edge = Color.clear; public int thick = 1; [Range(0, 1)] public float fill = 1; public Texture picture;
        public override Texture mainTexture => picture ? picture : Texture2D.whiteTexture;
        public void Fill(float k) { k = Mathf.Clamp01(k); if (Mathf.Abs(k - fill) > .001f) { fill = k; SetVerticesDirty(); } }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; float x1 = Mathf.Round(r.xMin + r.width * fill); if (x1 > r.xMin) Quad(vh, r.xMin, r.yMin, x1, r.yMax, color); if (edge.a <= 0) return;
            Quad(vh, r.xMin, r.yMax - thick, r.xMax, r.yMax, edge); Quad(vh, r.xMin, r.yMin, r.xMax, r.yMin + thick, edge); Quad(vh, r.xMin, r.yMin, r.xMin + thick, r.yMax, edge); Quad(vh, r.xMax - thick, r.yMin, r.xMax, r.yMax, edge);
        }
        static void Quad(VertexHelper vh, float a, float b, float c, float d, Color k) { int i = vh.currentVertCount; vh.AddVert(new Vector3(a, b), k, new Vector2(0, 0)); vh.AddVert(new Vector3(a, d), k, new Vector2(0, 1)); vh.AddVert(new Vector3(c, d), k, new Vector2(1, 1)); vh.AddVert(new Vector3(c, b), k, new Vector2(1, 0)); vh.AddTriangle(i, i + 1, i + 2); vh.AddTriangle(i, i + 2, i + 3); }
    }
}
