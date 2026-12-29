using UnityEngine;
namespace WIS
{
    /// <summary>Rusty. Six moving parts and a lot of tail.</summary>
    public class Dog : Body
    {
        Node head, jaw, tail, fl, fr, bl, br; double t, hold; Transform model; float lie;
        public void Build()
        {
            var m = Instantiate(Library.I.Prop("dog"), transform, false); model = m.transform; model.localRotation = Quaternion.Euler(0, 180, 0);
            var n = new Node(model); head = n.part("head"); jaw = n.part("jaw"); tail = n.part("tail"); fl = n.part("leg_fl"); fr = n.part("leg_fr"); bl = n.part("leg_bl"); br = n.part("leg_br");
        }
        public override void Tick(Npc n, float dt)
        {
            t += dt; hold += dt; if (hold < 1 / 15.0) return; hold = 0;
            bool go = n.walking; double w = Math.sin(t * 11) * .55 * (go ? 1 : 0);
            fl.rotation.set(w, 0, 0); br.rotation.set(w, 0, 0); fr.rotation.set(-w, 0, 0); bl.rotation.set(-w, 0, 0);
            bool still = n.anim == "still";
            tail.rotation.set(0, Math.sin(t * (go ? 13 : 5)) * (still ? 0 : go ? .5 : .22), 0);
            double yaw = 0, pit = 0;
            if (n.headTrack) { var l = transform.InverseTransformPoint(G.EyePos); yaw = -Math.clamp(Mathf.Atan2(l.x, l.z), -1, 1); pit = .25; }
            else if (!still && !go) { yaw = Math.sin(t * .4) * .25; }
            head.rotation.set(-pit + (go ? Math.sin(t * 11) * .05 : Math.sin(t * 2.4) * .02), yaw, 0);
            jaw.rotation.set(go || Math.sin(t * .23) > .2 ? .16 + Math.sin(t * 17) * .05 : 0, 0, 0);
            lie = Mathf.MoveTowards(lie, n.anim == "lie" ? 1 : 0, .08f); model.localPosition = new Vector3(0, -.2f * lie, 0);
        }
    }
}
