using UnityEngine;
namespace WIS
{
    /// <summary>A part of the map that can move, light up or disappear.</summary>
    public class MapPart : MonoBehaviour
    {
        public string kind = "";
        [Tooltip("For house windows: whose house.")] public string house = "";
        public bool startHidden;
        [Tooltip("What it blocks while it is there (width, height, depth). Zero: nothing.")] public Vector3 blocks;
    }
}
