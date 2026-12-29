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
    DAY 2 (TUESDAY)
    ====================================================================== */
    async Task day2() {
        await startDay(new Opt { day = 2, key = "day2", label = "TUE  OCT 24 1989", card = "TUESDAY", opts = new Opt { leaves1 = true } });
        G.spawn("carol", C.carol, 9.0, 1.05, PI);
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit").headTrack = true;
        G.spawn("lily", C.lily, 12.4, 4.3, -PI / 2, "floor");
        G.bear(12.15, 0, 4.0, 0);
        placeRusty(false);
        G.spawn("abernathy", C.abernathy, -2.2, 15.5, PI / 2).anim = "rake";
        townLife(2);
        await G.fade(1, 1400);
        G.busy++;
        await wakeRadio(new[] {
            "—and that's 6:47 here on WHBK. Cool and clear today, highs in the mid-fifties. Good day to get those leaves up, folks, before the rain Thursday.",
            "(laughs) Hey, did I read that yesterday? Déjà vu, folks. Station manager's gonna kill me." });
        G.busy--;
        G.on("sill_leaf", "Pick up the leaf", async () => {
            G.map.sillLeaf.visible = false;
            G.give("Red Leaf");
            await note("A red maple leaf on the windowsill. Inside the closed window.\nMust have come in on your shoe.");
            G.off("sill_leaf");
        });
        await getUp();
        G.task("kitchen", "Go to the kitchen.");
        await G.waitZone("kitchen");
        G.done("kitchen");
        G.busy++;
        face("carol");
        await say("MOM", "Morning, hon. List's on the fridge. Sarah, out from under there, you'll get crumbs in your hair.");
        lookAt("ray", -.25);
        await say("DAD", "Back gate was open when I got in. Rusty was all the way down at the road. Four in the morning.");
        var c = await choose(new[] { "I didn't touch the gate.", "Sorry. I'll check it." });
        await say("DAD", c == 0 ? "Well, somebody did." : "Check it before you go to bed. Not after.");
        await say("MOM", "He's been good with it, Frank.");
        await say("DAD", "I'm just telling him where the dog was.");
        G.faceTo("carol", 9.0, 0);
        G.busy--;
        G.task("fridge", "Read the list on the fridge.");
        G.on("carol", "Talk to Mom", () => say("MOM", "Bulb's in the junk drawer. No, the other junk drawer."));
        G.on("ray", "Talk to Dad", () => say("DAD", "I'm going to bed in a minute. Gate. Remember."));
        G.on("lily", "Talk to Sarah", () => say("SARAH", "Mr. Patches fell down the stairs. We don't have stairs. He still fell."));
        G.on("fridge", "Read the list", async () => {
            await note("RAY —\n1. Eggs (in the oven) (ALL of it)\n2. Dishes (I'm begging)\n3. Mail\n4. Garage light — bulb's in the drawer\n5. Leaves again?? Sorry hon\nLove you. Mom");
            G.done("fridge");
            G.task("breakfast", "Eat your eggs.");
            G.task("dishes", "Wash the dishes.");
            G.task("mail", "Get the mail.");
            G.task("bulb", "Change the garage light bulb.");
            G.task("rake", "Rake the leaves.");
            ex("fridge", "Read the list", "1. Eggs (ALL of it)  2. Dishes (I'm begging)  3. Mail  4. Garage light  5. Leaves again?? Sorry hon");
            G.on("table", "Eat your eggs", async () => {
                sitAt(11.5, 5.45, 11.5, 4.75);
                P.pitch = -.55;
                var pl = plateAt(11.5, 4.95, "plate_food");
                await eat(new Opt { n = 3, label = "Eat" });
                pl.visible = false;
                standAt(10.4, 4.4, PI / 2);
                await note("Mom stops wiping the counter while you eat. She starts again when the plate is clean.");
                G.done("breakfast");
                G.off("table");
                ex("table", "Look at the table", "Dad's eggs, same plate, same fork. Your plate, clean.");
            }, new Opt { pri = .5 });
        });
        // dishes: scrub them one at a time
        var washed = 0;
        var dishLines = new[] {
            "Dad's egg plate. The yolk has dried like glue.",
            "Mom's mortar and pestle. There's a fine white powder worked into the grooves. It won't scrub out.\nIt never has.",
            "Sarah's bowl. She drew a face in the last of the cereal with her spoon. It's frowning." };
        void nextDish() => G.on("sink", pick(new[] { "Scrub the plate", "Scrub the mortar", "Scrub the bowl" }, washed, null), async () => {
            washed++;
            G.progress("dishes", washed, 3);
            A.clink();
            await note(dishLines[washed - 1]);
            if (washed < 3) nextDish();
            else {
                await note("You set the last cup in the rack. There are five cups in the rack.\nYou only washed one.");
                G.done("dishes");
            }
        }, new Opt { scrub = 1.5, tool = "sponge", sound = "water", sndEvery = .35 });
        nextDish();
        G.progress("dishes", 0, 3);
        G.on("mailbox", "Get the mail", async () => {
            await note("An electric bill. A coupon flyer.\nA postcard of Lake Tillery. No stamp. Nobody mailed it. On the back, in a child's careful capitals:\nWISH YOU WERE HERE.  WE ARE.");
            G.give("Postcard");
            G.done("mail");
            ex("mailbox", "Check the mail", "Empty.");
        });
        G.map.anchors["bulbdrawer"] = new Pt { x = 11.9, z = .45, r = 1.3 };
        var haveBulb = false;
        G.on("bulbdrawer", "Open the junk drawer", async () => {
            if (haveBulb) return;
            await G.pick(new Opt { title = "JUNK DRAWER", items = new[] { "Rubber bands", "Birthday candles", "A 60-watt bulb", "A hospital bracelet (child-size)", "A key to nothing", "Matches (Rosie's Diner)" }, target = "A 60-watt bulb", subFn = (s, w) => w > 0 ? "Not that." : "You need the bulb.", onWrong = (t, w) => {
                if (t.StartsWith("A hospital")) G.whisper("MERCER, RAYMOND  ·  AGE 9  ·  COUNTY GENERAL  ·  8/14/76", 3800);
                if (t.StartsWith("Matches")) G.whisper("You've never been to Rosie's.", 2600);
                if (t.StartsWith("Birthday")) G.whisper("Nine of them. Unlit.", 2400);
            } });
            haveBulb = true;
            G.give("Light Bulb");
            G.off("bulbdrawer");
        }, new Opt { pri = .4 });
        G.on("garage_light", "Change the bulb", async () => {
            if (!haveBulb) { await note("Dead bulb. The new ones are in the junk drawer. \"No, the other junk drawer.\" The one next to the stove."); return; }
            G.take("Light Bulb");
            G.on("garage_light", "Screw in the new bulb", async () => {
                G.map.garageLight.on = true;
                F.lightOff = false;
                await note("The light comes on. It's very bright in the garage. Dad's tools all have their outlines.");
                G.done("bulb");
                G.on("garage_light", "Turn off the light", async () => {
                    G.map.garageLight.on = false;
                    F.lightOff = true;
                    A.click();
                    G.off("garage_light");
                });
            }, new Opt { scrub = 1.1, tool = "twist", sound = "rub", sndEvery = .3 });
        });
        then(G.waitFor(() => G.isDone("fridge") && !G.inZone("kitchen") && !G.inZone("lily")), () => {
            G.despawn("lily");
            G.spawn("lily", C.lily, 2.3, 5.6, PI / 2, "floor");
            G.bear(2.75, 0, 5.3, -PI / 2);
            G.npcs["lily"].headTrack = true;
            G.on("lily", "Talk to Sarah", async () => {
                await note("Mr. Patches has a band-aid on his arm.");
                await say("SARAH", "He fell. He's okay. He was very brave.");
                await say("SARAH", F.PLAYED_LILY_D1 ? "You can come to the party again. You have your same cup." : "Mr. Patches saved you a cup yesterday. Nobody used it.");
                var k = await choose(new[] { "Okay. One cup.", "Later, Sarah." });
                if (k == 0) {
                    for (var i = 0; i < 3; i++) {
                        A.pour();
                        setTimeout(A.clink, 350);
                        await note("(You pour tea into cup " + (i + 1) + ".)");
                    }
                    await say("SARAH", "That one's yours. That one's Mr. Patches. That one's for whoever comes.");
                    await say("SARAH", "(pouring into the third cup, quietly) They said thank you.");
                    F.PLAYED_LILY_D2 = true;
                }
                else await say("SARAH", "(to the bear) It's okay. He's busy.");
                G.on("lily", "Talk to Sarah", () => say("SARAH", "Shh. Mr. Patches is resting his arm."));
            });
        });
        then(G.waitZone("frontyard"), async () => {
            G.busy++;
            face("abernathy");
            await say("MRS. ABERNATHY", "Told you. They come right back. Harold used to say you don't rake leaves, you just visit them.");
            G.busy--;
            G.faceTo("abernathy", -6, 15.5);
        });
        G.on("abernathy", "Talk to Mrs. Abernathy", () => say("MRS. ABERNATHY", "Same patch. You'd think I'd be done with it by now."));
        setupRake(2);
        ex("table", "Look at the table", "Dad's eggs, same plate, same fork.");
        await G.waitFor(() => G.isDone("fridge"));
        await G.waitTasks(new[] { "breakfast", "dishes", "mail", "bulb", "rake" });
        F.GARAGE_LIGHT_LEFT_ON = !F.lightOff;
        G.task("bus", "Catch the bus on Route 9.");
        await takeBus("stop_maple", "sb", new[] { "breakfast", "dishes", "mail", "bulb", "rake" }, "Mom's list isn't done.");
        F.GARAGE_LIGHT_LEFT_ON = !F.lightOff;
        await work2();
    }

    async Task work2() {
        spawnS("kessler", C.kessler, 5.2, 3.0, -PI / 2).headTrack = true;
        spawnS("tina", C.tina, 8.2, 6.7, PI / 2);
        G.setSky("day", 20000);
        await workArrive(async () => {
            await say("MR. KESSLER", "Look at that. Right on time. See? Earlier bus.");
            await say("MR. KESSLER", "Paper's low in the back. Then counter.");
        });
        G.task("paper", "Load the printer paper in the back room.");
        G.on("kessler", "Talk to Mr. Kessler", () => say("MR. KESSLER", "Paper, then counter."));
        // the ream is stacked in the back corner; the printer's by the door
        var ream = prop("paper_ream", SX + 8.95, 0, SZ + 11.3);
        G.map.anchors["ream"] = new Pt { x = SX + 8.95, z = SZ + 11.3, r = 1.5 };
        G.on("ream", "Take a ream of paper", () => {
            ream.visible = false;
            G.carry("Paper ream", "paper_ream", new Opt());
            G.off("ream");
        });
        G.on("paper", "Load the paper", async () => {
            if (G.carrying != "Paper ream") { await note("Empty tray. The paper's on the floor at the back, in the corner."); return; }
            G.drop();
            A.drag();
            face("tina");
            await say("TINA", "You look like crap, no offense.");
            var k = await choose(new[] { "Weird dream.", "Thanks." });
            await say("TINA", k == 0 ? "I had one where my teeth were made of quarters. My mom said it means money. I'm still waiting." : "Anytime.");
            await say("TINA", "(lower) Hey. Did you come by last night? Late?");
            var j = await choose(new[] { "No.", "I don't think so." });
            await say("TINA", j == 0 ? "Huh. Somebody used the night drop. One roll, no name on the envelope. Just our phone number. Well, your phone number." : "You don't think so.");
            await say("TINA", "(beat) I'll run it with the rest. Probably some kid.");
            G.done("paper");
            G.off("paper");
        });
        G.on("tina", "Talk to Tina", () => say("TINA", "Don't look at the machine. It knows when you look at it.\nIt's running that night-drop roll now. I'm not looking at it either."));
        await G.waitTasks(new[] { "paper" });
        await customer("ferris", C.ferris, async () => {
            await say("MR. FERRIS", "Just picking up. Ferris.");
            await findEnvelope("FERRIS");
            await note("Ring it up. $5.40.");
            await say("MR. FERRIS", "Thanks. Tell Dave his sign's crooked.");
        });
        await customer("dorsey", C.dorsey, async () => {
            await say("MR. DORSEY", "Just the one roll. Name's Dorsey. D-O-R-S-E-Y.");
            await note("You fill out the envelope. Name: DORSEY.\nThe phone number field already has a number in it. Your number. The house.");
            await note("You must have written your own number by mistake.");
            var k = await choose(new[] { "(Fix it.)", "(Leave it.)" });
            if (k == 0) await note("You cross it out and write his.");
        });
        G.busy++;
        await G.walkTo("kessler", SX + 4.5, SZ + 2.8);
        face("kessler");
        await say("MR. KESSLER", "Bud. Come here.");
        await note("He's holding two envelopes.");
        await say("MR. KESSLER", "You put the Hallorans' prints in the Dorsey envelope. Mrs. Halloran was standing right where you're standing, looking at a stranger's fishing trip.");
        await choose(new[] { "Sorry. I'll fix it.", "They're both H— they were next to each other." });
        await say("MR. KESSLER", "This is a small town, bud. People remember. They remember the kid who mixed up their pictures.");
        await say("MR. KESSLER", "(quieter) I'm not trying to be hard on you. Your dad asked me to keep an eye. That's all this is.");
        walkS("kessler", new[] { new double[] { 5.2, 10.7 }, new double[] { 8.4, 10.7 }, new double[] { 8.4, 8 } });
        await say("TINA", "(from the back) He mixed up the Steiners' honeymoon in '86. With a dog show.");
        G.busy--;
        await fiveOClock(async () => {
            face("kessler");
            await say("MR. KESSLER", "Tomorrow. Open. Don't forget, bud.");
            await say("MR. KESSLER", "(as you go) And bud? Get some sleep. You look like you're standing up in your sleep.");
        });
        await qwik(2);
        await evening2();
    }

    async Task evening2() {
        if (F.GARAGE_LIGHT_LEFT_ON) G.map.garageLight.on = true;
        G.spawn("carol", C.carol, 10.8, 1.15, PI).anim = "stir";
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit");
        G.spawn("lily", C.lily, 11.2, 10.3, PI / 2, "floor");
        each(new[] { "abernathy", "jogger", "kidpark", "rusty" }, G.despawn);
        G.map.swingK = 0;
        placeRusty(false);
        // Mr. Muldoon, on his porch, at number 16
        var mu = G.spawn("muldoon", C.muldoon, 34, 12.7, 0);
        mu.headTrack = true;
        then(G.waitFor(() => G.near(34, 22, 8.5) && G.busy == 0), async () => {
            G.busy++;
            face("muldoon");
            P.pitch = -.05;
            await say("MR. MULDOON", "Mercer boy.");
            await say("MR. MULDOON", "Your mother still tell people it was the Dunn kid who set the Pruitt barn going? Summer of '76?");
            var k = await choose(new[] { "It was the Dunn kid.", "(Keep walking.)" });
            if (k == 0) await say("MR. MULDOON", "(a dry laugh) Sure it was.");
            await say("MR. MULDOON", "I was there, son. I saw whose matches. Little green shirt, even then. Standing in the Pruitts' field in your socks.");
            await say("MR. MULDOON", "Your mother brought me a pie that September. Didn't say one word. Just stood on my porch holding it until I took it.");
            await say("MR. MULDOON", "Every September since, there's a pie on my porch. Thirteen pies. I eat every one.");
            await say("MR. MULDOON", "(turning away) Keep your leaves off my side of the line.");
            G.busy--;
            await G.walkTo("muldoon", 34, 11.6);
            G.despawn("muldoon");
            A.creak();
        });
        await walkHome();
        G.task("dinner", "Sit down for dinner.");
        G.on("carol", "Talk to Mom", () => say("MOM", "It's leftovers. Don't make the face."));
        G.on("ray", "Talk to Dad", () => say("DAD", "Sit down."));
        await promise(res => once("table", "Sit down", async () => {
            await dinner(async () => {
                await note("Meatloaf. Mom says it's leftovers.");
                await say("MOM", "Did you look at the brochure?");
                await choose(new[] { "Not yet.", "I'll look at it." });
                await say("DAD", "Twenty-two years old.");
                await say("MOM", "Frank.");
                await say("DAD", "I'm not saying anything. I'm saying a number.");
                await say("SARAH", "I'm seven.");
                await say("DAD", "(softening) That's a good—", new Opt { auto = 900 });
                G.npcs["ray"].headTrack = false;
                await sl(2200);
                await note("Dad stops chewing. He looks at you for too long.");
                await say("DAD", "Did we already do this?");
                await say("MOM", "Do what?");
                await say("DAD", "(shakes his head) Nothing. Long week. It's Tuesday. (laughs a little) Long week.");
            }, new[] { "ray", "carol", "lily" }, new Opt { col = "#6a5a4a", label = "Eat the meatloaf", n = 3, width = .2 });
            G.done("dinner");
            res();
        }));
        G.despawn("ray");
        G.spawn("lily", C.lily, 11.2, 10.3, PI / 2, "floor");
        G.on("lily", "Talk to Sarah", () => say("SARAH", "This is the one where they go to the beach. They went to the beach yesterday too."));
        ex("phone", "Look at the machine", "No new messages.");
        G.setSky("night", 9000);
        G.task("bed", "Go to bed.");
        await G.waitZone("owen");
        A.creak();
        await sl(300);
        await note("Outside, the back gate creaks.");
        await bedtimeLily(async () => {
            await say("SARAH", "Night, Ray.");
            await say("SARAH", "(making the bear wave) Mr. Patches says night too. And he says don't go outside.");
            var k = await choose(new[] { "I won't.", "Why would I go outside?" });
            if (k == 1) await say("SARAH", "(shrugs) He just says it.");
        });
        await promise(res => once("owen_bed", "Go to sleep", async () => {
            G.done("bed");
            res();
        }));
        await sleepNow(dream2);
    }

    /* ---------- DREAM 2 ---------- */
    async Task paralysis(bool childFacing) {
        await G.load("d2", "bed", new Opt());
        G.lockMove = true;
        G.eye = .8;
        P.eye = .8;
        P.yaw = 0;
        P.pitch = -.14;
        P.yawLimit = new double[] { -.7, .7 };
        G.post.uWobble.value = .6;
        var ch = G.spawn("child", C.child, .65, 9.3, childFacing ? 0 : PI, "sit");
        ch.anim = "still";
        ch.p.g.position.y += .16;
    }

    async Task dream2() {
        await paralysis(false);
        A.amb("quiet");
        await G.fade(1, 2200);
        await sl(9000);
        await say("THE CHILD", "(without turning) You left the gate open.");
        await sl(2000);
        for (var i = 0; i < 3; i++) {
            A.tick();
            await sl(450);
        }
        await sl(1400);
        A.creak();
        await sl(900);
        G.despawn("child");
        await sl(600);
        G.lockMove = false;
        P.yawLimit = null;
        G.eye = 1.62;
        P.pitch = 0;
        P.pos.set(1.7, 0, 10.4);
        P.yaw = -PI / 2;
        A.amb("hall");
        G.spawn("woman", C.woman, 5.55, -38.5, -PI / 2).anim = "still";
        await G.waitNear(5.9, -38.3, 2.8);
        G.busy++;
        lookAt("woman");
        await say("THE WOMAN", "(whispering, not turning) Shh. Come here. Come listen.");
        A.muffled(16, 430, 5.0, -38.5);
        await note("Through the door: Sarah's voice. Cheerful, chatty, talking to a bear. You can't make out the words.");
        await say("THE WOMAN", "She tells that bear everything. Things she wouldn't say to your face.");
        var c = await choose(new[] { "She's seven.", "What does she say?", "(Step back from the door.)" });
        if (c == 0) await say("THE WOMAN", "I know, sweetheart. They learn it so young.");
        if (c == 1) await say("THE WOMAN", "(smiling, almost proud) That's my boy. Always wanted to know.");
        if (c == 2) {
            G.faceOwen("woman");
            await say("THE WOMAN", "(turning to him, for the first time) Don't be like that. I'm the only one in this house who talks to you like a person.");
        }
        G.faceOwen("woman");
        await say("THE WOMAN", "Your mother has made you breakfast every morning for thirteen years. She watches every bite. She only turns back to the sink when the bowl is clean.");
        await say("THE WOMAN", "Have you ever wondered why she's so careful about it?");
        await say("THE WOMAN", "What does she grind up in that little stone cup every morning, sweetheart? While you're still asleep?");
        await say("THE WOMAN", "Tomorrow, don't eat what she gives you. Just one day. Just to see how she looks at you when you don't.");
        F.INSTRUCTION_BREAKFAST = true;
        await G.fade(0, 250);
        G.despawn("woman");
        G.map.stairBlock.off = true;
        await G.fade(1, 250);
        G.busy = 0;
        await G.waitZone("hallEnd");
        G.busy++;
        await G.fade(0, 900);
        await G.load("labdream", "backroom", new Opt());
        A.amb("dream");
        G.post.uWobble.value = .6;
        G.spawn("man", C.man, 6.2, 8.0, PI / 2).anim = "still";
        G.busy = 0;
        await G.fade(1, 900);
        await G.waitFor(() => G.near(6.2, 8, 3.2), new Pt { x = 6.2, z = 8 });
        G.busy++;
        G.faceOwen("man");
        lookAt("man", .05);
        await say("THE MAN", "“This is a small town, bud. People remember.”");
        await say("THE MAN", "He said that to you. In front of Tina. Over a fishing trip. A grown man.");
        var k = await choose(new[] { "I made a mistake.", "He's always like that." });
        await say("THE MAN", k == 0 ? "You made a mistake. He made a speech. Those aren't the same size, Ray." : "Yes. He is. And you let him be. Every day you let him be.");
        await say("THE MAN", "And who asked him to keep an eye on you? Your father. Your father has a man watching you at work and a woman watching you eat.");
        await say("THE MAN", "There's a spare key on that ring. The office. He doesn't count his keys. He counts minutes. He counts you.");
        await say("THE MAN", "Take it. You don't have to do anything with it. Just carry it. Find out how it feels to have one thing nobody's watching.");
        await say("THE MAN", "Your father would call that doing what's right.");
        F.INSTRUCTION_KEY = true;
        G.cut();
        await sl(500);
        await paralysis(true);
        G.post.uFade.value = 1;
        await sl(2500);
        await say("THE CHILD", "(barely audible) You don't have to do what they say.");
        await sl(900);
        await say("THE CHILD", "(even quieter) Not this time.");
        await sl(700);
        G.sting();
        await sl(250);
        G.cut();
        A.amb("none");
        G.busy = 0;
        await sl(2000);
        await day3();
    }
}
}
