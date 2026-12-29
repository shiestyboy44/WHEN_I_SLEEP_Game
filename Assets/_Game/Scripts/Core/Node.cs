using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>Something in the world, moved and turned in map space.</summary>
    public class Node
    {
        public readonly Transform t;
        public readonly Vec position, rotation, scale;
        /// <summary>What it blocks, if anything.</summary>
        public Solid col;
        readonly Quaternion basis;
        bool _visible = true;
        double _opacity = 1;

        /// <summary>Pulls the whole thing towards one colour, for food that has gone wrong.</summary>
        public void Tint(string hex)
        {
            var c = Color.Lerp(Color.white, Space.Hex(hex), .8f);
            foreach (var r in t.GetComponentsInChildren<Renderer>()) { var b = new MaterialPropertyBlock(); r.GetPropertyBlock(b); b.SetColor("_Color", c); r.SetPropertyBlock(b); }
        }

        public Node(Transform t, bool figure = false)
        {
            this.t = t;
            basis = figure ? Quaternion.Euler(0, 180, 0) : Quaternion.identity;
            var p = t.localPosition; position = new Vec(p.x, p.y, -p.z);
            double ry = 0;
            if (!figure) ry = -t.localEulerAngles.y * Mathf.Deg2Rad;
            rotation = new Vec(0, ry, 0);
            scale = new Vec(t.localScale.x, t.localScale.y, t.localScale.z);
            _visible = t.gameObject.activeSelf;
            position.changed = () => { if (t) t.localPosition = Space.U(position); };
            rotation.changed = () => { if (t) t.localRotation = Space.Q(rotation.x, rotation.y, rotation.z) * basis; };
            scale.changed = () => { if (t) t.localScale = new Vector3((float)scale.x, (float)scale.y, (float)scale.z); };
        }

        public bool visible
        {
            get => _visible;
            set { _visible = value; if (t) t.gameObject.SetActive(value); }
        }
        public void setScale(double k) => scale.set(k, k, k);

        /// <summary>Fades something flat, like a wet footprint.</summary>
        public double opacity
        {
            get => _opacity;
            set
            {
                _opacity = value; if (!t) return;
                foreach (var r in t.GetComponentsInChildren<Renderer>()) foreach (var m in r.materials) m.SetFloat("_Alpha", (float)value);
            }
        }
        /// <summary>Paints it another colour.</summary>
        public Node tint(Color c, string onlyMaterial = null)
        {
            foreach (var r in t.GetComponentsInChildren<Renderer>(true))
                foreach (var m in r.materials) if (onlyMaterial == null || m.name.StartsWith(onlyMaterial)) m.SetColor("_Color", c);
            return this;
        }
        public Node part(string name)
        {
            foreach (var c in t.GetComponentsInChildren<Transform>(true)) if (c.name == name) return new Node(c);
            return null;
        }
        public Vec toWorld(double x, double y, double z) => Space.M(t.TransformPoint(Space.U(x, y, z)));
        public Vec world => Space.M(t.position);
        public void remove() { if (t) UnityEngine.Object.Destroy(t.gameObject); }
        public static implicit operator bool(Node n) => n != null && n.t;
    }
}
