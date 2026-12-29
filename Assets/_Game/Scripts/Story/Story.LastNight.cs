using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using static WIS.JS;

namespace WIS
{
public partial class Story
{
    /* ======================================================================
    HOLD STILL, HALBROOK — the red dream. Everybody came out to see you.
    ====================================================================== */
    async Task lastNight() {
        saveCh("lastnight");
        G.clearTasks();
        await G.card("HOLD STILL, HALBROOK", 2600);
        await G.load("town", "front_walk", new Opt { time = "deepnight", day = 7, noTraffic = true, raked = true });
        G.setSky("redtown", 1);
        A.amb("redtown");
        G.map.setNight(true);
        G.setDay("");
        if (F.OBEYED_FIRE_D3) G.map.houses["muldoon"].burn("ash");
        each(G.map.houses.Values, h => h.setLit("figure"));
        G.post.uTint.value.set(1.18, .72, .72);
        G.post.uWobble.value = .35;
        G.breath.value = .35;
        G.post.uChroma.value = 1;
        G.post.uPulse.value = .6;
        P.pos.set(9.2, 0, 24.2);
        P.yaw = -PI / 2;
        P.pitch = 0;
        G.spawn("man", C.man, 12.6, 24.6, -PI / 2).anim = "still";
        // the neighborhood, out on the lawns and the sidewalks, facing you. Nobody moves.
        var figs = new[] { fig("f_abe", C.abernathy, -6.5, 17.2, 0, "abernathy"), fig("f_kow1", C.walker, -37, 17.5, 0, "kowalski"), fig("f_kow2", C.rider1, -35.4, 16.6, 0, "kowalski"), fig("f_mul", C.muldoonBlanket, 33.6, 20.6, 0, "muldoon"), fig("f_rey", C.rider2, -34, 28.4, PI, "reyes"), fig("f_whi1", C.ferris, -10.7, 28.4, PI, "whitfield"), fig("f_whi2", C.halloran, -9.2, 28.5, PI, "whitfield"), fig("f_lin", C.customer, 12, 28.4, PI, "lindqvist"), fig("f_har", C.dorsey, 32, 28.4, PI, "harlan"), fig("f_pas", C.pastor, 21.5, 24.6, -PI / 2, null), fig("f_jog", C.jogger, -21, 24.0, PI / 2, null), fig("f_ben", C.benny, 45.5, 22.6, -PI / 2, null) };
        if (alive("muldoon")) figs[3] = fig("f_mul", FOLK[4], 33.6, 20.6, 0, "muldoon");
        // Walt's out of it: his brother's on the lawn instead
        var weird = weirdRoute();
        Strs left = new Strs();
        var figLights = new Dict<Lamp>();
        each(figs, q0 => {
            var (id, def, x, z, rot) = q0;
            var n = G.spawn(id, def, x, z, rot);
            n.anim = "still";
            n.headTrack = true;
            n.solid = false;
            left.Add(id);
            figLights[id] = G.lightSrc(x, 2.4, z + (z < 25 ? 1.2 : -1.2), 0xffb0a0, .8, 5);
        });
        // they flicker, like a bad tape
        var hideT = new Dict<double>();
        G.map.updates.push(dt => {
            foreach (var id in left) {
                var n = G.npcs[id];
                if (!n) continue;
                if (hideT[id] > 0) {
                    hideT[id] -= dt;
                    n.p.g.visible = hideT[id] <= 0;
                }
                else if (Math.random() < .004) {
                    hideT[id] = .08 + Math.random() * .12;
                    n.p.g.visible = false;
                }
            }
        });
        await G.fade(1, 2500);
        G.busy++;
        lookAt("man", .02);
        await say("THE MAN", "Everybody came out to see you, Ray. Every porch on Maple Court.");
        await say("THE MAN", "Every one of them knew. Thirteen years of knowing. Muldoon with his pie. Jenkins with his bus. Mrs. Abernathy, waving at your window every morning.");
        await say("THE MAN", "She wasn't waving, Ray. She was checking. Every morning, checking you were still in your bed.");
        await say("THE MAN", "They kept you like a picture in a drawer. Unclaimed. You've got Dave's camera. Somebody has to take the picture. So nobody on this street ever has to remember it the way it was.");
        G.showTool = "camera";
        G.give("Dave's Camera");
        G.despawn("man");
        G.busy--;
        var total = figs.len();
        var shot = 0;
        G.task("shots", "take everyone's picture (0/" + total + ")", new Opt { wrong = true });
        var words = new[] {
            "Hold still.",
            "Everybody squeeze in.",
            "Nobody blink.",
            "Say cheese.",
            "One more.",
            "Look at the birdie.",
            "Don't move.",
            "Almost.",
            "Beautiful.",
            "Hold it.",
            "One more.",
            "There." };
        await promise(res => {
            each(figs, q0 => {
                var (id, def, x, z, rot, hid) = q0;
                G.on(id, "Take the picture", async () => {
                    G.off(id);
                    left.Remove(id);
                    A.shutter();
                    G.flash(650);
                    G.post.uNoise.value = .25;
                    setTimeout(() => G.post.uNoise.value = 0, 140);
                    var q = G.npcPos(id);
                    G.despawn(id);
                    if (figLights[id]) figLights[id].on = false;
                    if (q != null) prop("polaroid", q.x, .02, q.z, Math.random() * 6);
                    if (hid != null && !figs.Any(f => left.Contains(f.id) && f.house == hid)) G.map.houses[hid].setLit("dark");
                    shot++;
                    G.setTask("shots", "take everyone's picture (" + shot + "/" + total + ")");
                    G.whisper(words[(shot - 1) % words.len()], 1800);
                    if (shot == total || (weird && shot == 6)) res();
                }, new Opt { r = 12, pri = 1 });
            });
        });
        if (weird) { await tackled(); return; }
        G.done("shots", "keep");
        G.busy++;
        await sl(1200);
        G.spawn("man", C.man, P.pos.x + 2.5, P.pos.z + .6, -PI / 2).anim = "still";
        G.faceOwen("man");
        lookAt("man", .02);
        await say("THE MAN", "There. Now nobody has to remember you.");
        // the flash won't stop
        for (var i = 0; i < 9; i++) {
            A.shutter();
            G.flash(400 - i * 30);
            await sl(700 - i * 60);
        }
        G.flashHold();
        A.amb("none");
        G.showTool = null;
        await sl(2500);
        G.busy = 0;
        await morningAfter();
    }

    /* ---------- SUNDAY: you wake up in the street ---------- */
    async Task morningAfter() {
        await G.load("town", "front_walk", new Opt { time = "rain", day = 7, noTraffic = true, raked = true });
        G.setDay("SUN  OCT 29 1989");
        G.clearTasks();
        G.take("Dave's Camera");
        G.map.setNight(false);
        if (F.OBEYED_FIRE_D3) G.map.houses["muldoon"].burn("ash");
        each(G.map.houses.Values, h => h.setLit("dark"));
        P.pos.set(9.2, 0, 24.2);
        P.yaw = -PI / 2;
        P.pitch = -.5;
        G.map.anchors["polaroids"] = new Pt { x = 9.6, z = 24.2, r = 2 };
        for (var i = 0; i < 12; i++) prop("polaroid", 9.6 + (Math.random() - .5) * 1.4, .02, 24.2 + (Math.random() - .5) * 1.2, Math.random() * 6);
        prop("camera_ground", 10.2, 0, 23.7, .6);
        A.amb("heli");
        G.shake = .004;
        // olive trucks on Route 9
        var trucks = new double[] { 0, 1, 2 }.Select(i => {
            var v = G.addTruck();
            v.obj.position.set(G.ROUTE.nb, 0, 140 + i * 14);
            return v;
        }).ToArray();
        each(trucks, (v, i) => setTimeout(() => G.drive(v, new[] { new double[] { G.ROUTE.nb, 140 + i * 14 }, new double[] { G.ROUTE.nb, 40 + i * 9 } }, new Opt { speed = 8 }), 2500 + i * 1200));
        G.flashFade(5000);
        await sl(2500);
        G.busy++;
        await note("It's morning. You're standing in the middle of Maple Court.");
        await note("There's something in the sky. A lot of somethings. The sound is in your teeth.");
        G.busy--;
        // a car door left open across the street, the radio on
        G.task("radio", "There is a car radio playing. The grey car, across the street.");
        // the grey car at the curb: driver's door hanging open, the dome light on, the dial lit, the radio up loud enough to carry
        var door = prop("car_door", 36.0, 0, 21.18, -1.05);
        prop("radio_dial", 35.7, .92, 22.05);
        var dome = G.lightSrc(35.1, 1.3, 22.15, 0xffe8b8, 1.1, 4.5);
        G.map.anchors["carradio"] = new Pt { x = 35.0, z = 20.4, r = 2.2 };
        var rt = 0.0;
        G.map.updates.push(dt => {
            if (!G.handlers["carradio"]) {
                dome.intensity = .5;
                return;
            }
            rt -= dt;
            if (rt > 0) return;
            rt = 1.5 + Math.random() * .8;
            var d = Math.hypot(P.pos.x - 35, P.pos.z - 20.6); var k = Math.max(0, 1 - d / 34);
            if (k <= 0) return;
            A.radioStatic(.18 + .2 * k);
            for (var i = 0; i < 7; i++) setTimeout(() => A.blip(330 + Math.random() * 160, .004 + .016 * k, .05, "square"), 120 + i * 85);
        });
        await promise(res => once("carradio", "Listen", async () => {
            A.radioStatic(.4);
            await say("CAR RADIO", "—repeating: the Governor has activated the National Guard. Residents of Halbrook are ordered to stay inside and away from windows.");
            await say("CAR RADIO", "Police now confirm at least twelve people are dead on Maple Court. The suspect, Ray Mercer, twenty-two, is believed to still be on that street—");
            await say("CAR RADIO", "—military vehicles entering Halbrook on Route 9 now. Do not approach. Do not—");
            A.radioStatic(.8);
            res();
        }, new Opt { pri = 1 }));
        G.done("radio");
        G.task("pics", "Look at the pictures.");
        await promise(res => once("polaroids", "Pick up the pictures", async () => {
            G.faceDir(9.6, 24.2);
            P.pitch = -.6;
            await note("Thirteen photographs. Twelve of them are white. Overexposed. There's nothing in them at all.");
            await note("The thirteenth one isn't.\nMaple Court, in daylight. A boy on the front lawn, holding a rake taller than he is. Smiling.");
            await note("On the back, in Mom's handwriting:\nRAY — OCT. '76 — FIRST GOOD DAY");
            await note("You don't remember anybody taking it. You don't remember the good day.\nYou remember the leaves. You've raked them every October since.");
            res();
        }, new Opt { any = true, pri = 2 }));
        G.done("pics");
        // the light comes down on you; your legs go
        G.busy++;
        G.lockMove = true;
        var sp = G.lights.spots[0];
        sp.intensity = 3;
        sp.angle = .35;
        sp.tint = Space.Hex(0xf0f4ff);
        var t = 0.0;
        G.map.updates.push(dt => {
            t += dt;
            sp.position.set(P.pos.x + Math.sin(t * .6) * 3, 22, P.pos.z + Math.cos(t * .4) * 3);
            sp.target.position.set(P.pos.x, 0, P.pos.z);
        });
        G.whisper("Just... go to sleep.", 3500);
        for (var i = 0; i < 8; i++) {
            A.heart();
            G.roll += .03;
            G.shake = .004 + i * .004;
            await sl(650);
        }
        for (var i = 0; i < 20; i++) {
            G.eye = Math.max(.25, G.eye - .07);
            P.pitch = Math.min(.6, P.pitch + .05);
            await sl(40);
        }
        A.thud();
        await G.fade(0, 1800);
        A.amb("none");
        A.siren(false);
        G.shake = 0;
        G.roll = 0;
        await sl(2500);
        G.busy = 0;
        await grove();
    }

    /* ---------- THE FINAL DREAM: the hanging tree ---------- */
    async Task grove() {
        saveCh("grove");
        G.clearTasks();
        G.setDay("");
        await G.load("grove", "path", new Opt());
        A.amb("grove");
        G.speedMul = .55;
        G.breath.value = .25;
        G.post.uChroma.value = .5;
        var m = G.map; Func<double, double> px = m.pathX;
        // the crowd: every one of them is you
        var defs = new[] { C.owenKid, C.owen, C.owenOld, C.owenWork, C.owenPj, C.owenBlank, C.owenSmear, C.owen, C.owenPj, C.owenWork, C.owenBlank, C.owenOld };
        List<string> crowd = new();
        for (var i = 0; i < 30; i++) {
            var ring = i < 14 ? 6.5 : 9; var a = (i / (i < 14 ? 14 : 16)) * PI * 2 + (i < 14 ? 0 : .2);
            var x = Math.cos(a) * ring; var z = -22 + Math.sin(a) * ring;
            if (z > -16 && Math.abs(x) < 2.2) continue;
            var id = "c" + i;
            var n = G.spawn(id, defs[i % defs.len()], x, z, Math.atan2(-x, -22 - z));
            n.anim = "still";
            crowd.push(id);
        }
        var vis = new[] { ("man", 4.6, -16.8), ("woman", -5.2, -17.5), ("child", 1.2, -15.6) };
        each(vis, q0 => {
            var (id, x, z) = q0;
            var n = G.spawn(id, C.of(id), x, z, Math.atan2(-x, -22 - z));
            n.anim = "still";
            crowd.push(id);
        });
        // him: green flannel, under the branch, his back to you
        var center = G.spawn("center", C.owen, 2.6, -21.4, PI);
        center.anim = "still";
        await G.fade(1, 3000);
        // on the way up: the candles go out behind you, your heart speeds up the closer the tree gets, and something
        // takes the path behind you. It's only ever there while you aren't looking.
        var talkT = 0.0; var chant = 0; var beat = 0.0; var sk = 0; Stalker cur = null;
        var chantLines = new[] { "Just... go to sleep.", "Go to sleep, Ray.", "Shh. Go to sleep.", "It's late. Go to sleep." };
        var stalk = new[] { new Stalk { z = 20, back = 10, def = C.owenBlank }, new Stalk { z = 6, back = 7, def = C.owenSmear }, new Stalk { z = -4, back = 4, def = C.owenKid } };
        m.updates.push(dt => {
            foreach (var c in m.candles) if (c.lit && P.pos.z < c.z - 3.5) {
                c.lit = false;
                c.s.on = false;
                c.g.visible = false;
                A.whoosh();
            }
            beat -= dt;
            if (P.pos.z < 32 && P.pos.z > -14 && beat <= 0 && G.busy == 0) {
                beat = .5 + Math.min(1.3, Math.max(0, P.pos.z + 22) / 40);
                A.heart();
            }
            talkT -= dt;
            if (talkT <= 0 && P.pos.z > -14) {
                talkT = 2.4 + Math.random() * 2.5;
                A.whisper();
                if (P.pos.z < 20) G.whisper(chantLines[chant++ % chantLines.len()], 2200);
            }
            var f = G.fwd();
            if (cur == null && sk < stalk.len() && P.pos.z < stalk[sk].z && f.z < -.5) {
                var s = stalk[sk]; var z = P.pos.z + s.back; var n = G.spawn("follow", s.def, px(z), z, PI);
                n.anim = "still";
                n.solid = false;
                n.headTrack = true;
                cur = new Stalker();
            }
            if (cur != null) {
                var q = G.npcPos("follow");
                cur.t += dt;
                if (q != null) {
                    var dx = q.x - P.pos.x; var dz = q.z - P.pos.z; var d = nz(Math.hypot(dx, dz), 1);
                    if ((dx * f.x + dz * f.z) / d > .9) cur.seen += dt;
                }
                if (q == null || cur.seen > .35 || cur.t > 14 || P.pos.z < -10) {
                    if (cur.seen > .35) {
                        A.@static(true);
                        G.post.uNoise.value = .35;
                        setTimeout(() => {
                            A.@static(false);
                            G.post.uNoise.value = 0;
                        }, 170);
                    }
                    G.despawn("follow");
                    cur = null;
                    sk++;
                }
            }
        });
        G.task("walk", "Follow the path up to the tree.");
        await G.waitFor(() => P.pos.z < -8);
        G.done("walk");
        G.busy++;
        await sl(600);
        each(crowd, id => {
            G.faceOwen(id);
            if (G.npcs[id]) G.npcs[id].headTrack = true;
        });
        A.thud();
        await sl(1800);
        await note("They all turn at once. Every face is yours.");
        lookAt("child", -.15);
        await say("THE CHILD", "You don't wake up anymore.");
        G.busy--;
        G.task("him", "Go to him.");
        await promise(res => once("center", "Go to him", () => res(), new Opt { r = 2.5 }));
        G.busy++;
        G.lockMove = true;
        lookAt("center", 0);
        await sl(1600);
        A.creak();
        G.faceOwen("center");
        await sl(1400);
        await note("He turns around. He has your face. He looks so tired.");
        await say("RAY", "(your voice, from his mouth) Just... go to sleep.");
        await say("THE WOMAN", "(from the crowd, gently) Let him sleep, sweetheart.");
        await say("THE MAN", "(from the crowd) Let him put it down.");
        lookAt("child", -.15);
        await say("THE CHILD", "(the only one not whispering) It isn't sleep. They always call it sleep. It was never sleep.");
        lookAt("center", 0);
        await choose(new[] { "(Let him sleep.)" });
        // the crowd turns its back; the lights go out one at a time, the far ones first
        A.amb("none");
        each(crowd, id => {
            var n = G.npcs[id];
            if (n) {
                n.headTrack = false;
                var q = n.p.g.position;
                G.faceTo(id, q.x + (q.x - P.pos.x), q.z + (q.z - P.pos.z));
            }
        });
        await note("They all turn their backs.");
        var lamps = m.redLights.OrderByDescending(s => Math.hypot(s.x - P.pos.x, s.z - P.pos.z)).ToList();
        foreach (var s in lamps) {
            s.on = false;
            A.thud();
            await sl(480);
        }
        each(m.candles, c => {
            c.s.on = false;
            c.g.visible = false;
        });
        await sl(1400);
        G.cut();
        await sl(2600);
        G.despawn("center");
        each(crowd, G.despawn);
        G.done("him");
        var rope = m.rope;
        m.updates.Clear();
        rope.rotation.set(0, 0, 0);
        PsxLight.AllOff();
        G.lightSrc(2.4, 4.2, -19.4, 0xb8c4cc, 1.3, 10);
        G.lightSrc(-3, 2.5, -15, 0x8a3030, .7, 12);
        P.pos.set(2.4, 0, -19.5);
        // what's left under the branch
        prop("shoe", 2.75, 0, -21.2).rotation.set(0, .9, .35);
        // the rope turns, slowly, on its own; it creaks every time it comes round
        var st = 0.0; var cr = 0.0;
        m.updates.push(dt => {
            st += dt;
            rope.rotation.y += dt * .22;
            rope.rotation.z = Math.sin(st * .8) * .02;
            cr -= dt;
            if (cr <= 0) {
                cr = 2.8;
                A.creak();
            }
        });
        // and on the path, all of them, where you came up. Waiting to see you off.
        var line = new[] { C.owenBlank, C.owenSmear, C.owenKid, C.owenOld, C.owenPj, C.owenBlank, C.owenWork };
        double ek(double d) {
            var k = Math.min(1, st / d);
            return k * k * (3 - 2 * k);
        }
        var shots = new (Action<G.Cam>, double)[] { (cam => {
            var k = ek(4.2);
            cam.position.set(-7 + k * 1.2, 2.0 - k * .15, -12 - k * 1.4);
            cam.lookAt(1.5, 2.8, -22);
            cam.fov = 60;
        }, 4200), (cam => {
            var k = ek(4.2);
            cam.position.set(3.6 - k * .35, .5, -19.7 - k * .2);
            cam.lookAt(2.75, .05, -21.2);
            cam.fov = 35 - k * 3;
        }, 4200), (cam => {
            var k = ek(3.6);
            cam.position.set(2.6, 1.4, -19.6);
            cam.lookAt(2.6, 3.9 + k * 1.6, -22);
            cam.fov = 45;
        }, 3600), (cam => {
            var k = ek(6);
            cam.position.set(1.1, .75 + k * .1, -19.4);
            cam.lookAt(px(-2), 1.1, -2);
            cam.fov = 50 - k * 12;
        }, 0) };
        for (var i = 0; i < shots.len(); i++) {
            G.cut();
            await sl(250);
            if (i == 3) {
                each(line, (d, j) => {
                    var z = -9 + j * 2.1; var n = G.spawn("line" + j, d, px(z) + (j % 2 == 1 ? .5 : -.5), z, PI);
                    n.anim = "still";
                    n.headTrack = true;
                });
                G.lightSrc(px(-3), 2.6, -3, 0xb8c4cc, .9, 14);
            }
            st = 0;
            G.camOverride = shots[i].Item1;
            G.post.uFade.value = 1;
            if (i < 3) await sl(shots[i].Item2);
        }
        // the last shot holds in silence, then all of them, together
        await sl(3400);
        for (var i = 0; i < 4; i++) setTimeout(A.whisper, i * 90);
        G.whisper("Goodnight, Ray.", 1600);
        await sl(1500);
        A.thud();
        G.cut();
        G.camOverride = null;
        await sl(4500);
        G.busy = 0;
        await ending();
    }
}
}
