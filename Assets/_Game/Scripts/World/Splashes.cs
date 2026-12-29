using UnityEngine;
namespace WIS
{
    /// <summary>Small rings where the rain lands.</summary>
    public class Splashes : MonoBehaviour
    {
        const int N = 42; readonly Transform[] s = new Transform[N]; readonly float[] life = new float[N];
        void Start() { for (int i = 0; i < N; i++) { var o = new GameObject("Splash", typeof(MeshFilter), typeof(MeshRenderer)); o.transform.SetParent(transform, false); o.GetComponent<MeshFilter>().sharedMesh = Library.I.FlatQuad; o.GetComponent<MeshRenderer>().sharedMaterial = Library.I.Mat("ring"); s[i] = o.transform; life[i] = Random.value; } }
        void Update()
        {
            for (int i = 0; i < N; i++)
            {
                life[i] += (float)G.dt * 3.2f;
                if (life[i] > 1) { life[i] = 0; var p = G.EyePos + new Vector3(Random.Range(-7f, 7f), 0, Random.Range(-7f, 7f)); p.y = G.map != null && G.map.Indoor(p.x, -p.z) ? -9 : .03f; s[i].position = p; }
                s[i].localScale = Vector3.one * (.04f + .2f * life[i]);
            }
        }
    }
}
