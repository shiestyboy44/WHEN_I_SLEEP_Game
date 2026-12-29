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
    CHAPTER 2 — DAY 3 (WEDNESDAY)
    ====================================================================== */
    async Task day3() {
        F.INSTRUCTION_BREAKFAST = true; F.INSTRUCTION_KEY = true;
        await startDay(new Opt { day = 3, key = "day3", label = "WED  OCT 25 1989", chapter = "CHAPTER 2", chapterSub = "The Visitors", card = "WEDNESDAY", opts = new Opt { leaves1 = true, leaves2 = true, abRakeOnGrass = true } });
        G.spawn("carol", C.carol, 10.8, 1.15, PI).anim = "stir";
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit").headTrack = true;
        G.spawn("lily", C.lily, .6, 4.6, PI / 2, "sit");
        placeRusty(false);
        townLife(3);
        for (var i = 0; i < 9; i++) prop("leaf", 1.4 + i * .35, .012, 10.1 - i * .25 + Math.random() * .2, i);
        G.busy++;
        P.pos.set(1.7, 0, 10.4);
        G.lockMove = true;
        G.eye = 1.62;
        P.eye = 1.62;
        P.yaw = -PI / 2;
        P.pitch = -1.15;
        await G.fade(1, 1200);
        await sl(2800);
        P.pitch = 0;
        A.click();
        await say("WHBK RADIO", "—in national news. Down in Miami, the trial of the man the papers are calling the Animal Mask Killer opens this morning. October twenty-fifth.");
        await say("WHBK RADIO", "Prosecutors say he went out in a letterman jacket and a rubber animal mask, a different animal every night.");
        await say("WHBK RADIO", "His lawyers say he was getting phone calls. Messages on his answering machine, telling him where to go. He says he doesn't remember most of it.");
        await say("WHBK RADIO", "Strange world, folks. Lock your doors.");
        A.radioStatic(.5);
        await sl(600);
        await say("WHBK RADIO", "—and that's 6:47 here on WHBK. Cool and clear, highs in the mid-fifties. Rain coming Thursday, so if you haven't got those leaves up—");
        A.radioStatic(1.8);
        await sl(1900);
        await say("WHBK RADIO", "—you already did it.", new Opt { speed = 70 });
        G.lockMove = false;
        G.busy--;
        G.task("wrong1", "don't eat what she gives you", new Opt { wrong = true });
        ex("sill_leaf", "Look at the windowsill", "Two red leaves on the sill now.");
        await G.waitZone("kitchen");
        G.busy++;
        lookAt("ray", -.25);
        await say("DAD", "Why were you standing in the yard last night?");
        var c = await choose(new[] { "I wasn't.", "Couldn't sleep.", "What time?" });
        await say("DAD", pick(new[] {
            "Ray. I saw you from the truck. You were by the back fence. In your socks.",
            "In your socks. At four in the morning. Staring at the fence like it owed you money.",
            "Four. Little after. I pulled in and you were just standing there." }, c, null));
        face("carol");
        await say("MOM", "(lightly, too lightly) He used to sleepwalk. Remember? When he was little. We found him in the bathtub once. And that time in the—");
        await say("DAD", "Carol.");
        await note("It's the first time you've ever heard him say her name like that. The way she says his.");
        await say("DAD", "(back to his eggs) He's not little.");
        if (F.GARAGE_LIGHT_LEFT_ON) await say("DAD", "And the garage light. Again. I watched you put the bulb in, Ray. You can screw a bulb in but you can't flip a switch.");
        G.npcs["carol"].anim = null;
        await G.walkTo("carol", 10.3, 3.3);
        G.faceTo("carol", 11.5, 4.75);
        var plate = prop("plate_food", 11.5, .76, 4.75);
        await say("MOM", "Here. Real breakfast. Eggs and toast. You need it.");
        await note("Behind her, on the counter, the little stone cup and its pestle. Rinsed. Still wet.");
        G.task("breakfast", "Eat breakfast.");
        var e = await choose(new[] { "(Eat.)", "I'm not hungry." });
        if (e == 0) {
            sitAt(11.5, 5.45, 11.5, 4.75);
            P.pitch = -.55;
            var bites = 0;
            await eat(new Opt { n = 5, width = .2, drift = .18, label = "Eat it. She's watching you eat it.", onBite = _ => {
                bites++;
                if (bites == 3) G.whisper("What does she grind up in that little stone cup, sweetheart?", 3200);
            } });
            standAt(10.4, 4.4, PI / 2);
            await note("You eat. It's good. It's always good.\nThere's a bitterness under the eggs. There always has been. You thought that was just what eggs tasted like.");
            G.done("wrong1", "hard");
            F.DEFIED_WOMAN_D3 = true;
        }
        else {
            await say("MOM", "(too quickly) Just the toast, then. Half the toast. Hon.");
            var e2 = await choose(new[] { "(Say nothing.)", "I said I'm not hungry." });
            await say("MOM", "(beat) Okay.");
            plate.visible = false;
            await G.walkTo("carol", 8.0, 1.2);
            G.faceTo("carol", 8.0, 0);
            A.drag();
            await note("She scrapes the plate into the trash. Slowly. All of it. She keeps her back to you.");
            lookAt("ray", -.25);
            await sl(900);
            await note("She looks at Dad. Dad has stopped eating. Neither of them looks at you.");
            lookAt("carol", -.1);
            await say("MOM", "Okay.");
            G.lockLook = true;
            await sl(3600);
            G.lockLook = false;
            G.done("wrong1", "fade");
            F.OBEYED_WOMAN_D3 = true;
        }
        G.done("breakfast");
        G.busy--;
        G.on("carol", "Talk to Mom", () => say("MOM", e == 0 ? "Go on, you'll miss the early bus. You've got the opening. (she touches your hair, quick, like checking for a fever)" : "Dave's expecting you. Go on.\n(She's writing a list. You can't see what's on it. She turns it over when you look.)"));
        G.on("ray", "Talk to Dad", () => say("DAD", e == 0 ? "Lock the gate. I mean it." : "Lock the gate. (beat) And eat something at work. Bud. Please."));
        G.on("lily", "Talk to Sarah", () => say("SARAH", "I'm not playing right now. I'm thinking.\n(whispering) Mr. Patches heard the gate last night. He says it was you. He says you didn't have your shoes."));
        G.task("rake", "Rake the leaves.");
        setupRake(3, async (n, i) => {
            if (n == 2) G.whisper(e == 0 ? "You ate it. Good boy." : "You saw how they looked at each other.");
        });
        G.on("abernathy_door", "Knock", async () => {
            if (P.pos.z < 12.5) standAt(-8, 12.6, 0);
            A.knock();
            await sl(2600);
            G.spawn("abernathy", C.abernathyDoor, -8, 11.4, 0).p.g.position.y = .14;
            face("abernathy");
            await say("MRS. ABERNATHY", "Oh, Ray. I didn't hear you. Harold's sleeping, so.");
            await note("Behind her, on the kitchen table: two cups of coffee. One of them full, with a skin on it.");
            await say("MRS. ABERNATHY", "(pause) Did you need something? You look like Harold did. That last fall.");
            await say("MRS. ABERNATHY", "He'd stand at the window at night looking at the yard. Like it was about to say something to him.");
            var k = await choose(new[] { "What did it say?", "Your rake's on the lawn." });
            if (k == 0) await say("MRS. ABERNATHY", "Hm? Oh, honey. I don't know what I'm saying today. I keep setting out two cups.");
            else {
                await say("MRS. ABERNATHY", "Is it? I dropped it. I looked up and there was a little boy standing in my yard. In blue pajamas. Holding some kind of stuffed animal.");
                await say("MRS. ABERNATHY", "Then there wasn't. (she laughs, a little) Getting old.");
            }
            G.despawn("abernathy");
            G.off("abernathy_door");
        });
        await G.waitTasks(new[] { "rake" });
        G.task("bus", "Catch the bus on Route 9.");
        await takeBus("stop_maple", "sb", new[] { "rake" }, "The leaves.");
        await work3();
    }

    async Task work3() {
        spawnS("kessler", C.kessler, 5.2, 3.0, -PI / 2).headTrack = true;
        spawnS("tina", C.tina, 8.2, 6.7, PI / 2);
        G.setSky("day", 20000);
        await workArrive(async () => {
            await say("MR. KESSLER", "Bud. Morning. Let's have a good one, huh? Fresh start.");
        }, new Opt { label = "Open the store." });
        G.task("wrong2", "take the key", new Opt { wrong = true });
        G.task("register", "Open the register.");
        G.on("register", "Open the register", async () => {
            G.faceDir(SX + 3.6, SZ + 2.5);
            P.pitch = -.35;
            await G.timing(new Opt { label = "Hit the drawer with the side of your hand", n = 2, width = .16, speed = 3.2, onHit = _ => A.thud() });
            await note("It opens on the second hit. Mr. Kessler watches you do it. He doesn't say anything.");
            G.done("register");
        });
        G.on("kessler", "Talk to Mr. Kessler", () => say("MR. KESSLER", "Fresh start, bud."));
        G.on("tina", "Talk to Tina", () => say("TINA", "I'm supposed to be off today. My thing got cancelled. Don't ask."));
        ex("keyhook", "Look at the key ring", "Mr. Kessler's keys. He's standing right there.");
        await G.waitTasks(new[] { "register" });
        await customer("halloran", C.halloran, async () => {
            await note("Mrs. Halloran. Back to collect the right prints.");
            await say("MRS. HALLORAN", "(polite) You're the one who mixed them up.");
            await G.walkTo("kessler", SX + 4.4, SZ + 3.4);
            G.faceTo("kessler", SX + 2.9, SZ + 2.5);
            await say("MR. KESSLER", "(hand on your shoulder) He is, he is. My fault for training him. He's still learning. Aren't you, bud. Twenty-two and still learning.");
            A.laugh();
            await note("He laughs. Mrs. Halloran laughs.");
            await sl(400);
            G.whisper("He talks to you like a dog.");
            await sl(2600);
        });
        await walkS("kessler", new[] { new double[] { 5.2, 10.7 }, new double[] { 8.4, 10.7 }, new double[] { 8.4, 8 } });
        G.task("sort", "Sort the pickup drawer.");
        bool? tookKey = null;
        G.on("keyhook", "Look at the key ring", async () => {
            await note("The ring of keys on the hook. Store. Office. Back door. Something tiny for a padlock.");
            var k = await choose(new[] { "(Take the office key.)", "(Leave it.)" });
            if (k == 0) {
                tookKey = true;
                G.map.keyring.scale.set(1, .8, .8);
                G.give("Office Key");
                G.done("wrong2", "fade");
            }
            else tookKey = false;
            G.off("keyhook");
            await walkS("tina", new[] { new double[] { 8.4, 10.7 }, new double[] { 6, 10.7 }, new double[] { 6, 8.5 } });
            face("tina");
            await say("TINA", "You okay? You've been staring at the key hook for like a full minute.");
            await choose(new[] { "Spaced out.", "I'm fine." });
            await say("TINA", "Okay. (beat) You're kind of freaking me out, Ray.");
            walkS("tina", new[] { new double[] { 6, 10.7 }, new double[] { 8.2, 10.7 }, new double[] { 8.2, 6.7 } });
        });
        G.on("drawer", "Sort the pickup drawer", async () => {
            await sortDrawer(new[] { "STEINER", "DORSEY", "ABBOTT", "MERCER", "FISK", "HALLORAN", "WHITFIELD" });
            await note("Abbott. Dorsey. Fisk. Halloran.\nMercer.\nYou don't remember that one being in the pile.");
            await note("The name is in your handwriting. The phone number is the house.");
            await say("TINA", "(from the back, too casual) Oh. That's the night-drop roll. I put your name on it. Because of the phone number.");
            await say("TINA", "(beat) I didn't look at them. Much.");
            await note("Inside are three prints.\n1. The back yard at night, from the back porch. The flash has turned the grass white.\n2. The same shot, closer to the back fence.");
            await note("3. Closer. Someone is standing at the back fence in his socks, facing the trees. Facing the way the old Pruitt place is.\nIt's you. You're holding the camera in the picture. Both hands.");
            await note("Nobody took this picture.");
            G.give("Photos (3)");
            G.done("sort");
        });
        await G.waitTasks(new[] { "sort" });
        G.task("close", "Count the register and finish the shift.");
        await promise(res => G.on("register", "Count the drawer", async () => {
            G.done("close");
            res();
        }, new Opt { hold = 3 }));
        if (tookKey != true) {
            F.DEFIED_MAN_D3 = true;
            G.done("wrong2", "hard");
        }
        else F.OBEYED_MAN_D3 = true;
        await fiveOClock(async () => {
            spawnS("kessler", C.kessler, 5.2, 3.0, -PI / 2);
            face("kessler");
            await say("MR. KESSLER", "Okay, bud. Go home. Get some sleep. You look like hell.");
        });
        await qwik(3);
        await evening3();
    }

    async Task evening3() {
        G.spawn("carol", C.carol, 10.8, 1.15, PI).anim = "stir";
        G.spawn("lily", C.lily, .6, 4.6, PI / 2, "sit");
        G.bear(.75, .5, 4.9, PI / 2);
        each(new[] { "jogger", "kidpark" }, G.despawn);
        G.map.swingK = 0;
        await walkHome();
        G.on("carol", "Talk to Mom", () => say("MOM", "Your sister's been asking for you. Go say hi. Dinner's in ten."));
        G.task("lily", "Check on Sarah.");
        G.on("lily", "Talk to Sarah", async () => {
            face("lily");
            await note("Sarah's sitting on her bed, not playing. Mr. Patches is in her lap, facing you, like she put him there on purpose.");
            await say("SARAH", "Mr. Patches says you were in my room last night.");
            var k = await choose(new[] { "I wasn't, Sarah.", "What did I do?" });
            await say("SARAH", k == 0 ? "You were at the door. He saw you. You were just standing there with your hand on the frame." : "Nothing. You just stood there. And then you said a word but it wasn't a real word. It sounded like a barn.");
            await say("SARAH", "The lady was with you. She said you were sleepwalking and I shouldn't wake you up, because you could get confused.");
            if (!F.PLAYED_LILY_D1 && !F.PLAYED_LILY_D2) await say("SARAH", "You don't want to play with me anymore. You always say later. Later is a lie word.");
            else await say("SARAH", "You can still come to the party. You have your same cup. Mr. Patches says it's okay. He says he's not scared of you.");
            await say("SARAH", "(very quietly) I'm a little scared of you.");
            G.done("lily");
            G.on("lily", "Talk to Sarah", () => say("SARAH", "I'm going to sleep with the light on. Mom said it's okay.\nMom sleeps with hers on too. I checked."));
        });
        await G.waitTasks(new[] { "lily" });
        G.task("dinner", "Sit down for dinner.");
        await promise(res => once("table", "Sit down", async () => {
            await dinner(async () => {
                await note("Dinner is quiet. Dad left early for his shift. His chair is pushed in all the way, which he never does.");
                if (F.OBEYED_WOMAN_D3) {
                    await say("MOM", "I made the soup you like. The one from when you were little and sick.");
                    await say("MOM", "(beat) You don't have to eat it.");
                    await note("She sits very still and watches the spoon in your hand.");
                }
                else await say("MOM", "Your dad's just worried. He doesn't know how to say it, so he says it about light bulbs. And gates. And the dog.");
                await say("MOM", "(to herself, almost) Thirteen years. You'd think you'd stop listening for it.");
                var k = await choose(new[] { "For what?", "(Say nothing.)" });
                if (k == 0) await say("MOM", "(brightly, much too brightly) For the kettle. I always think I hear the kettle.");
                await say("SARAH", "(quietly) Can I be excused?");
            }, new[] { "carol", "lily" }, F.OBEYED_WOMAN_D3 ? new Opt { after = true, col = "#b8a060", n = 4, width = .14, drift = .25, label = "The soup. You don't have to eat it. Eat it anyway.", onBite = k => {
                if (k == 2) A.gag();
            } } : new Opt { col = "#b8a060", n = 3, label = "Eat the soup" });
            G.done("dinner");
            res();
        }));
        G.despawn("lily");
        G.spawn("lily", C.lily, .6, 4.6, PI / 2, "sit");
        G.spawn("carol", C.carol, 9.6, 1.05, PI).anim = "stir";
        G.on("carol", "Talk to Mom", () => say("MOM", "Leave your plate. I've got it."));
        G.setSky("night", 9000);
        blinkMachine();
        G.task("machine", "Check the answering machine.");
        await promise(res => once("phone", "Play the message", async () => {
            A.beep();
            stopMachine();
            await say("MR. KESSLER (MACHINE)", "Ray, it's Dave. Inventory's off on the Fuji. Probably nothing. Call me back.");
            if (F.OBEYED_MAN_D3) {
                await say("MR. KESSLER (MACHINE)", "And, uh. My office key's off the ring. The spare. Don't suppose you saw it.");
                await sl(1600);
                await say("MR. KESSLER (MACHINE)", "Okay.");
            }
            await say("MR. KESSLER (MACHINE)", "(after a while) Tina showed me some prints. Your back yard. I'm not— Just call me, bud. Or have your dad call me.");
            A.click();
            await sl(900);
            A.beep();
            await say("", "A second message. No voice. Just breathing, slow, like someone asleep holding the phone. And a radio in the room, very far away:");
            await say("WHBK RADIO", "“...leaf burning remains prohibited inside town limits...”", new Opt { speed = 40 });
            await note("Under it, so quiet you could be imagining it, a child, whispering:\n“Come get me.”");
            await note("The machine says the message was left at 6:47 this morning.");
            A.click();
            G.done("machine");
            ex("phone", "Look at the machine", "No new messages.");
            res();
        }));
        G.task("bed", "Go to bed.");
        await promise(res => once("owen_bed", "Go to sleep", async () => {
            G.done("bed");
            res();
        }));
        await sleepNow(sleepwalkFire);
    }

    /* ---------- WEDNESDAY NIGHT: the leaves (the dream gets out) ---------- */
    async Task sleepwalkFire() {
        await G.load("town", "front_walk", new Opt { time = "deepnight", day = 3, noTraffic = true, raked = true });
        A.amb("night");
        G.map.setNight(true);
        G.map.setHouseLights(false);
        G.setDay("");
        each(G.map.houses.Values, h => h.setLit("dark"));
        G.post.uTint.value.set(1.08, .9, .84);
        G.post.uWobble.value = .25;
        G.post.uChroma.value = .7;
        G.breath.value = .2;
        var mh = G.map.houses["muldoon"];
        // every pile you raked this week, against his porch
        var piles = new[] { prop("leaf_heap", 32.6, 0, 12.5, 0, 1.3), prop("leaf_heap", 34.0, 0, 12.9, 1, 1.5), prop("leaf_heap", 35.5, 0, 12.4, 2, 1.2), prop("leaf_heap", 33.2, 0, 13.8, 3, .9) };
        P.pos.set(9.2, 0, 22.4);
        P.yaw = -PI / 2;
        G.eye = 1.62;
        P.pitch = 0;
        await G.fade(1, 2200);
        G.busy++;
        await note("You're standing in the street in your socks. The asphalt is cold through them.");
        await note("You don't remember the front door.");
        G.busy--;
        G.spawn("man", C.man, 30.5, 23, -PI / 2).anim = "still";
        G.task("fire1", "go to mr. muldoon's", new Opt { wrong = true });
        await G.waitNear(30.5, 23, 3.6);
        G.busy++;
        face("man");
        await say("THE MAN", "Mrs. Abernathy's husband used to say you rake toward the house. So the wind does half the work.");
        G.lookEase(34, 13, -.15, 1100);
        await sl(1200);
        await say("THE MAN", "You raked all week. Every pile. Look where they ended up.");
        await note("Every pile you raked this week is heaped against Mr. Muldoon's porch. You don't remember carrying them. Your hands are full of leaf dust.");
        await say("THE MAN", "He saw whose matches, Ray. Thirteen years he's held it over your mother. A pie every September. A look over the fence every morning that means I know.");
        await say("THE MAN", "Let him put it down.");
        await say("THE MAN", "(gently, for him) You know how your father says it. Up is on.");
        G.give("Matchbook");
        await note("There's a matchbook in your pocket. ROSIE'S DINER. You've never been to Rosie's.\nIt's the one from the junk drawer.");
        G.despawn("man");
        G.busy--;
        // he can still go home. The child is at your gate.
        G.spawn("child", C.child, 9, 18.6, 0).anim = "still";
        G.whisper("Come home.", 3000);
        G.map.anchors["leafporch"] = new Pt { x = 34, z = 13.4, r = 2.6 };
        var lit = await promiseB(res => {
            once("leafporch", "Strike a match", async () => {
                G.despawn("child");
                res(true);
            }, new Opt { pri = 1 });
            then(G.waitFor(() => G.near(9, 17.5, 1.8)), () => res(false));
        });
        if (!lit) {
            G.off("leafporch");
            F.DEFIED_FIRE_D3 = true;
            G.done("fire1", "hard");
            G.take("Matchbook");
            await note("You drop the matchbook through the storm drain. You hear it land in the water a long way down.");
            G.busy++;
            lookAt("child", -.3);
            await say("THE CHILD", "Come inside. It's cold.");
            await say("THE CHILD", "You're not nine. You're allowed to just go inside.");
            G.despawn("child");
            G.cut();
            A.amb("none");
            G.busy = 0;
            await sl(1800);
            G.post.uTint.value.set(1, 1, 1);
            G.post.uChroma.value = 0;
            { await dream3(); return; }
        }
        F.OBEYED_FIRE_D3 = true;
        G.done("fire1", "fade");
        G.busy++;
        G.lookEase(34, 13, -.35, 600);
        await sl(600);
        A.match();
        G.flash(260, "#ffb040");
        G.lightSrc(P.pos.x, 1.2, P.pos.z, 0xffa040, .9, 4).flicker = .1;
        await note("It catches on the first try. You've always been good with matches.\nYou don't remember learning.");
        G.busy--;
        await promise(res => once("leafporch", "Drop it in the leaves", () => res(), new Opt { pri = 1 }));
        G.busy++;
        G.take("Matchbook");
        A.whoosh();
        await sl(500);
        G.cut();
        A.amb("none");
        await sl(1400);
        each(piles, p => p.visible = false);
        mh.burn("fire");
        A.amb("fire");
        G.setSky("fire", 1);
        G.post.uTint.value.set(1.12, .95, .85);
        // the shot: a boy in the street in his socks, watching it go
        P.pos.set(31.2, 0, 23.4);
        var m = P.model; var p0 = P.pos.clone();
        m.g.visible = true;
        m.g.position.set(p0.x, 0, p0.z);
        m.g.rotation.y = Math.atan2(34 - p0.x, 8 - p0.z);
        G.showModel = "still";
        var t = 0.0;
        G.map.updates.push(dt => {
            t += dt;
        });
        G.camOverride = cam => {
            var k0 = Math.min(1, t / 14); var k = k0 * (2 - k0);
            cam.position.set(p0.x - 4.5 + k * 2, 1.0 + k * .4, p0.z + 7.5 - k * 3);
            cam.lookAt(p0.x + (34 - p0.x) * .55, 2.6 + k, 10);
            cam.fov = 55;
        };
        await G.fade(1, 900);
        setTimeout(() => G.whisper("“Leaf burning remains prohibited inside town limits.”", 3800), 3500);
        setTimeout(() => {
            A.laugh();
            G.whisper("Listen to it. It sounds like applause.", 3600);
        }, 8500);
        await sl(12500);
        await G.fade(0, 2500);
        G.camOverride = null;
        m.g.visible = false;
        G.showModel = null;
        A.amb("none");
        G.busy = 0;
        await sl(1200);
        await dream3();
    }

    /* ---------- DREAM 3 ---------- */
    async Task dream3() {
        await G.load("housedream", "kitchen_d3", new Opt { dream = "kitchen" });
        G.map.shutDoor("door_back");
        A.amb("dream");
        G.spawn("ray", C.rayBlank, 11.5, 3.05, 0, "sit");
        G.spawn("carol", C.carolBlank, 12.5, 3.05, 0, "sit");
        G.spawn("lily", C.lilyBlank, 12.5, 5.45, PI, "sit");
        G.spawn("woman", C.woman, 10.8, 1.15, PI).anim = "stir";
        var famLaugh = setInterval(() => {
            if (G.map.name == "housedream" && G.busy == 0 && Math.random() < .5) A.laugh();
        }, 5000);
        await G.fade(1, 1500);
        await sl(2500);
        G.busy++;
        lookAt("woman");
        if (F.OBEYED_FIRE_D3) await say("THE WOMAN", "(sniffing the air, pleased) You smell like smoke, sweetheart. Like a fireplace in a good house.");
        if (F.OBEYED_WOMAN_D3) {
            await say("THE WOMAN", "You saw it, didn't you. How she scraped your plate. How she looked at him, and not at you.");
            await say("THE WOMAN", "That's a look two people learn over years. They've had a lot of practice. Good boy. You're starting to see.");
        }
        else {
            await say("THE WOMAN", "(still stirring) You ate it. Every bite. (beat) That's all right. She's been feeding you for thirteen years. Habits are a kind of love. Aren't they.");
            await say("THE WOMAN", "But I'm a little hurt, Ray. I won't lie to you. I'm the only one in this house who doesn't.");
        }
        A.laugh();
        await note("The family laughs at something. No one said anything. Their faces are smooth as eggs.");
        await say("THE WOMAN", "Listen to them. They laugh when you leave the room. Did you know that? The second the door closes.");
        var c = await choose(new[] { "They don't.", "(Look at the family.)" });
        if (c == 0) await say("THE WOMAN", "Then why do you always leave, sweetheart?");
        else {
            lookAt("carol", -.2);
            each(new[] { "ray", "carol", "lily" }, id => {
                G.npcs[id].headTrack = true;
            });
            await sl(3200);
            each(new[] { "ray", "carol", "lily" }, id => {
                G.npcs[id].headTrack = false;
            });
        }
        lookAt("woman");
        await say("THE WOMAN", "They have a word for you. They only say it with the door closed. That's what the lock is for. Did you think it was to keep something out?");
        await say("THE WOMAN", "Tomorrow night, stand at their bedroom door. Don't knock. Just listen. You'll hear what they really say about you.");
        F.INSTRUCTION_LISTEN = true;
        G.busy--;
        G.map.openDoor("door_back");
        await note("The back door is open. Past it: carpet tiles, and fluorescent light.");
        await G.waitZone("backyard");
        clearInterval(famLaugh);
        G.busy++;
        await G.fade(0, 900);
        await G.load("office", "start", new Opt());
        A.amb("fluor");
        G.spawn("man", C.man, 0, -50.5, 0, "sit").anim = "still";
        G.busy = 0;
        ex("clipboard", "Look at the clipboard", "One page. Your name, written over and over in Mr. Kessler's handwriting. Hundreds of times. Smaller and smaller.");
        await G.fade(1, 900);
        await G.waitZone("office");
        G.busy++;
        lookAt("man", -.1);
        await sl(600);
        await say("THE MAN", "He keeps a list. Did you know? Every late bus. Every envelope. Every time you said sorry.");
        if (F.OBEYED_MAN_D3) await say("THE MAN", "You have the key now. Feel it in your pocket? That's what it feels like to have something he doesn't know about.");
        else await say("THE MAN", "You left it on the hook. (beat) He'd have done the same thing. He'd have said “good boy, bud.” And you'd have said thank you.");
        var k = await choose(new[] { "What do you want?", "He's not that bad." });
        await say("THE MAN", k == 0 ? "I want you to stop being so polite about your own life." : "No. He's worse. He's ordinary. And he made you think ordinary is all there is.");
        await say("THE MAN", "You know what a list is, Ray? It's a fence made out of paper. Your mother's is on the refrigerator. His is on a clipboard.");
        await say("THE MAN", "Ours are in your handwriting. That's the difference. Ours are yours.");
        await say("THE MAN", "Tomorrow, stay after close. Go into his office. Read what he keeps about you.");
        if (F.DEFIED_MAN_D3) await say("THE MAN", "You'll find a way in. You always do, at night.");
        F.INSTRUCTION_OFFICE = true;
        G.busy--;
        prop("rocket_door", 0, 0, -45.06, 0);
        G.solid(-.5, -45.2, .5, -44.9);
        await note("The door behind you has wallpaper on it now. Blue, with little cartoon rockets.");
        G.map.anchors["rocketdoor"] = new Pt { x = 0, z = -45.1, r = 1.6 };
        await promise(res => once("rocketdoor", "Open the door", () => res()));
        G.busy++;
        await G.fade(0, 900);
        await G.load("child", "door", new Opt());
        A.amb("quiet");
        A.music("nursery");
        // the lullaby, on the music box it came from
        var ticker = setInterval(() => {
            if (G.map.name == "child") A.tick();
        }, 900);
        G.spawn("child", C.child, 2.3, 2.0, PI * .2, "floor").anim = "still";
        G.busy = 0;
        ex("racebed", "Look at the bed", "A racecar bed. You slept here until you were nine.\nThe sheets smell like smoke. They always did, after.");
        ex("toybox", "Look in the toy box", "A teddy bear. It looks like Mr. Patches, but newer. On its foot, in marker: RAY.\nMom gave him to Sarah when she was born. Of course she did. Of course he was yours.");
        ex("cwindow", "Look out the window", "The back yard. The fence. Past the fence, past the trees, an orange light low on the sky.\nIt has been burning for thirteen years. Nobody here has ever mentioned it.");
        await G.fade(1, 900);
        await G.waitNear(2.3, 2.0, 1.4);
        G.busy++;
        clearInterval(ticker);
        lookAt("child", -.5);
        await say("THE CHILD", "Why are you pretending?");
        var q = await choose(new[] { "Pretending what?", "(Sit down next to him.)" });
        if (q == 0) await note("The child looks at the window. At the orange light. He doesn't answer.");
        else {
            sitAt(2.9, 2.3, 2.3, 2.0, .75);
            await note("You sit down. The child holds out the monkey. You don't take it.\nYou remember what it smelled like. You don't want to.");
        }
        await say("THE CHILD", "They came that summer, too. The man and the lady. They were nice for a long time.");
        await say("THE CHILD", "Then they asked for things. Little things. Then the barn.");
        await say("THE CHILD", "I used the Pruitts' phone after. It was six forty-seven. I said come get me.");
        await sl(1400);
        await say("THE CHILD", "They're not your friends.");
        await sl(2200);
        await say("THE CHILD", "I'm not either. I'm just the one who called.");
        await sl(600);
        G.sting();
        await sl(200);
        G.cut();
        A.amb("none");
        G.busy = 0;
        await sl(2000);
        await day4();
    }
}
}
