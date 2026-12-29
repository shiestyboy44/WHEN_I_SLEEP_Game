using UnityEngine;
namespace WIS
{
    /// <summary>What you see of a character. People and the dog move differently, so each has its own.</summary>
    public abstract class Body : MonoBehaviour
    {
        /// <summary>Its place in the world, in map space.</summary>
        public Node g;
        public abstract void Tick(Npc n, float dt);
    }
}
