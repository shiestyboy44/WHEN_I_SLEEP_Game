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
    DAY 5 (FRIDAY) — main route
    ====================================================================== */
    async Task day5() {
        await startDay(new Opt { day = 5, key = "day5", label = "FRI  OCT 27 1989", card = "FRIDAY", opts = new Opt { raked = false } });
        G.spawn("carol", C.carol, 7.8, 1.2, PI);
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit").headTrack = true;
        G.spawn("lily", C.lily, 12.5, 5.45, PI, "sit").headTrack = true;
        prop("shoebox", 5.35, 0, 7.8, .1);
        await G.fade(1, 1400);
        G.busy++;
        await wakeRadio(new[] {
            "—down in Miami, the man in the animal masks took the stand yesterday. Asked why he did it, he told the court: “Somebody had to answer the phone.”",
            "—and closer to home: Halbrook police are asking anyone who was near the Ridgeway Plaza on Route 9 late last night to call the station. That number again—" });
        A.radioStatic(1.2);
        G.busy--;
        await getUp();
        ex("owen_desk", "Look at the desk", "Your shoes are by the door. Wet. Mud dried into the laces. You took them off in the dark.\nThere's a darkroom smell on your hands. Vinegar and something under it.");
        G.task("kitchen", "Go to the kitchen.");
        await G.waitZone("kitchen");
        G.done("kitchen");
        G.busy++;
        face("carol");
        if (alive("kessler")) {
            await say("MOM", "(on the phone) ...no, of course. Of course, Joan. Tell him to sit down. Okay.");
            await note("She hangs up. She keeps her hand on the phone.");
            await say("MOM", "That was Joan Kessler. Somebody got into the shop last night. Dave's fine. He's just shaken up.");
            lookAt("ray", -.25);
            await say("DAD", "Ray. You know anything about that?");
            var c = await choose(new[] { "No.", "I don't remember.", "(Say nothing.)" });
            if (c == 1) await say("DAD", "What do you mean you don't remember? It was last night.");
            if (c == 2) await say("DAD", "Ray.");
            await say("MOM", "Frank. Not now.");
            await say("SARAH", "Did the robbers take the pictures?");
            await say("MOM", "(too quickly) Nobody took anything, sweetie.");
            await say("SARAH", "Mr. Patches says somebody just wanted to sit in the dark.");
        }
        else {
            await say("MOM", "(on the phone) ...no, of course. Of course, Joan. You call me the minute— okay. Okay.");
            await note("She hangs up. She keeps her hand on the phone.");
            await say("MOM", "That was Joan Kessler. Dave didn't come home last night.");
            lookAt("ray", -.25);
            await say("DAD", "Ray. You were there at close. Was he okay?");
            var c = await choose(new[] { "He was fine.", "I don't remember.", "(Say nothing.)" });
            if (c == 1) await say("DAD", "What do you mean you don't remember? It was last night.");
            if (c == 2) await say("DAD", "Ray.");
            await say("MOM", "Frank. Not now.");
            await say("SARAH", "Is Mr. Kessler lost?");
            await say("MOM", "(too quickly) He's just late, sweetie. People are late.");
            await say("SARAH", "Ray is late all the time and he still comes home.");
        }
        G.busy--;
        G.task("bus", "Go to work.");
        G.on("carol", "Talk to Mom", () => say("MOM", "Go in. See if Tina knows anything. Call me."));
        await takeBus("stop_maple", "sb", null, "", new Opt { hello = "Morning. You hear about the photo place?" });
        await friday_store();
    }

    async Task friday_store() {
        G.setSky("day", 15000);
        // Dave's car, still in the lot (it used to be a black box sunk into the parked car at (64, SZ + 7))
        G.parkedCar(64, SZ + 16.5, PI / 2, "#5a5248");
        prop("police_tape", SX - .3, 0, SZ + 2.25);
        G.solid(SX - .4, SZ + 1.3, SX - .2, SZ + 3.2);
        spawnS("tina", C.tina, -3, 4.5, -PI / 2).anim = "smoke";
        spawnS("ruiz", C.ruiz, -2.2, 1.8, -PI / 2).headTrack = true;
        G.task("store", "Go to the store.");
        await G.waitNear(SX - 3, SZ + 3.5, 6);
        G.done("store");
        var daveOk = alive("kessler");
        if (daveOk) spawnS("kessler", C.kessler, -1.6, 5.9, -PI / 2).headTrack = true;
        G.busy++;
        face("tina");
        if (daveOk) {
            await say("TINA", "Somebody got in last night. Back door. Nothing's missing. Not the till, not the cameras, nothing.");
            await say("TINA", "Dave says his chair was turned around to face the door. That's it. Somebody came in and sat in his chair in the dark.");
            face("ruiz");
            await say("DEPUTY RUIZ", "You Ray Mercer? You work here?");
            await choose(new[] { "Yes.", "Part-time." });
            await say("DEPUTY RUIZ", "Where were you last night, son?");
            var k = await choose(new[] { "Home. Asleep.", "I don't remember.", "(Say nothing.)" });
            if (k == 1) await say("DEPUTY RUIZ", "You don't remember last night.");
            if (k == 2) await say("DEPUTY RUIZ", "Son?");
            face("kessler");
            await say("MR. KESSLER", "(not quite looking at you) Take the day, bud. Go on home.");
            await note("He keeps one hand in his pocket the whole time. On his keys.");
            face("ruiz");
            await say("DEPUTY RUIZ", "Don't leave town, alright? That's just a thing we say.");
        }
        else {
            await say("TINA", "Dave didn't come home. His car was still in the lot this morning. They found the back door open.");
            await say("TINA", "His wife keeps calling the store. I keep letting it ring. I don't know what to say to her.");
            await say("TINA", "And Mike from the Qwik Stop says the dumpster out back was full to the top this morning. It's never full. The truck came at seven, before anybody thought to look.");
            face("ruiz");
            await say("DEPUTY RUIZ", "You Ray Mercer? You work here?");
            await choose(new[] { "Yes.", "Part-time." });
            await say("DEPUTY RUIZ", "When did you last see Mr. Kessler?");
            var k = await choose(new[] { "Five. He told me to go home.", "I don't remember.", "(Say nothing.)" });
            if (k == 1) await say("DEPUTY RUIZ", "Last night. You don't remember last night.");
            if (k == 2) await say("DEPUTY RUIZ", "Son?");
            if (F.OBEYED_OFFICE_D4) {
                await say("DEPUTY RUIZ", "Somebody at the Qwik Stop saw a man in a green flannel by the back door around nine. Raining. Couldn't see a face.");
                await note("You're wearing a green flannel.");
                await say("DEPUTY RUIZ", "(he looks at your shirt, then at your face) Lot of green flannel in this town.");
            }
            await say("DEPUTY RUIZ", "Go on home, son. Don't leave town, alright? That's just a thing we say.");
        }
        await G.walkTo("ruiz", SX - 4.6, SZ + 14.8);
        G.faceTo("ruiz", 64, SZ + 16.5);
        face("tina");
        // over to Dave's car (he used to walk into the parked one)
        await say("TINA", "(when he's out of earshot) Tuesday night I came back for my keys. Ten-thirty. The darkroom light was off.");
        await say("TINA", "You were in there. In the dark. Standing by the developer, facing the wall. I said your name three times.");
        await say("TINA", "You said, “They're almost done.” In this little voice. Like a kid.");
        var t = await choose(new[] { "I don't remember that.", "(Say nothing.)" });
        await say("TINA", t == 0 ? "Yeah. I figured." : "Yeah.");
        await say("TINA", "I didn't tell anybody. I didn't tell Dave. I'm going to tell the deputy now, Ray. I'm sorry. I'm so sorry.");
        await say("TINA", daveOk ? "(quietly) Somebody sat in his chair, Ray." : "(quietly) You were the last one here. Weren't you.");
        G.busy--;
        G.task("bus", "Go home.");
        await takeBus("stop_strip", "nb", null, "", new Opt { riders = false, hello = "...Afternoon." });
        await friday_home();
    }

    async Task friday_home() {
        G.setSky("day", 1);
        if (G.inv.Contains("Mr. Patches")) G.take("Mr. Patches");
        // she came in the night and took him back
        G.spawn("carol", C.carol, 9.0, 1.05, PI);
        G.spawn("lily", C.lily, 2.3, 5.6, PI / 2, "floor");
        G.bear(2.75, 0, 5.3, -PI / 2);
        G.npcs["lily"].headTrack = true;
        await walkHome();
        G.task("mom", "Talk to Mom.");
        await promise(res => once("carol", "Talk to Mom", async () => {
            face("carol");
            await say("MOM", "Why are you home? ...Ray. What happened?");
            await say("MOM", "Why have you been acting so strange? You stand in the yard. You don't eat. You look at your sister like—");
            await note("She doesn't finish.");
            var k = await choose(new[] { "Like what?", "I'm tired, Mom.", "(Say nothing.)" });
            if (k == 0) await say("MOM", "(she shakes her head) Like somebody's telling you something. Like you're listening to somebody I can't hear.");
            else await say("MOM", "Then sleep. Please. Your father's coming home early.");
            await say("MOM", "(she takes your face in both hands, the way she did when you were small) You come to me first. Whatever it is. Before you do anything. You promised me that once. You don't remember. You promised.");
            G.done("mom");
            res();
        }));
        G.on("carol", "Talk to Mom", () => say("MOM", "Go lie down, hon."));
        G.on("lily", "Talk to Sarah", async () => {
            face("lily");
            await say("SARAH", "Do you want to play? Mr. Patches built a fort. It's under my bed. You can't fit.");
            var k = await choose(new[] { "Okay. One cup.", "Not right now, Sarah." });
            if (k == 0) {
                for (var i = 0; i < 3; i++) {
                    A.pour();
                    setTimeout(A.clink, 350);
                    await note("(You pour tea into cup " + (i + 1) + ".)");
                }
                await say("SARAH", "That one's yours. That one's Mr. Patches. That one's for whoever comes.");
                await say("SARAH", "They came last night, you know. They sat right there. The lady said I'm very polite.");
                await say("SARAH", "The man said you're going to come play tonight. Late. He said it's a surprise and I'm not supposed to tell.");
                await say("SARAH", "(whispering) I told. Is that okay? You're not mad?");
                F.PLAYED_LILY_D5 = true;
            }
            else await say("SARAH", "(to the bear) Later. He always says later.");
            G.on("lily", "Talk to Sarah", () => say("SARAH", "Mr. Patches is guarding the fort."));
        });
        G.task("rest", "Lie down.");
        await promise(res => once("owen_bed", "Lie down", async () => {
            G.done("rest");
            res();
        }));
        G.busy++;
        lieDown();
        await sl(2500);
        await G.fade(0, 1500);
        await G.card("CHAPTER 4", 2400, "The House");
        await G.card("6:30 PM", 1600);
        G.setSky("evening", 1);
        G.map.setNight(true);
        standAt(1.7, 10.4, -PI / 2);
        G.spawn("carol", C.carol, 12.5, 3.05, 0, "sit");
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit");
        G.despawn("lily");
        G.spawn("lily", C.lily, 12.5, 5.45, PI, "sit");
        await G.fade(1, 1000);
        G.busy--;
        await say("DAD", "(from the kitchen) Ray. Dinner. Now.");
        G.task("dinner", "Go to dinner.");
        await promise(res => once("table", "Sit down", async () => {
            await dinner(async () => {
                await say("DAD", "Police called. They want to talk to you tomorrow. Just talk.");
                await say("MOM", "Where were you last night, Ray? I heard the back door at two in the morning.");
                var k = await choose(new[] { "Asleep.", "I don't know.", "(Say nothing.)" });
                await say("DAD", pick(new[] { "Asleep. Your shoes are soaked through. Asleep.", "You don't know. You don't know where you were.", "Look at me. Ray. Look at me." }, k, null));
                await say("DAD", "I don't know who you are lately. I look at you and I don't—");
                await say("MOM", "Frank.");
                await say("DAD", "(he puts his fork down) I was going to take you out to Tillery tomorrow. Just us. I had some things to tell you. Things we should have told you a long time ago.");
                await say("DAD", "I'll still tell you. When this is done. I swear to God, Ray.");
                await say("SARAH", "(small) Can Ray tuck me in tonight?");
                await note("Nobody answers her.");
                await say("MOM", "(finally) ...Not tonight, sweetie.");
            }, new[] { "ray", "carol", "lily" }, new Opt { col = "#6a6a62", n = 3, width = .13, drift = .3, label = "It's grey. Everything on the plate is grey. Eat.", onBite = k => {
                if (k == 2) A.gag();
            } });
            G.done("dinner");
            res();
        }));
        each(new[] { "ray", "carol", "lily" }, G.despawn);
        G.setSky("deepnight", 8000);
        await note("Everyone goes to bed early. Nobody says goodnight.");
        await friday_night();
    }

    async Task friday_night() {
        G.spawn("lily", C.lily, 2.3, 5.6, PI / 2, "floor");
        G.bear(2.75, 0, 5.3, -PI / 2);
        each(G.map.houseLights, s => s.on = false);
        G.map.houseLights[3].on = true;
        G.map.houseLights[3].intensity = .5;
        G.task("wrong5", "go see her", new Opt { wrong = true });
        G.on("owen_bed", "Go to sleep", () => note("You lie down. You get back up. You can't."));
        G.on("parents_door", "Knock", () => note("You raise your hand. You don't knock."));
        await G.waitZone("lily");
        G.busy++;
        face("lily");
        P.pitch = -.4;
        await note("Sarah's on the floor in her nightgown, talking to Mr. Patches. The tea set is out.");
        await say("SARAH", "Ray! I'm not asleep. Don't tell.");
        G.busy--;
        await promise(res => once("lily", "Sit with her", () => res()));
        G.busy++;
        sitAt(3.3, 5.5, 2.3, 5.6, .8);
        A.amb("quiet");
        await say("SARAH", "Mr. Patches, this is Ray. He's my brother. He's sad.");
        G.post.uWobble.value = .3;
        await say("MR. PATCHES", "Hello, Ray.");
        await say("SARAH", "(giggles) He never talks to anybody but me.");
        G.post.uTint.value.set(1, .85, .85);
        G.fov = 64;
        await say("MR. PATCHES", "She knows. She's always known what you are.");
        await say("SARAH", "(yawning) I'm gonna close my eyes. Just for a second. You can stay. You can guard the fort.");
        G.done("wrong5", "keep");
        for (var i = 0; i < 4; i++) {
            A.heart();
            G.post.uTint.value.set(1, .85 - i * .04, .85 - i * .04);
            await sl(800);
        }
        G.cut();
        A.amb("none");
        G.post.uTint.value.set(1, 1, 1);
        G.post.uWobble.value = 0;
        G.fov = 70;
        G.busy = 0;
        await sl(2200);
        await bearDream();
    }

    /* ---------- FRIDAY NIGHT, DREAMING: the bear at the end of the hall ---------- */
    async Task bearDream() {
        await G.load("d2", "bed", new Opt());
        A.amb("hall");
        G.post.uTint.value.set(1.15, .72, .72);
        G.post.uWobble.value = .4;
        G.breath.value = .55;
        G.post.uPulse.value = .4;
        G.post.uChroma.value = .9;
        P.pos.set(6, 0, 10.4);
        P.yaw = 0;
        P.pitch = 0;
        G.eye = 1.62;
        // at the end of the hall, under one bulb: Mr. Patches, as big as she is
        var big = G.bear(6, 0, -37.4, 0);
        big.setScale(5.5);
        G.lightSrc(6, 2.4, -36, 0xffd0c0, 1.2, 7);
        G.spawn("woman", C.woman, 5.45, -33.6, PI * .85).anim = "still";
        G.speedMul = .75;
        var hb = setInterval(() => {
            if (G.map.name == "d2") A.heart();
        }, 1400);
        await G.fade(1, 2000);
        G.task("wrong8", "say goodnight to him", new Opt { wrong = true });
        await G.waitNear(6, -34.8, 2.6);
        G.busy++;
        lookAt("woman", -.05);
        await say("THE WOMAN", "There he is. She tells him everything, you know. Every night. Every little thing you do.");
        await say("THE WOMAN", "Go on, sweetheart. Say goodnight to him. Then everyone in this house can finally rest.");
        G.lookEase(6, -37.4, .05, 1200);
        await sl(900);
        await say("MR. PATCHES", "(in Sarah's voice) Ray? Are you mad at me?");
        G.busy--;
        await promise(res => once("bigbear", "Pick him up", () => res(), new Opt { at = () => (new Pt { x = 6, z = -37.4, r = 3.2 }), pri = 2 }));
        G.busy++;
        G.lockMove = true;
        G.fov = 58;
        G.post.uNoise.value = .08;
        G.roll = .05;
        await say("MR. PATCHES", "(in Sarah's voice) Ray? Your face is doing a thing.");
        G.lockLook = true;
        for (var i = 0; i < 6; i++) {
            A.heart();
            G.post.uNoise.value += .05;
            G.fov -= 2;
            await sl(650);
        }
        clearInterval(hb);
        G.cut();
        A.amb("none");
        G.done("wrong8", "keep");
        await sl(6000);
        G.busy = 0;
        await afterBear();
    }

    async Task afterBear() {
        await G.load("town", "lily_room", new Opt { time = "deepnight", day = 5, noTraffic = true });
        A.amb("quiet");
        G.map.setNight(true);
        G.map.setHouseLights(false);
        G.setDay("FRI  NIGHT");
        G.clearTasks();
        // Mr. Patches, torn open. Stuffing everywhere. The bed is behind you.
        G.bear(3.7, 0, 6.1, 1.2, true);
        prop("stuffing", 3.7, 0, 6.1);
        each(G.map.cups, (c, i) => {
            c.rotation.z = PI / 2;
            c.position.y -= .01;
            c.position.x += i * .1;
        });
        G.lightSrc(4.6, 1.2, 5.5, 0x8090a0, .5, 4);
        standAt(2.6, 6.0, -PI / 2);
        P.pitch = -.95;
        G.lockLook = true;
        G.lockMove = true;
        G.busy++;
        await G.fade(1, 3500);
        await sl(2000);
        await note("Mr. Patches is torn open. Stuffing on the rug like snow.");
        await sl(900);
        await note("There's stuffing in your hands. Under your fingernails.");
        await sl(1400);
        await note("The bed is behind you. You don't turn around.\nYou can't make yourself turn around.");
        await sl(1500);
        A.creak();
        await sl(900);
        await say("DAD", "(from the other room) Sarah? ...Ray? What was that?");
        // Mom, in the doorway. She doesn't look at you. She looks past you.
        var mom = G.spawn("carol", C.carol, 6.2, 7.6, -PI / 2);
        await G.walkPath("carol", new[] { new double[] { 6.0, 5.6 }, new double[] { 5.3, 5.6 } }, 1.4);
        G.faceTo("carol", .6, 4.6);
        G.lookEase(5.3, 5.6, -.1, 1400);
        await sl(1500);
        await note("Mom is in the doorway. She isn't looking at you.\nShe's looking past you. At the bed.");
        await sl(900);
        A.scream();
        await sl(1700);
        G.cut();
        A.amb("none");
        G.despawn("carol");
        await sl(2500);
        await tvDream();
    }

    /* ---------- THE TV: everyone's so tired ---------- */
    async Task tvDream() {
        G.map.setHouseLights(false);
        G.map.houseLights[1].on = true;
        G.map.houseLights[1].color.set(0xff3020);
        G.map.houseLights[1].intensity = .5;
        G.post.uTint.value.set(1.2, .7, .7);
        G.post.uWobble.value = .35;
        G.breath.value = .4;
        G.post.uChroma.value = 1;
        // on Channel 7: your kitchen. Mom and Dad at the table. The laugh track.
        var tv = G.tvs["living"];
        tv.set("sitcom");
        standAt(9.0, 10.4, -PI / 2);
        G.eye = 1.15;
        P.pitch = -.08;
        G.lockLook = false;
        G.lockMove = false;
        G.speedMul = 0;
        G.spawn("woman", C.woman, 7.75, 11.1, -PI / 2 + PI, "sit").anim = "still";
        G.npcs["woman"].p.g.rotation.y = PI / 2;
        G.spawn("man", C.man, 12.0, 8.9, -PI / 2).anim = "still";
        var laughing = true;
        var lt = setInterval(() => {
            if (laughing) A.laugh();
        }, 3200);
        A.laugh();
        await G.fade(1, 2000);
        await sl(1500);
        await say("THE WOMAN", "Look at them. Laughing. They'll never stop looking at you like that now. Not after tonight.");
        await say("THE MAN", "You can't take it back, Ray. You can only turn it off.");
        await say("THE MAN", "(in your father's exact voice) Up is on. Down is off. That's the whole thing.");
        await say("THE WOMAN", "Turn them off, sweetheart. It's so late. Everybody's so tired.");
        G.task("wrong9", "turn them off", new Opt { wrong = true });
        G.busy = 0;
        await promise(res => once("tv_living", "Turn it off", () => res(), new Opt { r = 4.5, pri = 2 }));
        G.busy++;
        A.click();
        tv.set("off");
        laughing = false;
        clearInterval(lt);
        G.done("wrong9", "keep");
        await sl(2500);
        G.cut();
        each(new[] { "woman", "man" }, G.despawn);
        await sl(5000);
        // after: the quiet house
        G.post.uTint.value.set(1, 1, 1);
        G.post.uWobble.value = 0;
        G.breath.value = 0;
        G.post.uChroma.value = .2;
        G.map.houseLights[1].on = false;
        G.map.shutDoor("door_lily");
        G.map.shutDoor("door_parents");
        standAt(10.6, 8.2, -PI / 2);
        G.eye = 1.62;
        G.speedMul = 1;
        A.offhook(true);
        await G.fade(1, 3000);
        await note("The house is so quiet.");
        await note("The phone is hanging by its cord. Somebody was dialing. The tone goes on and on.");
        await note("Their door is open. It's dark in there.\nYou don't go in.");
        if (alive("dad")) await note("Somebody in there is still breathing.");
        G.busy = 0;
        ex("parents_door", "Look at their door", "You don't go in.");
        ex("phone", "Look at the phone", "Two digits. Nine. One.");
        G.task("flee", "Get out. The back door. Through the yard. The gate.");
        G.map.backGate.visible = false;
        G.map.backGate.col.off = true;
        setTimeout(() => A.siren(true), 9000);
        await G.waitFor(() => P.pos.z < -10.3 || (P.pos.z < 0 && (P.pos.x < -.5 || P.pos.x > 24.5)));
        A.offhook(false);
        G.done("flee");
        await nowhere(true);
    }
}
}
