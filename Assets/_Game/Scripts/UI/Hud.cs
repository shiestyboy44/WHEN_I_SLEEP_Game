using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace WIS
{
    /// <summary>Everything written on the picture while you play: the list, the prompt, the talk, the whispers.</summary>
    public class Hud : MonoBehaviour
    {
        static Hud I; public static RectTransform Root { get; private set; } static readonly Color Paper = Space.Hex("#d8d2c0"), Dim = Space.Hex("#8c8878"), Amber = Space.Hex("#e8b060"), Red = Space.Hex("#d8342c"), Black = new Color(0, 0, 0, .72f);
        PixelText day, pockets, prompt, name_, talk, next, whisper, card, cardSub, meterL, pickT, pickS, eyeL; PixelBox dot, bar, barBack, box, meterBox, meterBar, pickBox, eye, eyeBack; readonly List<PixelText> list = new List<PixelText>(), choice = new List<PixelText>(), picks = new List<PixelText>(); readonly List<PixelBox> pips = new List<PixelBox>(); GameObject game;
        static string pText; static double pK; static bool pBar; double meterGone; float lastTalkY;

        public static Hud Make()
        {
            var o = new GameObject("Hud", typeof(Canvas)); DontDestroyOnLoad(o); o.layer = Rig.UiLayer; var c = o.GetComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceCamera; c.worldCamera = Rig.I.ui; c.planeDistance = 5; c.additionalShaderChannels = AdditionalCanvasShaderChannels.None; Root = (RectTransform)o.transform; I = o.AddComponent<Hud>(); I.Build(); return I;
        }
        public static PixelText Text(Transform p, Color c, PixelText.Align a = PixelText.Align.Left, int size = 1) { var o = new GameObject("Text", typeof(RectTransform)); o.layer = Rig.UiLayer; o.transform.SetParent(p, false); var t = o.AddComponent<PixelText>(); t.material = Library.I.ui; t.color = c; t.align = a; t.size = size; t.raycastTarget = false; Pin(t.rectTransform); return t; }
        public static PixelBox Box(Transform p, Color c, Color edge = default) { var o = new GameObject("Box", typeof(RectTransform)); o.layer = Rig.UiLayer; o.transform.SetParent(p, false); var b = o.AddComponent<PixelBox>(); b.material = Library.I.ui; b.color = c; b.edge = edge; b.raycastTarget = false; Pin(b.rectTransform); return b; }
        public static RectTransform Group(string n, Transform p) { var o = new GameObject(n, typeof(RectTransform)); o.layer = Rig.UiLayer; o.transform.SetParent(p, false); var r = (RectTransform)o.transform; r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; return r; }
        static void Pin(RectTransform r) { r.anchorMin = r.anchorMax = r.pivot = new Vector2(0, 1); r.sizeDelta = Vector2.zero; }
        /// <summary>Position from the top left, in whole pixels.</summary>
        public static void At(Graphic g, float x, float y, float w, float h) { var r = g.rectTransform; var p = new Vector2(Mathf.Round(x), -Mathf.Round(y)); var s = new Vector2(Mathf.Round(w), Mathf.Round(h)); if (r.anchoredPosition != p) r.anchoredPosition = p; if (r.sizeDelta != s) { r.sizeDelta = s; g.SetVerticesDirty(); } }
        static void Show(Graphic g, bool on) { if (g.enabled != on) g.enabled = on; } static void Alpha(Graphic g, float a) { var c = g.color; a = Mathf.Round(a * 16) / 16; if (Mathf.Abs(c.a - a) > .01f) { c.a = a; g.color = c; } }

        void Build()
        {
            var g = Group("Game", Root); game = g.gameObject; day = Text(g, Dim); pockets = Text(g, Dim); dot = Box(g, new Color(.9f, .87f, .78f, .5f)); prompt = Text(g, Paper, PixelText.Align.Center); barBack = Box(g, Black, new Color(.55f, .53f, .47f, .8f)); bar = Box(g, Amber);
            meterBox = Box(g, Black, new Color(.55f, .53f, .47f, .8f)); meterBar = Box(g, Amber); meterL = Text(g, Paper, PixelText.Align.Center); eyeBack = Box(g, Black, Dim); eye = Box(g, Red); eyeL = Text(g, Red, PixelText.Align.Center); eyeL.text = "they see you";
            box = Box(g, Black, new Color(.42f, .40f, .36f, .9f)); name_ = Text(g, Amber); talk = Text(g, Paper); talk.leading = 1; next = Text(g, Amber); next.text = "▾"; pickBox = Box(g, new Color(0, 0, 0, .84f), Dim); pickT = Text(g, Paper, PixelText.Align.Center); pickS = Text(g, Dim, PixelText.Align.Center);
            whisper = Text(g, Space.Hex("#c4b8a4"), PixelText.Align.Center); whisper.scrawl = 1; whisper.spacing = 2; card = Text(Root, Paper, PixelText.Align.Center, 2); card.leading = 2; cardSub = Text(Root, Dim, PixelText.Align.Center);
            foreach (var q in GetComponentsInChildren<Graphic>()) q.enabled = q == day;     // nothing shows before it has something to say
        }
        public static bool off; public static void Fit() { } public static void MeterDone() { if (I) I.meterGone = .45; }
        public static void Prompt(string t, double k, bool barOn) { pText = t; pK = k; pBar = barOn; }

        void LateUpdate()
        {
            float W = Rig.W, H = Rig.H; int m = 14; bool on = G.started && !Menus.hidesHud && !off; if (game.activeSelf != on) game.SetActive(on); float fade = (float)G.post.uFade.value;
            Line(card, G.cardLine.text, 0, H / 2 - (G.cardLine.sub != "" ? 20 : 12), W, (float)G.cardLine.k); Line(cardSub, G.cardLine.sub, 0, H / 2 + 12, W, (float)G.cardLine.k); if (!on) return;
            // the corner
            float lit = Mathf.Lerp(.25f, 1, fade); day.text = G.dayName; At(day, m, 10, 200, 12); Alpha(day, lit); int n = 0; float y = G.dayName != "" ? 25 : 12;
            foreach (var k in G.tasks)
            {
                bool gone = k.done && k.how != "keep" && k.doneAge > (k.how == "fade" ? 3.2 : 2.4); if (gone) continue; if (n >= list.Count) list.Add(Text(game.transform, Paper)); var t = list[n++]; Show(t, true); t.text = k.prog != null ? k.text + "  " + k.prog : k.text; t.scrawl = k.wrong ? 1.6f : 0;
                float w = Mathf.Min(W * .5f, 210); float slide = k.age < .35 ? Mathf.Round((1 - (float)k.age / .35f) * -30) : 0; At(t, m + slide, y, w, 60); var c = k.wrong ? Red : k.bump > 0 ? Amber : k.age < 1.2 ? Color.Lerp(Amber, Paper, (float)k.age / 1.2f) : Paper; float a = Mathf.Min(1, (float)k.age * 4) * lit;
                t.strike = k.done && k.how != "fade" ? Mathf.Clamp01((float)k.doneAge * 4) : 0; if (k.done) { c = k.wrong ? Red : Dim; if (k.how != "keep") a *= Mathf.Clamp01((k.how == "fade" ? 3.0f : 2.4f - .1f) - (float)k.doneAge); }
                c.a = Mathf.Round(a * 8) / 8; if (t.color != c) t.color = c; if (k.wrong && !k.done) t.rectTransform.anchoredPosition += new Vector2(0, Mathf.Round(Mathf.Sin((float)G.t * 2.1f))); y += t.Height + 2;
            }
            for (int i = n; i < list.Count; i++) Show(list[i], false);
            bool inv = G.inv.Count > 0 && G.camOverride == null && (G.dayName != "" || G.invBump > 0); Show(pockets, inv); if (inv) { pockets.text = "Pockets: " + string.Join(", ", G.inv); pockets.color = G.invBump > 0 ? Amber : new Color(Dim.r, Dim.g, Dim.b, lit); At(pockets, m, H - 20, W * .6f, 12); if (G.dlg.open) Show(pockets, false); }
            // what you're looking at
            bool free = G.busy == 0 && !G.lockMove && G.camOverride == null && fade > .5f; Show(dot, free || G.hot != null); int ds = G.hot != null ? 3 : 1; At(dot, W / 2 - ds / 2, H / 2 - ds / 2, ds, ds); dot.color = G.hot != null ? Amber : new Color(.9f, .87f, .78f, .45f);
            bool pr = pText != null && !G.dlg.open && G.busy == 0; Show(prompt, pr); if (pr) { prompt.text = pText; At(prompt, 0, H * .5f + 22, W, 12); } bool pb = pr && pBar; Show(bar, pb); Show(barBack, pb); if (pb) { At(barBack, W / 2 - 41, H * .5f + 36, 82, 6); At(bar, W / 2 - 39, H * .5f + 38, 78, 2); bar.Fill((float)pK); }
            Meter(W, H); Talk(W, H); Pick(W, H);
            bool see = G.detect > .01; Show(eye, see); Show(eyeBack, see); Show(eyeL, see && G.detect > .3); if (see) { At(eyeBack, W / 2 - 51, H - 34, 102, 6); At(eye, W / 2 - 49, H - 32, 98, 2); eye.Fill((float)G.detect); At(eyeL, 0, H - 47, W, 12); }
            Line(whisper, G.whisperLine.text, W * .14f, H * .27f, W * .72f, (float)G.whisperLine.k * .95f); if (whisper.enabled && Random.value < .06f) whisper.rectTransform.anchoredPosition += new Vector2(Random.Range(-1, 2), 0);
        }
        static void Line(PixelText t, string s, float x, float y, float w, float k) { bool v = k > .03f && s != ""; Show(t, v); if (!v) return; t.text = s; At(t, x, y, w, 60); Alpha(t, k); }

        void Meter(float W, float H)
        {
            var q = G.meter; if (meterGone > 0) meterGone -= G.dt; if (G.dlg.open || G.picker != null || pText != null) meterGone = 0; bool v = q != null || meterGone > 0; Show(meterBox, v); Show(meterBar, v); Show(meterL, q != null); int n = q?.n ?? (v ? pips.Count : 0); for (int i = 0; i < Mathf.Max(n, pips.Count); i++) { if (i >= pips.Count) pips.Add(Box(game.transform, Dim)); Show(pips[i], v && i < n); } if (!v) return;
            float y = H - 74; if (q != null) { meterL.text = "Hold " + In.UseName + "  ·  " + q.label; meterBar.Fill((float)q.t); meterBar.color = q.dread ? Color.Lerp(Space.Hex("#8a2418"), Red, (float)q.flash) : Color.Lerp(Amber, Color.white, (float)q.flash); } else meterBar.Fill(1);
            float jx = q != null && q.dread && q.held ? Random.Range(-1, 2) : 0; At(meterL, jx, y, W, 12); At(meterBox, W / 2 - 71, y + 15, 142, 9); At(meterBar, W / 2 - 69, y + 17, 138, 5); for (int i = 0; i < n; i++) { At(pips[i], W / 2 - n * 5 + i * 10 + 2, y + 28, 5, 4); pips[i].color = q == null || i < q.hits ? Amber : new Color(.3f, .29f, .26f, .9f); }
        }
        void Talk(float W, float H)
        {
            var d = G.dlg; bool v = d.open || d.closing > 0; bool vis = d.cls == "visitor", note = d.cls == "note", ch = d.cls == "choosing"; Show(talk, v && d.full != ""); Show(name_, v && d.who != "" && !vis); Show(box, v && !vis && !note); Show(next, v && !d.typing && !ch && Mathf.Repeat((float)G.t, .9f) < .6f); int cn = v && d.choices != null ? d.choices.Length : 0;
            for (int i = 0; i < Mathf.Max(cn, choice.Count); i++) { if (i >= choice.Count) choice.Add(Text(game.transform, Paper)); Show(choice[i], i < cn); } if (!v) return;
            float w = Mathf.Min(W - 60, 330), x = Mathf.Round((W - w) / 2); talk.align = vis || note ? PixelText.Align.Center : PixelText.Align.Left; talk.spacing = vis ? 2 : 1; talk.scrawl = vis ? 1 : 0; talk.color = vis ? Red : note ? Space.Hex("#c8c2b0") : d.cls == "radio" ? Space.Hex("#a8c0a0") : d.cls == "muffled" ? Dim : Paper; talk.text = d.full; talk.shown = d.typing ? d.shown : -1; At(talk, x, 0, w, 100); int th = d.full == "" ? 0 : talk.Height;
            float ch_ = 0; if (cn > 0) for (int i = 0; i < cn; i++) { choice[i].text = (i + 1) + "  " + d.choices[i]; At(choice[i], x + 12, 0, w - 12, 40); ch_ += choice[i].Height + 3; }
            float h = th + ch_ + (th > 0 && cn > 0 ? 4 : 0), top = H - (vis ? 42 : 22) - h; if (vis) top = Mathf.Round(H * .9f) - 26 - h; At(talk, x, top, w, 100); if (!vis && !note) At(box, x - 10, top - 8, w + 20, h + 14); if (d.who != "" && !vis) { name_.text = d.who; name_.color = d.cls == "radio" ? Space.Hex("#88b080") : d.who == "RAY" ? Space.Hex("#a8b0b8") : Amber; At(name_, x - 6, top - 22, w, 12); }
            At(next, x + w - 2, H - 25, 9, 10); if (vis || note) At(next, W / 2 - 3, top + h + 2, 9, 10); float cy = top + th + (th > 0 ? 4 : 0);
            for (int i = 0; i < cn; i++) { bool s = i == d.sel; int hh = choice[i].Height; At(choice[i], x + (s ? 14 : 12), cy, w - 14, hh); choice[i].color = s ? Amber : Paper; var mo = Rig.Mouse; if (In.MouseMoved && mo.y >= cy - 1 && mo.y < cy + hh + 2 && mo.x > x - 10 && mo.x < x + w + 10) d.sel = i; cy += hh + 3; }
            if (vis && d.typing && Random.value < .15f) talk.rectTransform.anchoredPosition += new Vector2(Random.Range(-1, 2), Random.Range(-1, 2));
        }
        void Pick(float W, float H)
        {
            var q = G.picker; bool v = q != null; Show(pickBox, v); Show(pickT, v); Show(pickS, v && q.sub != ""); int n = v ? q.items.Count : 0; for (int i = 0; i < Mathf.Max(n, picks.Count); i++) { if (i >= picks.Count) picks.Add(Text(game.transform, Paper)); Show(picks[i], i < n); } if (!v) return;
            float w = 220, h = 34 + n * 14 + (q.sub != "" ? 16 : 0), x = Mathf.Round((W - w) / 2), y = Mathf.Round((H - h) / 2) - 8; if (q.shake > 0) { q.shake -= G.dt * 3; x += Mathf.Round(Mathf.Sin((float)G.t * 60) * 3 * (float)q.shake); } At(pickBox, x, y, w, h); pickT.text = q.title; pickT.wrap = true; At(pickT, x + 6, y + 8, w - 12, 24); float yy = y + 26; var mo = Rig.Mouse;
            for (int i = 0; i < n; i++) { picks[i].text = (i == q.sel ? "▸ " : "  ") + q.items[i]; picks[i].color = i == q.sel ? Amber : Paper; At(picks[i], x + 18, yy, w - 24, 12); if (In.MouseMoved && mo.y >= yy - 1 && mo.y < yy + 13 && mo.x > x && mo.x < x + w) q.sel = i; yy += 14; } if (q.sub != "") { pickS.text = q.sub; At(pickS, x + 6, yy + 3, w - 12, 24); }
        }
    }
}
