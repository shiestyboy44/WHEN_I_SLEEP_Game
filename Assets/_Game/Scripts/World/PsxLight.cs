using System.Collections.Generic;
using UnityEngine;

namespace WIS
{
    /// <summary>A lamp for the PSX shaders. Can belong to a room (the box), so it doesn't shine through the walls.</summary>
    [ExecuteAlways]
    public class PsxLight : MonoBehaviour
    {
        public static readonly List<PsxLight> All = new List<PsxLight>();

        public Color color = Color.white;
        public float intensity = 1;
        public float range = 6;
        [Tooltip("What it belongs to: night, house, lab, qwik, office, always ...")]
        public string kind = "always";
        public bool lit = true;
        [Range(0, 1)] public float flicker;
        [Tooltip("Keep the light inside this box (world space). Leave the size at zero for no limit.")]
        public Bounds room;

        [System.NonSerialized] public float now = 1;
        float hold;

        void OnEnable() { All.Add(this); }
        void OnDisable() { All.Remove(this); }

        public static void AllOff() { foreach (var l in All) l.lit = false; }
        public bool HasRoom => room.size.x > .01f;

        /// <summary>A tired tube: mostly steady, now and then it drops out for a few frames.</summary>
        public void Flicker(float dt)
        {
            if (flicker <= 0) { now = 1; return; }
            hold -= dt; if (hold > 0) return;
            hold = Random.value < flicker ? Random.Range(.03f, .12f) : Random.Range(.05f, .3f);
            now = Random.value < flicker ? Random.Range(.1f, .45f) : Random.Range(.92f, 1f);
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = color; Gizmos.DrawWireSphere(transform.position, range);
            if (HasRoom) Gizmos.DrawWireCube(room.center, room.size);
        }
    }
}
