using UnityEngine;
namespace WIS
{
    /// <summary>A spot you can use something from. Its object name is the name the story knows it by.</summary>
    public class MapAnchor : MonoBehaviour
    {
        public float reach = 1.5f;
        void OnDrawGizmos() { Gizmos.color = new Color(1, .7f, .3f); Gizmos.DrawSphere(transform.position, .06f); }
        void OnDrawGizmosSelected() { Gizmos.color = new Color(1, .7f, .3f, .5f); Gizmos.DrawWireSphere(transform.position, reach); }
    }
}
