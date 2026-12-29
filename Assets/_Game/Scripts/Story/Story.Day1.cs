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
    CHAPTER 1 — DAY 1 (MONDAY)
    ====================================================================== */
    async Task day1() {
        await startDay(new Opt { day = 1, key = "day1", label = "MON  OCT 23 1989", chapter = "CHAPTER 1", chapterSub = "The Routine", card = "MONDAY" });
        G.inv.Clear();
        G.renderInv();
        G.spawn("carol", C.carol, 9.0, 1.05, PI);
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit");
        G.spawn("lily", C.lily, 12.4, 4.3, -PI / 2, "floor");
        G.bear(12.15, 0, 4.0, 0);
        placeRusty(true);
        G.spawn("abernathy", C.abernathy, -2.2, 15.5, PI / 2).anim = "rake";
        townLife(1);
        await G.fade(1, 1400);
        G.busy++;
        await wakeRadio(new[] {
            "—and that's 6:47 here on WHBK, Halbrook's home for the hits. Cool and clear today, highs in the mid-fifties.",
            "Good day to get those leaves up, folks, before the rain Thursday." });
        G.busy--;
        await getUp();
        G.task("kitchen", "Go to the kitchen.");
        await G.waitZone("kitchen");
        G.done("kitchen");
        G.busy++;
        face("carol");
        await say("MOM", "There he is. Did you sleep? You look like you didn't sleep. Your cereal's poured. List's on the fridge.");
        lookAt("ray", -.25);
        await say("DAD", "Garage light was on again when I got home.");
        var c = await choose(new[] { "That wasn't me.", "Sorry." });
        await say("DAD", c == 0 ? "Well, it wasn't your sister. And it wasn't the dog." : "Electric bill's not sorry.");
        await say("MOM", "Frank. He's been working.");
        await say("DAD", "I'm just saying. It's a switch. Up is on. Down is off. That's the whole thing.");
        await say("SARAH", "(from under the table) Up is on. Down is off.");
        G.faceTo("carol", 9.0, 0);
        G.npcs["ray"].headTrack = true;
        G.busy--;
        G.task("breakfast", "Eat breakfast.");
        G.task("fridge", "Read the list on the fridge.");
        G.on("carol", "Talk to Mom", () => say("MOM", G.isDone("breakfast") ? "Leaves first, hon. Then the trash. It's all on the list. It's always all on the list." : "Eat first. All of it. Then the list."));
        G.on("ray", "Talk to Dad", () => say("DAD", "Mm. Go on. I'm eating. (beat) You check the back gate last night?"));
        G.on("lily", "Talk to Sarah", () => say("SARAH", "I'm under the table. It's a cave. You can't come in, you're too big.\nYou used to fit. Mom says."));
        G.on("counter", "Eat your cereal", async () => {
            G.faceDir(8.3, 0);
            P.pitch = -.45;
            G.lockMove = true;
            var bowl = plateAt(8.3, .45, "bowl_cereal");
            bowl.position.y = .95;
            lookAt("carol", -.1);
            G.faceDir(8.3, 0);
            P.pitch = -.45;
            await eat(new Opt { n = 4, label = "Eat standing up" });
            bowl.visible = false;
            G.lockMove = false;
            await note("You eat standing up at the counter. It tastes a little like chalk at the bottom. It always has.");
            await note("Mom watches you finish. She always does. She only turns back to the sink after the last spoonful.");
            G.done("breakfast");
        });
        G.on("fridge", "Read the list", async () => {
            await note("RAY —\n1. Breakfast (ALL of it)\n2. Leaves (FRONT)\n3. Trash to curb\n4. Feed Rusty\n5. Milk on way home!!\nLove you. Mom");
            await note("There are thirteen years of lists under this one, held by the same magnet. The bottom ones are in big, careful letters. Written for a nine-year-old.");
            G.done("fridge");
            G.task("rake", "Rake the leaves.");
            G.task("trash", "Take the trash to the curb.");
            G.task("feed", "Feed Rusty.");
            G.progress("trash", 0, 2);
            ex("fridge", "Read the list", "1. Breakfast (ALL of it)  2. Leaves (FRONT)  3. Trash to curb  4. Feed Rusty  5. Milk on way home!!");
        });
        then(G.waitFor(() => G.isDone("fridge") && !G.inZone("kitchen") && !G.inZone("lily")), () => {
            G.despawn("lily");
            G.spawn("lily", C.lily, 2.3, 5.6, PI / 2, "floor");
            G.bear(2.75, 0, 5.3, -PI / 2);
            G.npcs["lily"].headTrack = true;
            G.on("lily", "Talk to Sarah", async () => {
                await say("SARAH", "Ray. Ray. Mr. Patches is having a party and you're invited but you have to sit on the floor because the chairs are for guests.");
                var k = await choose(new[] { "Okay. One cup.", "Later, Sarah. I've got leaves." });
                if (k == 0) {
                    for (var i = 0; i < 3; i++) {
                        A.pour();
                        setTimeout(A.clink, 350);
                        await note("(You pour tea into cup " + (i + 1) + ".)");
                    }
                    await say("SARAH", "That one's yours. That one's Mr. Patches. That one's for whoever comes.");
                    await say("SARAH", "Mr. Patches says you're his favorite. Don't tell Mom.");
                    F.PLAYED_LILY_D1 = true;
                }
                else {
                    await say("SARAH", "You always say later.");
                    await say("SARAH", "(to the bear) He always says later.");
                }
                G.on("lily", "Talk to Sarah", () => say("SARAH", k == 0 ? "Your cup's still there. You can come back." : "Mr. Patches isn't mad. He's just sad."));
            });
        });
        var poured = false; var came = false; var calls = 0;
        // the dog food lives in the garage; you carry the bag out to the bowl
        var bag = prop("dog_food", 20.55, .97, 1.45, -PI / 2);
        G.on("dogfood", "Pick up the dog food", async () => {
            bag.visible = false;
            G.carry("Dog food", "dog_food", new Opt());
            G.off("dogfood");
        });
        G.on("bowl", "Pour Rusty's food", async () => {
            if (G.carrying != "Dog food") { await note("The bowl's empty. The food's in the garage, on the workbench."); return; }
            poured = true;
            A.pour();
            setTimeout(A.pour, 300);
            G.map.bowlFood.visible = true;
            G.drop();
            bag.visible = true;
            await note(came ? "Rusty eats like he's never seen food before." : "You fill the bowl. Rusty doesn't come.\nHe's at the far corner of the yard, staring at the back fence.");
            G.off("bowl");
            if (came) G.done("feed");
        });
        G.on("rusty", "Call Rusty", async () => {
            calls++;
            if (calls == 1) {
                await say("RAY", "Rusty!");
                await note("He doesn't look away from the fence. Always the same post. Always the same spot, worn down to dirt.");
                await note("Probably a squirrel.");
                return;
            }
            await say("RAY", "Rusty. Come on, boy.");
            G.off("rusty");
            A.whine();
            then(G.walkTo("rusty", 13.9, -1.6, 2.2), () => {
                G.faceTo("rusty", 13.9, -.9);
                came = true;
                if (poured) G.done("feed");
                else note("He trots over and looks at the empty bowl. Then at you.");
            });
        }, new Opt { r = 14 });
        // the bins: one at a time, down the side of the house, out to the curb
        var binsOut = 0;
        dragSoundWhileCarrying("Trash bin");
        void takeBin() => G.on("bins", "Grab a trash bin", async () => {
            var b = G.map.bins[1 - binsOut];
            b.visible = false;
            b.col.off = true;
            G.carry("Trash bin", "trash_bin", new Opt { slow = .62 });
            G.off("bins");
            G.map.anchors["curb"] = new Pt { x = 22.9 + binsOut * .7, z = 20.2, r = 2.0 };
            G.on("curb", "Set the bin down at the curb", async () => {
                G.drop();
                b.visible = true;
                b.col.off = false;
                b.position.set(22.6 + binsOut * .7, 0, 19.9);
                b.col.box(22.3 + binsOut * .7, 19.6, 22.9 + binsOut * .7, 20.2);
                binsOut++;
                G.off("curb");
                A.thud();
                G.progress("trash", binsOut, 2);
                if (binsOut < 2) {
                    if (binsOut == 1) await note("One wheel squeaks the whole way. One more.");
                    takeBin();
                }
                else {
                    await note("Both bins at the curb. Somebody's already put their leaves out in paper bags across the street.");
                    G.done("trash");
                }
            }, new Opt { any = true });
        }, new Opt { r = 1.8 });
        takeBin();
        G.on("abernathy", "Talk to Mrs. Abernathy", () => say("MRS. ABERNATHY", "Morning, Ray. Good day for it."));
        setupRake(1, async (count, i) => {
            if (count != 3) return;
            face("abernathy");
            G.npcs["abernathy"].anim = null;
            await say("MRS. ABERNATHY", "You're doing it the way Harold did. Back to front. He always said you rake toward the house so the wind does half the work.");
            var k = await choose(new[] { "Huh. Okay.", "How is Harold?" });
            if (k == 1) {
                await say("MRS. ABERNATHY", "Oh, he's been gone eleven years, honey.");
                await say("MRS. ABERNATHY", "He'd still be out here, though. He never could stop at the end of a row. He'd just turn around and start the next one.");
            }
            await say("MRS. ABERNATHY", "Doesn't matter how you do it. They come back. Every morning, they come right back.");
            await say("MRS. ABERNATHY", "That's the nice thing about leaves. You always know what tomorrow's for.");
            G.faceTo("abernathy", -6, 15.5);
            G.npcs["abernathy"].anim = "rake";
            G.on("abernathy", "Talk to Mrs. Abernathy", () => say("MRS. ABERNATHY", "Same patch. Harold liked this patch."));
        });
        ex("garage_light", "Look at the light", "The garage light. Off now. Dad will check.");
        ex("table", "Look at the table", "Dad's eggs. Mom's coffee, going cold. A crayon under Sarah's chair.");
        await G.waitFor(() => G.isDone("fridge"));
        await G.waitTasks(new[] { "breakfast", "rake", "trash", "feed" });
        G.task("bus", "Catch the bus. The stop is at the end of Maple Court, on Route 9.");
        await takeBus("stop_maple", "sb", new[] { "breakfast", "rake", "trash", "feed" }, "Mom's list isn't done.");
        await work1();
    }

    async Task workArrive(Func<Task> kesslerLines, Opt o = null) {
        o ??= new Opt();
        G.task("work", o.label ?? "Go to work. Halbrook Photo & Print, across the road.");
        await G.waitZone("lab");
        G.done("work");
        A.amb("work");
        G.busy++;
        face("kessler");
        await kesslerLines();
        G.busy--;
    }

    async Task work1() {
        spawnS("kessler", C.kessler, 5.2, 3.0, -PI / 2).headTrack = true;
        spawnS("tina", C.tina, 8.2, 6.7, PI / 2);
        G.setSky("day", 20000);
        await workArrive(async () => {
            await say("MR. KESSLER", "Bud. Three minutes.");
            var c = await choose(new[] { "The bus was late.", "Sorry, Mr. Kessler." });
            await say("MR. KESSLER", (c == 0 ? "Bus is always late. That's why God made the earlier bus. " : "Don't be sorry. Be early. ") + "Restock the thirty-five millimeter, then the pickup drawer. Alphabetical. Last name. I'll check.");
            await say("TINA", "(from the back) He timed you. He has a little stopwatch. I've seen it.");
            await say("MR. KESSLER", "I do not have a stopwatch.");
            await say("TINA", "He has a stopwatch.");
        });
        G.task("restock", "Restock the film shelf.");
        G.task("sort", "Sort the pickup drawer.");
        G.on("kessler", "Talk to Mr. Kessler", () => say("MR. KESSLER", "Shelf. Drawer. Customers. In that order, bud. Order is the whole job. People trust you with their pictures, they're trusting you with order."));
        G.on("tina", "Talk to Tina", () => say("TINA", "The machine's making the noise again. If it catches fire, I'm leaving through the front.\n(beat) You'd go out the back. You're a back-door guy."));
        restockFilm("Twelve boxes of Kodak Gold 200. Yellow, yellow, yellow, yellow.\nTwelve little rooms where somebody's whole summer is going to live.");
        G.on("drawer", "Sort the pickup drawer", async () => {
            await sortDrawer(new[] { "HALLORAN", "ABBOTT", "FISK", "CASTELLANO", "DORN", "PRUITT" });
            await note("Abbott. Castellano. Dorn. Fisk. Halloran. Pruitt.\nAt the back of the drawer: a thick stack of envelopes in a rubber band, labeled UNCLAIMED.");
            await say("TINA", "Those are the ones nobody comes back for. Dave won't let us throw them out.");
            await say("TINA", "There's one in there from '76. The Pruitts. They left town after their barn burned down. Dropped off a roll the day before and never came back for it.");
            await say("MR. KESSLER", "People come back.");
            await say("TINA", "Nobody comes back, Dave.");
            await note("You don't look for the Pruitt envelope. You put the rubber band back exactly where it was.");
            G.done("sort");
        });
        ex("register", "Look at the register", "The register drawer sticks. You have to hit it with the side of your hand.");
        ex("paper", "Look at the machine", "The developing machine hums. Tina's taped a sign to it: DO NOT TALK TO IT.");
        ex("keyhook", "Look at the key ring", "Mr. Kessler's keys. Store, office, the back door, something tiny for a padlock.");
        await G.waitTasks(new[] { "restock", "sort" });
        await customer("customer", C.customer, async () => {
            await say("CUSTOMER", "Pickup for Abbott? Two rolls.");
            await findEnvelope("ABBOTT");
            await note("You ring her up. $7.89.");
            await say("CUSTOMER", "Oh, they came out dark. Everybody's eyes are red.");
            await say("CUSTOMER", "Well. That's how it was, I guess.");
        });
        await fiveOClock(async () => {
            face("kessler");
            await say("MR. KESSLER", "Good day, bud. See? Not hard.");
        });
        await qwik(1);
        await evening1();
    }

    /* work chores */
    void restockFilm(string text, Opt o = null) {
        o ??= new Opt();
        // carry the carton from the back room, then stack it box by box
        var SXB = SX + 7.95; var SZB = SZ + 10.4;
        var carton = prop("film_carton", SXB, 0, SZB);
        G.map.anchors["carton"] = new Pt { x = SXB, z = SZB, r = 1.6 };
        G.on("carton", "Pick up the film carton", () => {
            carton.visible = false;
            G.carry("Film carton", "film_carton", new Opt { slow = .85 });
            G.off("carton");
        });
        G.on("film_shelf", "Restock the film", async () => {
            if (G.carrying != "Film carton") { await note("The shelf's half empty. The new carton's in the back room, by the shelves."); return; }
            G.drop();
            G.faceDir(SX + 1.8, SZ + .2);
            P.pitch = -.1;
            await G.timing(new Opt { label = "Stack the boxes", n = o.n ?? 5, width = .2, speed = 2.6, accel = .06, onHit = _ => A.box(), onMiss = _ => A.clink() });
            await note(text);
            G.off("film_shelf");
            G.done("restock");
        });
    }

    async Task sortDrawer(string[] names) {
        await G.pick(new Opt { title = "PICKUP DRAWER — put them in order (A to Z)", items = names, order = "alpha", subFn = (s, w) => w > 0 ? "Last name. Alphabetical. " + (w > 2 ? "Come on, bud." : "") : "Pick the one that goes first." });
    }

    async Task findEnvelope(string name, string[] extra = null) {
        var pool = new[] { "ABBOTT", "CASTELLANO", "DORN", "FERRIS", "FISK", "HALLORAN", "DORSEY", "STEINER", "PRUITT", "WHITFIELD", "REYES" }.Where(n => n != name).ToList();
        var items = join(new[] { name }, extra).ToList();
        while (items.len() < 6) {
            var k = Math.floor(Math.random() * pool.len());
            items.push(pool[k]);
            pool.RemoveAt(k);
        }
        shuffle(items);
        await G.pick(new Opt { title = "Find the envelope: " + name, items = items.ToArray(), target = name, subFn = (s, w) => w > 0 ? "Not that one." : "" });
    }

    async Task customer(string id, string def, Func<Task> lines) {
        spawnS(id, def, -2, 2.2, PI / 2);
        await walkS(id, new[] { new double[] { 1, 2.2 }, new double[] { 2.9, 2.5 } });
        faceS(id, 5, 2.5);
        G.npcs[id].headTrack = true;
        G.task("customer", "Help the customer at the register.");
        await promise(res => once(id, "Help the customer", async () => {
            face(id);
            await lines();
            G.done("customer");
            res();
        }, new Opt { r = 2.4 }));
        G.npcs[id].headTrack = false;
        await walkS(id, new[] { new double[] { 1, 2.2 }, new double[] { -3, 2.2 } });
        G.despawn(id);
    }

    async Task fiveOClock(Func<Task> lines) {
        G.busy++;
        await G.fade(0, 800);
        await G.card("5:00 PM", 1500);
        G.setSky("evening", 1);
        G.map.setNight(true);
        if (G.npcs["kessler"]) {
            G.npcs["kessler"].p.g.position.set(SX + 5.2, 0, SZ + 3.0);
        }
        await G.fade(1, 800);
        await lines();
        G.busy--;
    }

    async Task qwik(int day) {
        spawnS("benny", C.benny, 2.9, 17.7, -PI / 2).headTrack = true;
        if (day == 1) {
            var milk = false;
            G.task("milk", "Buy milk at the Qwik Stop, next door.");
            G.on("milk", "Take a carton of milk", async () => {
                milk = true;
                G.give("Milk");
                await note("Whole milk. The carton is sweating.");
                G.off("milk");
            });
            G.on("benny", "Pay", async () => {
                if (!milk) { await say("BENNY", "(not looking up from his magazine) Mm-hm."); return; }
                await say("BENNY", "(not looking up from his magazine) Two-nineteen.");
                await say("BENNY", "You want a bag? Nobody wants a bag.");
                G.done("milk");
                G.on("benny", "Talk to Benny", () => say("BENNY", "Same magazine. I'm reading it slower this time."));
            });
            await G.waitTasks(new[] { "milk" });
        }
        else G.on("benny", "Talk to Benny", () => say("BENNY", pick(new[] {
            "",
            "",
            "Back again? You want a bag? Nobody wants a bag.",
            "You look like you been standing outside all night, man.",
            "It's coming down out there. Take a bag. For your head." }, day, "Hey.")));
        G.task("bus", "Take the bus home. The stop is in front of the lot.");
        await takeBus("stop_strip", "nb", null, "", new Opt { child = day == 4 });
    }

    async Task walkHome() {
        G.task("gohome", "Walk home. Cross Route 9, then down Maple Court to number 14.");
        await G.waitZone("house");
        G.done("gohome");
        A.amb("house");
    }

    async Task evening1() {
        G.spawn("carol", C.carol, 10.8, 1.15, PI).anim = "stir";
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit");
        G.spawn("lily", C.lily, 11.2, 10.3, PI / 2, "floor");
        G.despawn("rusty");
        placeRusty(false);
        G.despawn("abernathy");
        if (G.npcs["jogger"]) G.despawn("jogger");
        G.despawn("kidpark");
        G.map.swingK = 0;
        await walkHome();
        G.take("Milk");
        G.task("dinner", "Sit down for dinner.");
        G.on("carol", "Talk to Mom", () => say("MOM", "Sit, sit. Put the milk in the fridge. Thank you, hon."));
        G.on("ray", "Talk to Dad", () => say("DAD", "Shift's at nine. Eat."));
        G.on("lily", "Talk to Sarah", () => say("SARAH", "Shh. It's the good part."));
        await promise(res => once("table", "Sit down", async () => {
            await dinner(async () => {
                await say("MOM", "Did you look at the brochure?");
                await choose(new[] { "Not yet.", "I'll look at it." });
                await say("DAD", "Twenty-two years old.");
                await say("MOM", "Frank.");
                await say("DAD", "I'm not saying anything. I'm saying a number.");
                await say("SARAH", "I'm seven.");
                await say("DAD", "(softening) That's a good number.");
            }, new[] { "ray", "carol", "lily" });
            G.done("dinner");
            res();
        }));
        G.despawn("ray");
        G.spawn("carol", C.carol, 9.6, 1.05, PI).anim = "stir";
        G.spawn("lily", C.lily, 11.2, 10.3, PI / 2, "floor");
        G.on("lily", "Talk to Sarah", () => say("SARAH", "Dad says I can stay up until the end of this one."));
        G.on("carol", "Talk to Mom", () => say("MOM", "I'll do these. Go relax."));
        G.setSky("night", 9000);
        blinkMachine();
        G.task("machine", "Check the answering machine.");
        await promise(res => once("phone", "Play the message", async () => {
            A.beep();
            stopMachine();
            await say("MR. KESSLER (MACHINE)", "Ray, it's Dave. Dave Kessler. Can you do Wednesday open? Tina's got her thing. Okay. Thanks, bud.");
            await sl(1800);
            A.click();
            await note("A long pause before the click. Like he was going to say something else.\nLike he was listening to find out if anyone was there.");
            G.done("machine");
            ex("phone", "Look at the machine", "No new messages.");
            res();
        }));
        G.task("bed", "Go to bed.");
        await G.waitZone("owen");
        await bedtimeLily(async () => {
            await say("SARAH", "Night, Ray.");
            await say("SARAH", "(making the bear wave) Mr. Patches says night too.");
        });
        await promise(res => once("owen_bed", "Go to sleep", async () => {
            G.done("bed");
            res();
        }));
        await sleepNow(dream1);
    }

    /* ---------- DREAM 1: the red street ---------- */
    async Task dream1() {
        await G.load("redstreet", "owen_bed", new Opt());
        houseExamines(1);
        A.amb("dream");
        lieDown();
        ex("owen_window", "Look outside", "Mrs. Abernathy's yard is empty. Her rake is standing straight up in the grass.");
        ex("owen_desk", "Look at the desk", "The brochure. Every page is the same photo of a smiling student.");
        ex("owen_photo", "Look at the photo", "The lake photo. Everyone is squinting. You're not in it. Dad's hand is on nobody's shoulder.");
        ex("owen_radio", "Look at the clock radio", "6:47. 6:47. 6:47. The colon isn't blinking. It's holding its breath.");
        ex("owen_closet", "Open the closet", "The shoebox is open. Inside, a child's drawing of a barn, colored in orange all the way to the edges of the paper.\nThere's a little figure in the corner of the field. It's holding something small and bright.");
        ex("fridge", "Read the list", "RAY —\n1. Leaves\n2. Leaves\n3. Leaves\n4. Leaves\nLove you love you love you love you");
        ex("table", "Look at the table", "The table is set for four. Full plates of meatloaf. Cold and grey.");
        ex("mailbox", "Check the mailbox", "14.");
        ex("bowl", "Look at Rusty's bowl", "Full. Rusty isn't here.");
        ex("tv_living", "Change the channel", "Every channel is the same channel. You can't tell what it's showing.");
        G.off("bath_mirror");
        await G.fade(1, 1600);
        G.busy++;
        A.click();
        await say("WHBK RADIO", "—good day to get those leaves up, folks. Good day to get those leaves up. Good day to—", new Opt { speed = 30 });
        A.radioStatic(.6);
        G.busy--;
        await getUp();
        var whine = setInterval(() => {
            if (G.map.name == "redstreet" && G.busy == 0) A.whine();
        }, 7000);
        G.map.updates.push(() => {
            var d = Math.hypot(P.pos.x - 2.1, P.pos.z + 9.3);
            G.speedMul = G.inZone("backyard") ? (d < 11 ? .5 : .8) : 1;
        });
        each(new[] { "man", "woman", "child" }, (id, i) => {
            G.spawn(id, C.of(id), 1.3 + i * .8, -9.3 - (i == 1 ? .15 : 0), PI).anim = "still";
        });
        await G.waitFor(() => G.inZone("backyard") && Math.hypot(P.pos.x - 2.1, P.pos.z + 9.3) < 4.6, toTheFence);
        clearInterval(whine);
        G.busy++;
        G.lookEase(2.1, -9.3, .05, 900);
        await sl(800);
        each(new[] { "man", "woman", "child" }, G.faceOwen);
        await sl(1400);
        await say("THE MAN", "There he is.");
        await say("THE WOMAN", "Oh, look at you. You got so tall.");
        await sl(800);
        await say("THE MAN", "Twenty-two years old. Raking leaves for his mother.");
        await say("THE WOMAN", "She still leaves him lists. Isn't that sweet. Thirteen years of lists. Like he'd forget how to stand up without one.");
        var c = await choose(new[] { "Who are you?", "I'm dreaming.", "(Say nothing.)" });
        if (c == 0) {
            await say("THE WOMAN", "(hurt, gently) Sweetheart. You used to know. You used to set a place for us.");
            await say("THE WOMAN", "Your sister still does. One cup for whoever comes.");
        }
        if (c == 1) await say("THE MAN", "Sure. And the bus is real, and the drawer is real, and the little man with the stopwatch. Tell me which one's the dream, Ray. I'll wait.");
        if (c == 2) await say("THE MAN", "That's all right. He was never a talker. They made sure of that.");
        await say("THE MAN", "We're not here to bother you. We came to see how you turned out.");
        await say("THE MAN", "And look at it. The same bus. The same drawer. Other people's pictures, in alphabetical order. You don't even get to keep your own.");
        await say("THE WOMAN", "Don't be hard on him. He's tired. (to you) Aren't you tired, sweetheart?");
        lookAt("child", -.2);
        await note("The boy doesn't say anything. He's in blue pajamas, holding a stuffed monkey by one arm.\nHe isn't looking at your face. He's looking at your hands.");
        lookAt("woman");
        await say("THE WOMAN", "We'll talk more. There's no rush. We're not going anywhere.");
        await say("THE WOMAN", "We never did.");
        await sl(1200);
        for (var i = 0; i < 6; i++) {
            A.tick();
            await sl(140);
        }
        await sl(500);
        A.clash();
        G.map.copyWin.color.set(0xffd890);
        G.map.copyWin.emissive.set(0xffb860);
        G.map.setHouseLights(true, 1.3);
        await sl(1600);
        G.cut();
        A.amb("none");
        G.busy = 0;
        await sl(1600);
        await day2();
    }
}
}
