using System.Collections.Generic;
using UnityEngine;
namespace WIS
{
    /// <summary>A walkable line through the woods; the pull follows it.</summary>
    public class MapPath : MonoBehaviour
    {
        public List<Vector3> points = new List<Vector3>();
        void OnDrawGizmosSelected() { Gizmos.color = Color.yellow; for (int i = 1; i < points.Count; i++) Gizmos.DrawLine(points[i - 1], points[i]); }
    }
}
