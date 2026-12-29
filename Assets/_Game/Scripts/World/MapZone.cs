using UnityEngine;
namespace WIS
{
    /// <summary>A named rectangle on the floor plan (a room, a yard, a stretch of road).</summary>
    public class MapZone : MonoBehaviour
    {
        public Vector2 size = Vector2.one;
        void OnDrawGizmosSelected() { Gizmos.color = new Color(.3f, .8f, 1f, .6f); Gizmos.DrawWireCube(transform.position + Vector3.up, new Vector3(size.x, 2, size.y)); }
    }
}
