using UnityEngine;
namespace WIS
{
    /// <summary>Settings of a whole map.</summary>
    public class MapInfo : MonoBehaviour
    {
        public string mapName;
        [Tooltip("The player can't leave this rectangle (min and max corner, seen from above).")]
        public Vector2 boundsMin = new Vector2(-1000, -1000), boundsMax = new Vector2(1000, 1000);
        void OnDrawGizmosSelected() { Gizmos.color = Color.red; var c = (boundsMin + boundsMax) / 2; var s = boundsMax - boundsMin; Gizmos.DrawWireCube(new Vector3(c.x, 1, c.y), new Vector3(s.x, 2, s.y)); }
    }
}
