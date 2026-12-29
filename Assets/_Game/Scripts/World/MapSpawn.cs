using UnityEngine;
namespace WIS
{
    /// <summary>Where Ray can start on this map. He looks along the blue arrow.</summary>
    public class MapSpawn : MonoBehaviour
    {
        void OnDrawGizmos() { Gizmos.color = Color.green; Gizmos.DrawWireSphere(transform.position + Vector3.up * .9f, .3f); Gizmos.DrawRay(transform.position + Vector3.up * 1.6f, transform.forward); }
    }
}
