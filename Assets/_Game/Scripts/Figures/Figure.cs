using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace WIS
{
    /// <summary>
    /// A person: one skinned mesh, a set of keyframed clips and three painted faces. The skeleton is posed fifteen times
    /// a second and held in between, which is what makes it look like a disc from 1997.
    /// </summary>
    public class Figure : Body
    {
        const float Step = 1 / 15f;
        public string cast;
        PlayableGraph graph; AnimationMixerPlayable mix;
        AnimationClipPlayable a, b; string clip = ""; float blend = 1, hold, rate = 1;
        Transform hips, neck, head, handR, handL; Vector3 hipsRest; Quaternion neckRest, headRest;
        float legs = 1, yaw, pitch;
        Material mat; Texture face, blinkTex, talkTex; float blinkAt, talkT; bool struggling; double struggleT;
        SkinnedMeshRenderer skin; Transform shadow; GameObject tool; string toolName;
        public Transform HandR => handR;

        public void Build(string castName)
        {
            cast = castName;
            var lib = Library.I; var c = lib.Cast(castName);
            var model = Instantiate(c.model, transform, false); model.name = "Model";
            skin = model.GetComponentInChildren<SkinnedMeshRenderer>();
            face = c.face; blinkTex = c.blink ? c.blink : face; talkTex = c.talk ? c.talk : face;
            mat = new Material(lib.figure) { mainTexture = face }; skin.sharedMaterial = mat;
            skin.updateWhenOffscreen = true; skin.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            foreach (var t in model.GetComponentsInChildren<Transform>())
                switch (t.name) { case "Hips": hips = t; break; case "Neck": neck = t; break; case "Head": head = t; break; case "Hand.R": case "Hand_R": handR = t; break; case "Hand.L": case "Hand_L": handL = t; break; }
            hipsRest = hips.localPosition; neckRest = neck.localRotation; headRest = head.localRotation;
            legs = transform.InverseTransformPoint(hips.position).y / lib.hips;
            var an = model.GetComponent<Animator>(); if (!an) an = model.AddComponent<Animator>();
            an.applyRootMotion = false; an.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            graph = PlayableGraph.Create(castName); graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            mix = AnimationMixerPlayable.Create(graph, 2); AnimationPlayableOutput.Create(graph, "pose", an).SetSourcePlayable(mix);
            blinkAt = Random.Range(1f, 5f); hold = Random.value * Step;
            var sh = new GameObject("Shadow", typeof(MeshFilter), typeof(MeshRenderer)); shadow = sh.transform; shadow.SetParent(transform, false); shadow.localPosition = new Vector3(0, .015f, 0); shadow.localScale = new Vector3(.95f, 1, .75f);
            sh.GetComponent<MeshFilter>().sharedMesh = lib.FlatQuad; sh.GetComponent<MeshRenderer>().sharedMaterial = lib.shadow;
        }
        void OnDestroy() { if (graph.IsValid()) graph.Destroy(); if (mat) Destroy(mat); }

        /// <summary>Put something in the right hand.</summary>
        public void Hold(string prop)
        {
            if (toolName == prop) return; toolName = prop;
            if (tool) Destroy(tool); if (prop == null) return;
            var p = Library.I.Prop(prop); if (!p || !handR) return;
            tool = Instantiate(p, handR, false); tool.transform.localPosition = Vector3.zero;
        }

        /// <summary>Two people pulling at each other: only ever seen for a second, from far too close.</summary>
        public void struggle(double t) { struggling = true; struggleT = t; }

        public void Play(string name, float speed = 1)
        {
            rate = speed;
            if (clip == name) return;
            var c = Library.I.Clip(name); if (!c) { Debug.LogWarning("no clip " + name); return; }
            bool first = clip == ""; clip = name;
            if (a.IsValid()) { mix.DisconnectInput(0); a.Destroy(); }
            if (b.IsValid()) { mix.DisconnectInput(1); a = b; mix.ConnectInput(0, a, 0); }
            b = AnimationClipPlayable.Create(graph, c); if (c.isLooping) b.SetTime(Random.value * c.length);
            mix.ConnectInput(1, b, 0); blend = first ? 1 : 0; Weights();
            if (first) Pose(0);
        }
        void Weights() { float k = blend * blend * (3 - 2 * blend); mix.SetInputWeight(0, a.IsValid() ? 1 - k : 0); mix.SetInputWeight(1, a.IsValid() ? k : 1); }

        void Pose(float dt)
        {
            hips.localPosition = hipsRest; neck.localRotation = neckRest; head.localRotation = headRest;
            blend = Mathf.Min(1, blend + dt / .28f); Weights();
            graph.Evaluate(dt);
            // the clips are made for one pair of legs: lower or raise the hips to suit these
            var d = hips.localPosition - Library.I.hipsRest; hips.localPosition = hipsRest + d * legs;
            if (Mathf.Abs(yaw) > .5f || Mathf.Abs(pitch) > .5f)
            {
                var up = transform.up; var right = transform.right;
                neck.rotation = Quaternion.AngleAxis(yaw * .4f, up) * neck.rotation;
                head.rotation = Quaternion.AngleAxis(yaw * .6f, up) * Quaternion.AngleAxis(-pitch, Quaternion.AngleAxis(yaw, up) * right) * head.rotation;
            }
        }

        public override void Tick(Npc n, float dt)
        {
            bool talking = G.talker == n.id && G.dlg.typing;
            // the head follows you, if this is somebody who looks
            float wy = 0, wp = 0;
            if (n.headTrack && !struggling)
            {
                var to = G.EyePos - head.position; var l = transform.InverseTransformDirection(to);
                wy = Mathf.Clamp(Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg, -68, 68); wp = Mathf.Clamp(Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg, -24, 30);
            }
            float k = 1 - Mathf.Exp(-dt * 4); yaw += (wy - yaw) * k; pitch += (wp - pitch) * k;
            // painted faces: blink, and flap the mouth while the letters come
            blinkAt -= dt; if (blinkAt < -.12f) blinkAt = Random.Range(1.6f, 6f);
            talkT += dt;
            var f = n.unblinking ? face : blinkAt < 0 ? blinkTex : face; if (talking && (int)(talkT * 9) % 2 == 0) f = talkTex;
            if (mat.mainTexture != f) mat.mainTexture = f;
            mat.SetFloat("_Sky", G.map != null ? (float)G.map.SkyAt(transform.position) : 1);

            Play(n.ClipNow(talking, out var speed), speed);
            Hold(n.toolNow);
            hold += dt * rate; if (hold < Step) return;
            float s = Mathf.Floor(hold / Step) * Step; hold -= s; Pose(s);
            if (struggling)
            {
                foreach (var (h, i) in new[] { (handL, 0), (handR, 1) })
                {
                    var up = h.parent.parent; up.rotation = Quaternion.AngleAxis(Mathf.Sin((float)struggleT * (1 + .2f * i) + i) * 28 - 70, transform.right) * up.rotation;
                }
                struggling = false;
            }
        }
    }
}
