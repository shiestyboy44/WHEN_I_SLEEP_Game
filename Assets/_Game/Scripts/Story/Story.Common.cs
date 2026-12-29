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
    // the weird ending starts in the street on the last night, six pictures in, when somebody shouts your name
    async Task replayWeird() {
        await G.card("HOLD STILL, HALBROOK", 2200);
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
        P.pos.set(-4, 0, 24.4);
        P.yaw = -PI / 2;
        P.pitch = 0;
        for (var i = 0; i < 6; i++) {
            prop("polaroid", -6 - i * 5.5 + Math.sin(i) * 2, .02, 22 + (i % 3) * 2.4, i * 1.3);
        }
        G.showTool = "camera";
        G.give("Dave's Camera");
        G.task("shots", "take everyone's picture (6/12)", new Opt { wrong = true, quiet = true, to = null });
        await G.fade(1, 1600);
        await sl(1200);
        await tackled();
    }

    /* ---------- body helpers (first person) ---------- */
    void lieDown(double x = .66, double z = 10.3) {
        P.pos.set(x, 0, z);
        P.yaw = 0;
        P.pitch = .95;
        G.eye = .74;
        P.eye = .74;
        G.lockMove = true;
    }

    void sitAt(double x, double z, double fx, double fz, double eye = 1.12) {
        P.pos.set(x, 0, z);
        G.faceDir(fx, fz);
        P.pitch = -.2;
        G.eye = eye;
        P.eye = eye;
        G.lockMove = true;
    }

    void standAt(double x, double z, double yaw = double.NaN) {
        P.pos.set(x, 0, z);
        if (!double.IsNaN(yaw)) P.yaw = yaw;
        P.pitch = 0;
        G.eye = 1.62;
        G.lockMove = false;
    }

    async Task sleepNow(Func<Task> next) {
        G.busy++;
        G.despawn("lily");
        lieDown();
        A.amb("quiet");
        each(G.map.houseLights, s => s.on = false);
        await sl(5000);
        await G.fade(0, 2500);
        await sl(900);
        G.busy = 0;
        G.clearTasks();
        G.setRain(false);
        await next();
    }

    // something that moves when you aren't looking at it
    void onLookAway(double x, double z, Action fn, Opt o = null) {
        o ??= new Opt();
        var seen = false; var fired = false;
        G.map.updates.push(() => {
            if (fired || G.busy > 0) return;
            if (o.zone != null && !G.inZone(o.zone)) return;
            var f = G.fwd(); var dx = x - P.pos.x; var dz = z - P.pos.z; var d = Math.hypot(dx, dz) ; if (d == 0) d = 1; var dot = (dx * f.x + dz * f.z) / d;
            if (dot > .85 && d < (o.r ?? 12)) seen = true;
            else if (seen && dot < -.1) {
                fired = true;
                fn();
            }
        });
    }

    async Task dinner(Func<Task> lines, string[] who, Opt eatOpts = null) {
        eatOpts ??= new Opt();
        G.busy++;
        await G.fade(0, 500);
        each(new[] { "ray", "carol", "lily" }, id => G.despawn(id));
        if (who.Contains("ray")) G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit");
        if (who.Contains("carol")) G.spawn("carol", C.carol, 12.5, 3.05, 0, "sit");
        if (who.Contains("lily")) G.spawn("lily", C.lily, 12.5, 5.45, PI, "sit");
        each(new[] { "ray", "carol", "lily" }, id => {
            if (G.npcs[id]) G.npcs[id].headTrack = true;
        });
        sitAt(11.5, 5.45, 12, 3.05);
        var plate = plateAt(11.5, 4.95); if (eatOpts.col != null) plate.Tint(eatOpts.col);
        await G.fade(1, 500);
        if (!eatOpts.after) {
            G.busy--;
            await eat(Opt.merge(new Opt { n = 3, label = "Eat" }, eatOpts));
            G.busy++;
        }
        await lines();
        if (eatOpts.after) {
            G.busy--;
            await eat(Opt.merge(new Opt { n = 3 }, eatOpts));
            G.busy++;
        }
        plate.visible = false;
        await G.fade(0, 500);
        standAt(10.4, 4.4, PI / 2);
        G.busy = Math.max(0, G.busy - 1);
        await G.fade(1, 500);
    }

    async Task bedtimeLily(Func<Task> lines) {
        G.spawn("lily", C.lily, 5.7, 8.0, -PI / 2);
        G.npcs["lily"].headTrack = true;
        G.busy++;
        G.lookEase(5.7, 8.0, -.25, 700);
        await lines();
        G.busy = Math.max(0, G.busy - 1);
    }

    async Task busRide(string dir, Opt o = null) {
        o ??= new Opt();
        var m = G.map; var bus = m.bus; var sb = dir == "sb"; var lane = sb ? G.ROUTE.sb : G.ROUTE.nb;
        var zA = sb ? 28.9 : SZ + 18.1; var zB = sb ? SZ + 19.9 : 35.1; var z0 = sb ? -70 : 175; var z1 = sb ? 185 : -150;
        bus.obj.visible = true;
        bus.col.off = false;
        bus.obj.position.set(lane, 0, z0);
        bus.obj.rotation.y = sb ? 0 : PI;
        bus.openDoor(false);
        seatOnBus("driver", C.driver, .75, 4.2);
        if (o.riders) {
            seatOnBus("rider1", C.rider1, .68, -1.6);
            seatOnBus("rider2", C.rider2, -.68, -3.6);
        }
        if (o.child) {
            var c = seatOnBus("busChild", C.child, .68, -4.6);
            c.anim = "still";
        }
        bus.onUpdate = (dt, v) => {
            var d = Math.hypot(v.obj.position.x - P.pos.x, v.obj.position.z - P.pos.z);
            A.engine(P.riding != null ? .3 + v.speed / 14 : Math.max(0, 1 - d / 70) * (.15 + v.speed / 14));
        };
        await G.drive(bus, new[] { new double[] { lane, z0 }, new double[] { lane, zA } }, new Opt { speed = 11 });
        A.hiss();
        bus.openDoor(true);
        Pt doorW() => bus.doorPoint();
        await promise(res => once("busdoor", "Get on the bus", async () => {
            G.done("buswait");
            await G.fade(0, 300);
            bus.col.off = true;
            G.board(bus, new Vec(-.68, .5, -.6), 1.2);
            await G.fade(1, 400);
            res();
        }, new Opt { at = doorW, any = true, pri = 2 }));
        A.hiss();
        bus.openDoor(false);
        await sl(500);
        await say("MR. JENKINS", o.hello ?? (sb ? "Morning." : "Evening."));
        // (the town is small now: the ride is a short one, so the bus takes it slowly, and anything said on board gets finished)
        var ride = G.drive(bus, new[] { new double[] { lane, zA }, new double[] { lane, zB } }, new Opt { speed = 7.5 });
        var talk = o.during != null ? o.during() : null;
        then(G.waitFor(() => Math.abs(bus.obj.position.z - zB) < 30), () => A.ding());
        await ride;
        if (talk != null) await talk;
        A.hiss();
        bus.openDoor(true);
        await say("MR. JENKINS", sb ? "Ridgeway Plaza." : "Maple Court.");
        await promise(res => once("getoff", "Get off the bus", async () => {
            await G.fade(0, 300);
            G.alight(sb ? 48.9 : 59.0, sb ? zB + 3.75 : zB - 3.75, sb ? -PI / 2 : PI / 2);
            P.pitch = 0;
            G.despawn("busChild");
            bus.col.off = false;
            await G.fade(1, 400);
            res();
        }, new Opt { at = () => (new Pt { x = P.pos.x, z = P.pos.z, r = 5 }), any = true, riding = true, pri = 2 }));
        A.hiss();
        bus.openDoor(false);
        then(G.drive(bus, new[] { new double[] { lane, zB }, new double[] { lane, z1 } }, new Opt { speed = 12, stop = false }), () => {
            bus.obj.visible = false;
            bus.col.off = true;
            A.engine(0);
            bus.onUpdate = null;
            each(new[] { "driver", "rider1", "rider2" }, id => G.despawn(id));
        });
    }

    void busStopHere(string id, string[] required, string msg, Func<Task> ride) {
        G.on(id, "Wait for the bus", async () => {
            if (required != null && !required.every(G.isDone)) { await note(msg); return; }
            G.off(id);
            G.done("bus");
            G.task("buswait", "Wait for the bus.", new Opt { quiet = true });
            then(ride(), () => { });
        }, new Opt { r = 2.6 });
    }

    async Task takeBus(string stopId, string dir, string[] required, string msg, Opt o = null) {
        await promise(res => busStopHere(stopId, required, msg, async () => {
            await busRide(dir, Opt.merge(new Opt(), o, new Opt { during = () => {
                G.done("buswait");
                return o?.during != null ? o.during() : Task.CompletedTask;
            } }));
            res();
        }));
    }

    /* ---------- town life by day ---------- */
    void townLife(int day) {
        var m = G.map;
        // (turns at x -61: at -60 the loop ran through the dead street lamp)
        G.spawn("jogger", C.jogger, -61, 20.3, PI / 2);
        G.loopPath("jogger", new[] { new double[] { 45, 20.3 }, new double[] { 45, 28.3 }, new double[] { -61, 28.3 }, new double[] { -61, 20.3 } }, 2.6);
        G.spawn("walker", C.walker, 49.2, 60);
        G.loopPath("walker", new[] { new double[] { 49.2, SZ + 18 }, new double[] { 49.2, 45 } }, 1.2);
        var k = G.spawn("kidpark", C.kidpark, 0, 0, 0, "sit");
        k.attach(m.swings[0], 0, -2.47, 0, PI / 2);
        k.solid = false;
        m.swingK = 1;
        G.spawn("pastor", C.pastor, 60.1, 52.7, -PI / 2).headTrack = true;
        G.on("pastor", "Talk to Pastor Lowell", () => say("PASTOR LOWELL", day < 4 ? "Morning, Ray. Harvest supper's Sunday. Tell your mother the pies are hers this year." : "Ray. You look like you could use a sit-down. Doors are open."));
        G.on("walker", "Say hi", () => say("", "He nods without slowing down."));
        G.on("jogger", "Say hi", () => say("", "She lifts two fingers off her fist. Jogger hello."));
    }

    /* ---------- house examines, TV ---------- */
    void houseExamines(int day) {
        ex("owen_window", "Look outside", pick(new[] {
            "Mrs. Abernathy is already raking. She waves at your window even though she can't see you.\nShe has waved at this window every morning since you were nine.",
            "Mrs. Abernathy is raking the same patch of lawn as yesterday. Exactly the same patch.",
            "Mrs. Abernathy's yard is empty. Her rake is lying in the grass, tines up, like something dropped it.",
            "Rain on the glass. The leaves are flat and black on the lawn. Somebody's footprints cross the grass to the street and don't come back.",
            "The street. A police car goes by slowly. It doesn't stop. It doesn't have to." }, day - 1, "The street."));
        ex("owen_desk", "Look at the desk", pick(new[] {
            "A community college brochure. A sticky note in Mom's handwriting: Deadline Nov 1!!\nYou haven't opened it. Opening it would be a kind of promise.",
            "The brochure. Deadline Nov 1!! The two exclamation points have started to look like a warning.",
            "The brochure is open to the page about night classes. You don't remember opening it.\nSomeone has written in the margin, in your handwriting: I AM NOT TIRED." }, day - 1, "The brochure. Someone has circled one word on the cover, over and over, until the paper tore: SLEEP."));
        ex("owen_photo", "Look at the photo", day < 3 ? "The family at Lake Tillery, summer of '77. You're ten. Sarah isn't born yet.\nDad's hand is on your shoulder. He isn't smiling. He's holding on." : "Lake Tillery, '77. Look closer: Dad's knuckles are white on your shoulder.\nMom is looking at you. Not at the camera. At you.");
        ex("owen_tv", "Turn on the TV", "It's off. The knob just clicks. Dad took the tube out years ago; he said it kept you up.");
        ex("owen_radio", "Look at the clock radio", day < 4 ? "6:47. It's always 6:47 when it goes off.\nMom set it when you were nine. Nobody in this house has touched it since." : "6:47. Somebody scratched the numbers into the plastic under the dial, deep, like they were afraid they'd forget.\nIt's Mom's handwriting. Even in a scratch.");
        ex("owen_closet", "Open the closet", day < 3 ? "Work shirts. The one with the coffee stain. On the top shelf, behind the comics, a shoebox in Mom's handwriting:\nRAY — DR. AMES — '76.\nYou've never opened it. You've never wanted to." : "The shoebox from the top shelf is on the floor. The lid is off.\nIt's empty. Something was in it this morning. You're sure something was in it.");
        ex("lily_door", "Look at Sarah's drawing", day < 3 ? "Sarah's drawing. Four stick people and a dog. The tallest one is labeled RAY. He's holding a rake.\nIn the corner, very small, three more people she didn't color in." : "The drawing. The tallest one is still holding the rake. You're sure he was smiling before.\nThe three small people in the corner are colored in now. Black. Pressed so hard the crayon broke.");
        ex("couch", "Look at the couch", "There's a dent in the cushion where Dad sits. It's shaped exactly like him. Thirteen years of the same news at the same hour.");
        ex("pegboard", "Look at Dad's tools", day < 2 ? "Dad's tools. Every one has its outline drawn in marker, so he knows when something's missing.\nOn the shelf above: a coffee can of kitchen matches. Taped to the lid, in Dad's block capitals: COUNT THESE." : "Dad's tools, each one inside its outline. The coffee can of matches is lighter than it was.\nThe tape on the lid says COUNT THESE. Under it, smaller, older: 47.");
        ex("owen_bed", "Make the bed", day < 3 ? "You pull the blanket up. It's not really made. It's fine." : "You pull the blanket up. There are leaves under it. Red ones. Dry.\nYou put the blanket back down.");
        ex("stove", "Look at the stove", "The front left burner clicks three times before it catches. It's been like that for years. Mom won't let anyone fix it.\nShe says she likes knowing it's on.");
        ex("parents_door", "Look at Mom and Dad's door", "Their door. Dad works nights, so it's closed most mornings. It's closed most nights, too.\nIt has a lock on the inside. You don't remember them putting it in. You remember the sound of it.");
        ex("mailbox", "Check the mail", "Empty. The mail doesn't come until noon.");
        ex("counter", "Look at the counter", day < 3 ? "The coffee maker. The cereal. Mom's mortar and pestle, washed and drying upside down. She uses it every morning. You've never asked for what." : "Behind the coffee can, pushed to the back: an orange pill bottle.\nMERCER, RAYMOND.  DR. R. AMES.  CRUSH INTO FOOD. ONCE DAILY.\nThe label has been reprinted so many times the pharmacy stopped printing the date.", new Opt { pri = .2 });
        G.on("bath_mirror", "Brush your teeth", async () => {
            G.faceDir(2.35, 0);
            P.pitch = .05;
            await note(pick(new[] {
                "You look tired.",
                "You look tired. There's a little blood in the sink.",
                "You look tired. You look like you didn't sleep.",
                "You brushed too hard. Your gums are bleeding. You keep brushing.",
                "The man in the mirror finishes a second after you do." }, day - 1, "You."));
            G.on("bath_mirror", "Look in the mirror", () => note(day < 4 ? "You." : "You. Probably."));
        }, new Opt { scrub = 1.4, tool = "brush", sound = "rub", sndEvery = .25 });
        var tv = G.tvs["living"];
        var chans = pick(new[] { new[] { new[] { "news", "Channel 2, local news: “—the county reminds residents that leaf burning remains prohibited inside town limits—”" }, new[] { "game", "Channel 4: a game show. A contestant wins a dinette set. The audience claps for a long time." }, new[] { "sitcom", "Channel 7: a sitcom. Laugh track." }, new[] { "static", "Channel 3: static. Just static." } }, new[] { new[] { "news", "Channel 2: the same leaf-burning story. Word for word." }, new[] { "game", "Channel 4: the same contestant wins the same dinette set." }, new[] { "sitcom", "Channel 7: the sitcom. The laugh track comes in a beat early." }, new[] { "static", "Channel 3: static." } }, new[] { new[] { "night", "Channel 2: the leaf story again. The anchor reads it to the end, smiles, and says, “Good night, Ray.”" }, new[] { "gameEmpty", "Channel 4: the contestant's podium is empty. The host waits." }, new[] { "sitcomEmpty", "Channel 7: the sitcom set is a kitchen. Your kitchen. Same table. No actors.\nThe laugh track plays over the empty set." }, new[] { "text", "Channel 3: static. Then, for one second, white text." } }, new[] { new[] { "news", "Channel 2: rain totals. A reporter in a yellow coat stands next to a flooded ditch on Route 9." }, new[] { "gameEmpty", "Channel 4: the empty podium. The audience is still clapping." }, new[] { "sitcomEmpty", "Channel 7: your kitchen again. One of the chairs has been pulled out." }, new[] { "text", "Channel 3: white text in the static.", "STAND AT|THE DOOR" } }, new[] { new[] { "stare", "Channel 2: the anchor isn't reading anything. She's just looking at you." }, new[] { "static", "Channel 4: static." }, new[] { "static", "Channel 7: static." }, new[] { "text", "Channel 3.", "GO SEE|HER" } } }, day - 1, new[] { new[] { "static", "Static." } });
        var ch = -1; var onThree = 0.0; var clashed = false;
        G.on("tv_living", "Change the channel", async () => {
            ch = (ch + 1) % chans.len();
            A.click();
            tv.set(chans[ch][0], chans[ch].Length > 2 ? chans[ch][2] : null);
            onThree = 0;
            var isStatic = chans[ch][0] == "static" || chans[ch][0] == "text";
            A.@static(isStatic);
            if (chans[ch][0].StartsWith("sitcom")) A.laugh();
            await note(chans[ch][1]);
            if (day == 2 && ch == 0) {
                tv.set("stare");
                await note("The anchor stops talking. She looks into the camera for four seconds.");
                tv.set("news");
            }
            if (!isStatic) A.@static(false);
        }, new Opt { pri = .6 });
        G.map.updates.push(dt => {
            if (ch < 0) return;
            var isStatic = chans[ch][0] == "static" || chans[ch][0] == "text";
            if (!G.inZone("living")) {
                if (isStatic) A.@static(false);
                return;
            }
            if (day == 2 && isStatic && !clashed) {
                onThree += dt;
                if (onThree > 10) {
                    clashed = true;
                    A.clash();
                }
            }
        });
    }

    void blinkMachine() {
        var m = G.map;
        m.blinking = true;
        m.updates.push((dt, t) => {
            if (m.blinking) m.machineLight.visible = (t % 1) < .5;
        });
    }

    void stopMachine() {
        G.map.blinking = false;
        G.map.machineLight.visible = false;
    }

    void placeRusty(bool atFence) {
        G.spawn("rusty", C.rusty, atFence ? 1.6 : 13.9, atFence ? -9.0 : -1.6, atFence ? PI : 0);
    }

    void setupRake(int day, Func<int, int, Task> onPile = null) {
        var count = 0;
        // the task line keeps count: Rake the yard 2/4
        then(G.waitFor(() => G.tasks["rake"] != null && !G.tasks["rake"].done), () => G.progress("rake", count, 4));
        each(G.map.leafZones, (z, i) => {
            var slow = day == 2 && i == 2;
            G.on("leaves" + (i + 1), "Rake the leaves into a pile", async () => {
                count++;
                G.progress("rake", count, 4);
                A.leafPile();
                if (onPile != null) await onPile(count, i);
                if (count == 4) G.done("rake");
            }, new Opt { scrub = slow ? 4.2 : 2.6, tool = "rake", rake = true, sound = slow ? "rakeLate" : "rake", sndEvery = .45, progress = t => z.set(t) });
        });
    }

    async Task wakeRadio(string[] lines) {
        A.click();
        foreach (var l in lines) await say("WHBK RADIO", l);
    }

    async Task startDay(Opt o) {
        F.day = o.day;
        saveCh(o.key);
        G.clearTasks();
        G.setDay(o.label);
        if (o.chapter != null) await G.card(o.chapter, 2400, o.chapterSub);
        await G.card(o.card, 2400, o.sub);
        await G.load("town", o.spawn ?? "owen_bed", Opt.merge(new Opt { time = "morning", day = o.day }, o.opts));
        A.amb("house");
        houseExamines(o.day);
        A.music("morning", new Opt { day = o.day, restart = true });
        if (o.rain) {
            G.setSky("rain", 1);
            G.setRain(true);
        }
        G.map.setHouseLights(true, .6);
        if (!o.noLie) lieDown();
    }
}
}
