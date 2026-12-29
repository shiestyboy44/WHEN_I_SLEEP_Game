using UnityEngine;

namespace WIS
{
    /// <summary>A hinged door. Ordinary ones swing open when somebody walks up and close behind them.</summary>
    public class Door : MonoBehaviour
    {
        public float width = .9f;
        [Tooltip("Which way it opens: 1 or -1.")] public float swing = 1;
        [Tooltip("Opens by itself when someone comes close.")] public bool auto = true;
        [Tooltip("Slides sideways instead of swinging (the cell door).")] public bool slides;

        [System.NonSerialized] public Solid solid;
        [System.NonSerialized] public bool open;
        Quaternion shut; Vector3 at; float k, v, quiet;

        void Awake() { shut = transform.localRotation; at = transform.localPosition; }
        public Vector3 Middle => transform.parent ? transform.parent.TransformPoint(at + shut * Vector3.right * width * .5f) : at + shut * Vector3.right * width * .5f;

        public void Snap(bool o) { open = o; k = o ? 1 : 0; v = 0; Pose(); }

        public void Tick(float dt)
        {
            quiet -= dt;
            if (auto && !slides)
            {
                var m = Middle; bool near = Close(m, G.P3, 1.25f);
                if (!near) foreach (var n in G.npcs.Values) if (n.walking && Close(m, n.body.transform.position, 1.1f)) { near = true; break; }
                bool still = open && (Close(m, G.P3, 1.9f));
                bool want = near || still;
                if (want != open)
                {
                    open = want;
                    if (quiet < 0 && Vector3.Distance(m, G.P3) < 12) { A.At(open ? "door_open" : "door_close", m, .5); quiet = .4f; }
                }
            }
            float to = open ? 1 : 0;
            if (Mathf.Abs(k - to) > .001f || Mathf.Abs(v) > .001f)
            {
                // a heavy leaf: it speeds up, then settles
                v += ((to - k) * 42 - v * 9.5f) * dt; k = Mathf.Clamp(k + v * dt, -.02f, 1.04f); Pose();
            }
            if (solid != null && auto) solid.off = k > .35f;
        }
        static bool Close(Vector3 a, Vector3 b, float r) { a.y = b.y = 0; return (a - b).sqrMagnitude < r * r; }
        void Pose()
        {
            if (slides) transform.localPosition = at + shut * Vector3.left * (1.25f * k);
            else transform.localRotation = shut * Quaternion.Euler(0, -swing * 91 * k, 0);
        }
    }
}
