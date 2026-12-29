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
    CHAPTER 3 — DAY 4 (THURSDAY): THE FIRST REALIZATION
    ====================================================================== */
    async Task day4() {
        F.INSTRUCTION_LISTEN = true; F.INSTRUCTION_OFFICE = true;
        await startDay(new Opt { day = 4, key = "day4", label = "THU  OCT 26 1989", chapter = "CHAPTER 3", chapterSub = "The First Realization", card = "THURSDAY", spawn = "owen_door", rain = true, noLie = true, opts = new Opt { raked = false } });
        A.amb("house");
        G.spawn("carol", C.carol, 9.0, 1.05, PI);
        G.spawn("lily", C.lily, 12.5, 5.45, PI, "sit").headTrack = true;
        G.spawn("rusty", C.rusty, 13.4, -2.2, 0);
        P.yaw = -PI / 2;
        var burned = !!F.OBEYED_FIRE_D3;
        if (burned) {
            G.map.houses["muldoon"].burn("ash");
            var mu = G.spawn("muldoon", C.muldoonBlanket, 33.6, 20.6, -PI / 2);
            mu.anim = "still";
            mu.headTrack = true;
            ex("owen_window", "Look outside", "Rain. Down the street, Mr. Muldoon's house is a black shape with smoke going up into the rain.\nHe's standing on the sidewalk in a grey blanket. He's looking at your window.");
        }
        await G.fade(1, 1200);
        G.busy++;
        await note("You're standing at your bedroom door. Your hand is on the frame.");
        if (burned) await wakeRadio(new[] {
            "—fire on Maple Court overnight. Halbrook Fire says the home of Walter Muldoon is a total loss. Mr. Muldoon got out. He was not hurt.",
            "Fire Marshal says it started in a pile of leaves against the front porch. Folks, leaf burning is prohibited inside town limits.",
            "—and here's that rain we promised. Steady all day. It's 6:47." });
        else await wakeRadio(new[] { "—and here's that rain we promised, folks. Steady all day. Stay in if you can. It's 6:47." });
        G.busy--;
        G.breath.value = .08;
        G.task("wrong3", "stay after close", new Opt { wrong = true });
        G.task("wrong4", "stand at their door tonight", new Opt { wrong = true });
        G.task("kitchen", "Go to the kitchen.");
        // the hall doesn't go where it went yesterday
        var looped = false;
        G.map.updates.push(() => {
            if (!looped && P.pos.z < 5.2 && G.inZone("hall")) {
                looped = true;
                G.cut();
                P.pos.set(4.3, 0, 8.0);
                P.yaw = -PI / 2;
                P.pitch = 0;
                setTimeout(() => {
                    G.post.uFade.value = 1;
                    note("You're standing at your bedroom door. Your hand is on the frame.");
                }, 400);
            }
        });
        await G.waitZone("kitchen");
        G.done("kitchen");
        G.busy++;
        face("carol");
        if (burned) {
            await say("MOM", "Did you hear the trucks? Walt Muldoon's house. Two in the morning. The whole street was out on the lawn.");
            await say("MOM", "Everybody but you. I knocked on your door. (beat) You didn't answer.");
        }
        await say("MOM", "Shh. Your dad did a double, he's dead to the world. (looks at you) You're soaked. Why are your socks wet?");
        await choose(new[] { "I don't know.", "(Look down.)" });
        if (burned) await note("Your socks are black on the bottom. They smell like a fireplace.");
        await say("MOM", "Dave called again last night. Late. He wants you to call him before you go in.");
        await say("SARAH", "It's raining on Mr. Patches' birthday.");
        if (F.OBEYED_WOMAN_D3) {
            await say("MOM", "(setting down a plate of toast) Just toast, hon. For me. You don't have to talk. Just eat it for me.");
            var t = await choose(new[] { "(Eat the toast.)", "(Leave it.)" });
            if (t == 0) {
                sitAt(11.5, 5.45, 11.5, 4.75);
                P.pitch = -.55;
                await eat(new Opt { n = 3, width = .2, label = "Eat it. For her." });
                standAt(10.4, 4.4, PI / 2);
                await note("She lets out a breath like she's been holding it since yesterday.");
                F.ATE_D4 = true;
            }
            else await note("She leaves the plate where it is. Her hand is shaking. She puts it in her apron pocket so you won't see.");
        }
        G.busy--;
        // look away from Sarah, and she's gone. The bear has her chair.
        onLookAway(12.5, 5.45, () => {
            G.despawn("lily");
            var b = G.bear(12.5, .47, 5.45, PI);
            b.setScale(1.6);
            G.on("lily", "Look at the chair", () => note("Mr. Patches is sitting in Sarah's chair. Somebody put a napkin in his lap."), new Opt { at = () => (new Pt { x = 12.5, z = 5.45, r = 2.2 }) });
            setTimeout(() => G.whisper("She's always known what you are.", 3200), 600);
        }, new Opt { zone = "kitchen", r = 6 });
        G.task("call", "Call Mr. Kessler.");
        G.task("rusty", "Put Rusty in the garage. (Rain!)");
        G.task("umbrella", "Take the umbrella by the front door.");
        G.on("carol", "Talk to Mom", () => say("MOM", "Umbrella's by the door. Take it. I'm not asking.\n(beat) Ray. If you— if anything feels wrong. You come to me first. Before you do anything. Okay?"));
        G.on("lily", "Talk to Sarah", () => say("SARAH", "He's thirteen today. In bear years that's very old.\nMom says he was yours first. Mom says you used to tell him everything."));
        G.on("phone", "Call Mr. Kessler", async () => {
            A.beep();
            await sl(900);
            await say("MR. KESSLER", "Kessler's. ...Bud. Okay. Listen.");
            await say("MR. KESSLER", "Register was eighteen short Tuesday. And the Fuji count's off. I'm not saying anything. I'm saying come in. We'll talk after close.");
            var k = await choose(new[] { "I didn't take anything.", "Okay." });
            if (k == 0) await say("MR. KESSLER", "Nobody said you did. After close, Ray.");
            await say("MR. KESSLER", "(he hangs up without saying goodbye)");
            G.done("call");
            ex("phone", "Look at the phone", "The cord is twisted into knots. You don't remember doing that.");
        });
        G.on("rusty", "Bring Rusty inside", async () => {
            await say("RAY", "Come on, boy. Inside.");
            G.off("rusty");
            A.whine();
            // (he used to end up lying inside Dad's car; now he stops on the open floor in front of its bumper)
            then(G.walkPath("rusty", new[] { new double[] { 13, -1 }, new double[] { 13, 1 }, new double[] { 15.5, 3 }, new double[] { 16.8, 3 }, new double[] { 19.2, 2.6 } }, 2.2), () => {
                G.faceTo("rusty", 15.5, 3);
                G.done("rusty");
                note("Rusty lies down on the garage floor. He doesn't take his eyes off you.");
            });
        }, new Opt { r = 4 });
        G.map.anchors["umbrella"] = new Pt { x = 8.7, z = 11.6, r = 1.5 };
        var umb = prop("umbrella_closed", 8.65, 0, 11.65);
        G.on("umbrella", "Take the umbrella", async () => {
            umb.visible = false;
            G.give("Umbrella");
            G.done("umbrella");
            G.off("umbrella");
        });
        ex("parents_door", "Look at their door", "Closed. Dad's snoring, faintly. The rain is louder than he is.");
        await G.waitTasks(new[] { "call", "rusty", "umbrella" });
        G.task("bus", "Catch the bus on Route 9.");
        if (burned) then(G.waitFor(() => G.near(33.6, 22.5, 6) && G.busy == 0), async () => {
            G.busy++;
            face("muldoon");
            await say("MR. MULDOON", "(not looking away from you) Thirteen years. I'd know that smell anywhere. The Pruitt barn smelled exactly like that.");
            await say("MR. MULDOON", "I told the Fire Marshal it was kids. (beat) Wasn't that nice of me.");
            await say("MR. MULDOON", "Your mother came out at two in the morning in her robe and stood next to me. Didn't say a word. Just like with the pie.");
            await say("MR. MULDOON", "She's going to run out of pies, son. Get on your bus.");
            G.busy--;
        });
        else G.spawn("muldoon", C.muldoon, 34, 12.9, 0).headTrack = true;
        await takeBus("stop_maple", "sb", null, "", new Opt { hello = burned ? "Morning. ...Saw the fire trucks on your street. Lord." : "Morning. Some weather, huh.", during = async () => {
            await sl(1200);
            await say("MR. JENKINS", "(not taking his eyes off the road) Saw you Tuesday night. Route 9. Two in the morning, walking north, toward the old Pruitt road. In your socks.");
            await say("MR. JENKINS", "I didn't stop. (beat) I've been driving this route since '74. I knew whose boy you were. I should've stopped.");
        } });
        await work4();
    }

    async Task work4() {
        spawnS("kessler", C.kessler, 8.5, 2.0, 0);
        spawnS("tina", C.tina, 5.2, 3.0, -PI / 2).headTrack = true;
        G.map.officeDoor.visible = true;
        G.map.officeDoor.col.off = false;
        await workArrive(async () => {
            face("tina");
            await say("TINA", "He's been in his office all morning with the door shut. He doesn't even have a window in there.");
            await say("TINA", "Mop's in the back. Everybody's tracking in half the parking lot.");
        });
        G.despawn("kessler");
        G.task("mop", "Mop the muddy footprints by the door.");
        G.task("restock", "Restock the film shelf.");
        G.progress("mop", 0, 5);
        // muddy prints from the door to the counter. The last ones are socks.
        var spots = new[] { (.9, 2.2, "boot"), (1.6, 3.2, "boot"), (2.2, 4.6, "boot"), (2.0, 6.2, "sock"), (1.4, 7.6, "sock") };
        var mopped = 0;
        each(spots, (q0, i) => {
            var (x, z, kind) = q0;
            var d = prop(kind == "sock" ? "print_sock" : "print_boot", SX + x, .012, SZ + z, i * .7);
            G.map.anchors["mud" + i] = new Pt { x = SX + x, z = SZ + z, r = 1.7 };
            G.on("mud" + i, kind == "sock" ? "Mop the footprint" : "Mop the mud", async () => {
                d.visible = false;
                mopped++;
                G.progress("mop", mopped, 5);
                if (kind == "sock" && mopped < 5) await note("A footprint. No tread. A sock, soaked through.\nNobody comes in here in their socks.");
                if (mopped == 5) {
                    await note("Grey water. Leaves in the grey water. You mop the same square three times.");
                    G.done("mop");
                }
            }, new Opt { scrub = 1.3, tool = "mop", sound = "water", sndEvery = .3, progress = t => {
                d.opacity = 1 - t;
            } });
        });
        restockFilm("Kodak Gold 200. You count twelve. You count again. Eleven.");
        G.on("tina", "Talk to Tina", async () => {
            await say("TINA", "If he fires you, I'm quitting. Probably. Maybe. I need the money.");
            await say("TINA", "(not looking at you) I showed him the prints. The back-yard ones. I'm sorry. They scared me, Ray.");
            await say("TINA", "You're holding the camera in them. Who takes a picture of himself holding the camera?");
            G.on("tina", "Talk to Tina", () => say("TINA", "Just mop. Please. Let's just have a normal day. I'm begging the universe for one normal day."));
        });
        ex("officedoor", "Knock on the office door", "You knock. “Not now, bud.”");
        await G.waitTasks(new[] { "mop", "restock" });
        await customer("pastor", C.pastor, async () => {
            await say("PASTOR LOWELL", "Ray. Two rolls, harvest supper photos from last year. Somebody finally found them.");
            await say("PASTOR LOWELL", "Supper's Sunday. You should come. Bring your sister, she'd like the pies.");
            await choose(new[] { "Maybe.", "Sure." });
            await note("He looks at you a moment longer than he needs to.");
            await say("PASTOR LOWELL", "I sat with your mother at County General, that August. All night. She wrote a list on the back of a church bulletin. Things to do, so it never happens again.");
            await say("PASTOR LOWELL", "I think she's been keeping it ever since. A list is a kind of prayer, I suppose.");
            await say("PASTOR LOWELL", "(gently) Get some rest, son. Real rest.");
        });
        await fiveOClock(async () => {
            spawnS("kessler", C.kessler, 5.4, 3.4, -PI / 2);
            face("kessler");
            await say("MR. KESSLER", "Go home, Ray.");
            await say("MR. KESSLER", "Monday we'll sit down. Your dad too, maybe. I called him. (beat) I'm not mad, bud. I'm— go home.");
            await say("TINA", "Night, Ray. Night, Dave.");
        });
        G.setSky("rainlate", 1);
        G.despawn("tina");
        // (he opens his office door and shuts it behind him, instead of walking through it)
        await walkS("kessler", new[] { new double[] { 4.8, 4.4 }, new double[] { 4.8, 10.7 }, new double[] { 8.4, 10.7 }, new double[] { 8.4, 4.5 } });
        // (down the aisle, not brushing the drawer counter)
        if (G.npcs["kessler"]) {
            G.map.officeDoor.visible = false;
            A.creak();
            await walkS("kessler", new[] { new double[] { 8.5, 2 } });
            G.map.officeDoor.visible = true;
            A.thud();
        }
        G.task("bus", "Take the bus home.");
        G.map.anchors["backwait"] = new Pt { x = SX + 8.4, z = SZ + 11, r = 1.6 };
        var stayed = false;
        var done = promise(res => {
            busStopHere("stop_strip", null, "", async () => {
                G.off("backwait");
                await busRide("nb", new Opt());
                res();
            });
            once("backwait", "Wait in the back room", async () => {
                stayed = true;
                G.off("stop_strip");
                G.done("bus");
                G.done("wrong3", "fade");
                F.OBEYED_OFFICE_D4 = true;
                then(stayAfterClose(), res);
            }, new Opt { pri = 1 });
        });
        await done;
        if (!stayed) {
            F.DEFIED_OFFICE_D4 = true;
            G.done("wrong3", "hard");
        }
        await evening4(stayed);
    }

    async Task stayAfterClose() {
        G.busy++;
        sitAt(SX + 8.4, SZ + 11.3, SX + 8.4, SZ + 8, .95);
        await note("You sit on the floor between the shelves. You can hear him in the office. A drawer. A long sigh.");
        await G.fade(0, 1500);
        await G.card("7:40 PM", 1500);
        G.despawn("kessler");
        G.map.labLight.on = false;
        G.map.qwikLight.on = true;
        G.map.backLight.intensity = .25;
        G.setSky("night", 1);
        G.setRain(true);
        standAt(SX + 8.4, SZ + 10.4, PI);
        await G.fade(1, 1200);
        await note("He left. He locked the front. He didn't check the back room.");
        G.busy--;
        G.task("office", "Get into Mr. Kessler's office.");
        var tries = 0;
        await promise(res => G.on("officedoor", "Open the office door", async () => {
            if (G.inv.Contains("Office Key")) {
                await note("The key turns like it's been waiting.");
            }
            else if (tries++ == 0) {
                await note("Locked.");
                G.whisper("You'll find a way in.");
                return;
            }
            else await note("You try the knob again. It turns. It wasn't locked. Was it?");
            G.map.officeDoor.visible = false;
            G.map.officeDoor.col.off = true;
            A.creak();
            G.off("officedoor");
            G.done("office");
            res();
        }));
        G.task("look", "Look at what he keeps about you.");
        await promise(res => once("clipboard", "Read the clipboard", async () => {
            G.post.uChroma.value = .4;
            await note("RAY M.\n10/23 — 3 min late. Stood in the doorway after I told him to come in. Just stood there. Smiling at nothing.\n10/24 — Wrote HIS OWN phone # on a customer envelope. Didn't remember doing it. Looked at me like I'd done it.");
            await note("10/25 — Stared at my key ring a full minute. " + (F.OBEYED_MAN_D3 ? "Spare office key gone." : "Key's still there. I count it every hour now.") + "\nEnvelope in UNCLAIMED, nobody logged it: MERCER. Prints of their back yard AT NIGHT. Who is taking these??");
            if (F.OBEYED_FIRE_D3) await note("10/25 — Walt Muldoon's house burned down tonight. Joan heard it on the scanner.\nRay's street. Ray's leaves.");
            else await note("10/25 — Walt Muldoon called the store asking for Ray. Wouldn't say why. Said \"you tell that boy I'm still watching.\"");
            await note("Tues. I locked up and he was still in the back. I didn't let him in. Lights off. Standing by the developer in the dark, facing the wall. Didn't turn around when I said his name. Said it three times.");
            await note("When I hired him, Frank told me about the barn. '76. I said kids do things. I said it didn't matter.\nI said it like I believed it. I did believe it.");
            await note("Called Frank Mercer. Frank says he's just tired.\nHE IS NOT TIRED.");
            await note("I can hear him breathing on the other side of this door. Right now. He thinks I can't.");
            G.post.uChroma.value = 1.2;
            G.post.uNoise.value = .05;
            await note("The last line is pressed so hard the pen went through the paper:\nIF SOMETHING HAPPENS TO ME IT WAS");
            G.post.uNoise.value = 0;
            await note("Clipped to the back: one print. The darkroom, from the doorway, with the flash.\nSomeone standing by the developer, facing the wall. Green flannel.");
            G.post.uChroma.value = .3;
            res();
        }));
        ex("cabinet", "Open the cabinet", "Inside the top drawer: a cheap plastic stopwatch. Still running.\nHe does have a stopwatch.");
        G.whisper("He keeps a list.", 3000);
        G.done("look");
        G.task("leave", "Leave through the back door.");
        await promise(res => once("backdoor", "Open the back door", async () => {
            G.map.backDoor.visible = false;
            G.map.backDoor.col.off = true;
            A.creak();
            res();
        }));
        await G.waitFor(() => P.pos.x > SX + 10.3);
        G.done("leave");
        G.task("bus", "Catch the last bus home.");
        await takeBus("stop_strip", "nb", null, "", new Opt { riders = false, hello = "Last one tonight. You're lucky." });
    }

    async Task evening4(bool stayed) {
        G.setSky("night", 1);
        G.setRain(true);
        G.map.setNight(true);
        G.spawn("carol", C.carol, 12.5, 3.05, 0, "sit");
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit");
        G.spawn("lily", C.lily, 12.5, 5.45, PI, "sit");
        await walkHome();
        G.task("dinner", stayed ? "Sit down. They waited." : "Sit down for dinner.");
        await promise(res => once("table", "Sit down", async () => {
            await dinner(async () => {
                if (stayed) await say("MOM", "It's nine o'clock, Ray. Nine. We called the store. Nobody answered.");
                await say("DAD", "Dave called me at the plant.");
                await say("MOM", "Frank—");
                await say("DAD", "He says there's money missing. He says you've been standing in the back in the dark. He says Tina's scared of you. Tina.");
                var k = await choose(new[] { "I didn't take anything.", "(Say nothing.)" });
                await say("DAD", k == 0 ? "I didn't say you did. I'm asking what's going on with you." : "Ray. Look at me. Look at me.");
                if (F.OBEYED_FIRE_D3) {
                    await say("DAD", "And Walt Muldoon's house.");
                    await say("MOM", "Frank. Don't.");
                    await say("DAD", "(very quietly) I'm not saying it. I'm not saying anything. I'm saying a number.");
                    await say("DAD", "Thirteen.");
                    await note("Nobody moves. The rain on the window sounds like something frying.");
                }
                await say("MOM", "We're just worried, hon. That's all this is.");
                await say("SARAH", "Can I have Ray's corn?");
                await say("DAD", "(long breath) Eat your own corn, Sarah.");
            }, new[] { "ray", "carol", "lily" });
            G.done("dinner");
            res();
        }));
        each(new[] { "ray", "carol" }, G.despawn);
        G.despawn("lily");
        G.spawn("lily", C.lily, 11.2, 10.3, PI / 2, "floor");
        G.setSky("deepnight", 6000);
        await sl(400);
        await note("Mom and Dad go to bed early. Their door clicks shut.");
        G.task("bed", "Go to bed.");
        await G.waitFor(() => G.inZone("hall") || G.inZone("owen"));
        await bedtimeLily(async () => {
            await say("SARAH", "Ray. Mr. Patches doesn't want to sleep in my room anymore.");
            await say("SARAH", "He says there's somebody in the corner. Can he sleep in yours?");
            var k = await choose(new[] { "Sure, Sarah.", "There's nobody in the corner." });
            if (k == 0) {
                G.give("Mr. Patches");
                await say("SARAH", "Don't squish him.");
                F.HAS_BEAR = true;
            }
            else await say("SARAH", "(to the bear) He says there's nobody. (she doesn't believe him either)");
        });
        G.despawn("lily");
        var listened = false;
        G.on("parents_door", "Stand at their door and listen", async () => {
            listened = true;
            G.done("wrong4", "fade");
            F.OBEYED_LISTEN_D4 = true;
            lookAt("", 0);
            G.lockMove = true;
            await say("MOM (THROUGH THE DOOR)", "...I'm not saying that. I'm saying he isn't sleeping. It's like before.");
            await say("DAD (THROUGH THE DOOR)", "It's not like before.");
            if (F.OBEYED_WOMAN_D3) await say("MOM (THROUGH THE DOOR)", "He didn't eat it, Frank. Wednesday. He looked right at me and he didn't eat it." + (F.ATE_D4 ? " This morning he did. For me. He said it was for me." : " Not today either."));
            else await say("MOM (THROUGH THE DOOR)", "He's eating. I watch him. Every bite. Every morning. So why is it happening anyway?");
            if (F.OBEYED_FIRE_D3) {
                await say("DAD (THROUGH THE DOOR)", "...Walt's porch.");
                await say("MOM (THROUGH THE DOOR)", "Don't. Please don't.");
            }
            await say("DAD (THROUGH THE DOOR)", "Thirteen years we did everything Ames said. Every list. Every morning. Same station, same song, same minute.");
            await say("MOM (THROUGH THE DOOR)", "Six forty-seven.");
            await say("DAD (THROUGH THE DOOR)", "I know what time it is, Carol.");
            await say("MOM (THROUGH THE DOOR)", "I set it to the minute he called. The minute he picked up the Pruitts' phone and said come get me. So that every day, the worst minute of my life would be the minute he wakes up safe in his bed.");
            await say("MOM (THROUGH THE DOOR)", "(very small) Is that crazy?");
            await say("DAD (THROUGH THE DOOR)", "(a long time) No.");
            await say("DAD (THROUGH THE DOOR)", "Saturday I'll take him out to Tillery. Just him and me. I'll tell him all of it. He's old enough. He's been old enough.");
            await say("MOM (THROUGH THE DOOR)", "Sarah asked me if Ray's sick.");
            await say("DAD (THROUGH THE DOOR)", "What'd you tell her?");
            await say("MOM (THROUGH THE DOOR)", "(a long time) I told her he loves her.");
            G.lockMove = false;
            await sl(1200);
            G.whisper("Thirteen years of breakfast, sweetheart. Now you know what they really think of you.", 4800);
        }, new Opt { hold = 6, sound = "rub", sndEvery = 1.2 });
        await promise(res => once("owen_bed", "Go to sleep", async () => {
            G.done("bed");
            res();
        }));
        if (!listened) {
            F.DEFIED_LISTEN_D4 = true;
            G.done("wrong4", "hard");
        }
        await sleepNow(dream4);
    }

    /* ---------- DREAM 4: the thing that keeps time ---------- */
    async Task dream4() {
        var good = T() == 0;
        await G.load("labdream", "backroom", new Opt());
        A.amb("hall");
        G.post.uWobble.value = .4;
        G.breath.value = .5;
        G.post.uChroma.value = .8;
        G.post.uPulse.value = .3;
        // in Dave's chair, at Dave's desk: a shop dummy in his shirt and tie. Its face is a stopwatch.
        var mq = G.spawn("dummy", C.mannequin, 8.5, 1.75, PI, "sit");
        mq.anim = "still";
        mq.solid = false;
        G.spawn("man", C.man, 6.2, 8.2, PI / 2).anim = "still";
        var tickOn = true;
        var ticker = setInterval(() => {
            if (tickOn) A.watchTick(8.5, 1.75);
        }, 500);
        await G.fade(1, 1500);
        G.busy++;
        lookAt("man", .03);
        await say("THE MAN", "He's in his office. He's always in his office. Counting.");
        await say("THE MAN", "Every late bus. Every envelope. Every “sorry, Mr. Kessler.” Tick. Tick. Tick.");
        await say("THE MAN", "He wrote you down, Ray. Now he's afraid of what he wrote.");
        await say("THE MAN", "Your father told him about the barn, you know. The first day. Handed you over like a dog with a bite history.");
        G.busy--;
        G.task("wrong6", "stop the clock", new Opt { wrong = true });
        await G.waitNear(8.5, 2.6, 1.7);
        G.busy++;
        lookAt("dummy", -.15);
        await sl(900);
        mq.headTrack = true;
        mq.anim = null;
        await sl(1300);
        A.creak();
        G.faceOwen("dummy");
        await sl(700);
        await say("MR. KESSLER", "Bud?");
        if (good) {
            G.spawn("child", C.child, 8.4, 4.6, PI).anim = "still";
            lookAt("child", -.3);
            await say("THE CHILD", "You don't have to. You never did what they said. Not once.");
            await say("THE CHILD", "So none of it is real. Not the man. Not the woman. Not this. You can wake up now.");
            await choose(new[] { "(Wake up.)" });
            clearInterval(ticker);
            G.done("wrong6", "hard");
            G.cut();
            A.amb("none");
            G.busy = 0;
            await sl(2500);
            { await goodWake(); return; }
        }
        if (alive("kessler")) {
            // you went home that night, or you never took his key: the chair stays a chair, the clock keeps going
            await say("MR. KESSLER", F.OBEYED_OFFICE_D4 ? "You don't have a key, bud. You never took it off the ring." : "You went home, bud. I told you to go home, and you went home.");
            await note("It ticks. It goes on ticking. Your hands stay at your sides.");
            lookAt("man", .02);
            await say("THE MAN", "(very quietly) ...Fine.");
            await say("THE MAN", "He'll keep. Every house on that street has a clock in it, Ray.");
            clearInterval(ticker);
            G.done("wrong6", "hard");
            G.cut();
            A.amb("none");
            G.busy = 0;
            await sl(2500);
            { await day5(); return; }
        }
        lookAt("man", .02);
        G.faceDir(8.5, 1.75);
        G.busy--;
        await promise(res => once("dummy", "Stop the clock", () => res(), new Opt { at = () => (new Pt { x = 8.5, z = 1.75, r = 2 }), pri = 2 }));
        G.busy++;
        tickOn = false;
        G.cut();
        A.amb("none");
        A.thud();
        await sl(400);
        A.thud();
        await sl(3800);
        // after: on the floor, the face cracked, the ticking stopped
        G.despawn("dummy");
        var body = G.spawn("dummy", C.mannequinBroken, 8.7, 2.7, 0, "lie");
        body.anim = "still";
        body.p.g.rotation.set(0, PI / 2, PI / 2);
        body.p.g.position.set(8.4, .14, 2.6);
        body.solid = false;
        A.amb("quiet");
        G.post.uTint.value.set(1.1, .8, .8);
        standAt(8.5, 4.4, 0);
        P.pitch = -.6;
        await G.fade(1, 2500);
        await note("It's on the floor between the desk and the door. The glass on its face is broken.\nThe ticking has stopped. Everything has stopped.");
        await note("Your knuckles hurt. You don't look at them.");
        G.done("wrong6", "keep");
        G.busy = 0;
        G.task("wrong7", "get rid of it", new Opt { wrong = true });
        // the darkroom cloth; the back door; the alley
        await promise(res => once("dummy", "Wrap it in the darkroom cloth", () => res(), new Opt { at = () => (new Pt { x = 8.4, z = 2.6, r = 2.2 }), pri = 2, hold = 2.5, sound = "rub" }));
        G.despawn("dummy");
        G.carry("Something wrapped", "bundle", new Opt { slow = .42 });
        dragSoundWhileCarrying("Something wrapped", "drag_heavy");
        await note("It's lighter than it looks. It's heavier than it looks.");
        await promise(res => once("backdoor", "Open the back door", () => {
            G.map.backDoor.visible = false;
            G.map.backDoor.col.off = true;
            A.creak();
            G.map.bounds.x1 = 17.3;
            G.map.bounds.z0 = -.8;
            G.map.bounds.z1 = 12.8;
            res();
        }));
        G.spawn("man", C.man, 12.4, 10.6, PI).anim = "still";
        await promise(res => once("dumpster", "Put it in the dumpster", async () => {
            if (G.carrying != "Something wrapped") return;
            G.drop();
            A.dumpster();
            G.map.dumpLid.visible = true;
            res();
        }, new Opt { pri = 2 }));
        G.done("wrong7", "keep");
        G.busy++;
        lookAt("man", .02);
        await sl(800);
        await say("THE MAN", "“People come back.”");
        await say("THE MAN", "(almost kind) Nobody comes back for the unclaimed ones, Dave.");
        clearInterval(ticker);
        G.cut();
        A.amb("none");
        G.busy = 0;
        await sl(3000);
        await day5();
    }
}
}
