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
    ENDING 2 (all of it): the papers, then twenty years later
    ====================================================================== */
    async Task ending() {
        G.clearTasks();
        G.setDay("");
        saveCh("day1");
        await G.load("papers", "top", new Opt());
        A.amb("none");
        var papers = new[] { new News { x = -1.1, z = -.4, r = .06, mast = "THE HALBROOK HERALD", date = "MONDAY, OCTOBER 30, 1989 · 25 CENTS", head = "TWELVE DEAD ON MAPLE COURT", sub = "Mercer, 22, found in the woods off Route 9", cap = "Maple Court, Sunday morning." }, new News { x = 0, z = -.3, r = -.05, mast = "The Evening Ledger", date = "TUESDAY, OCTOBER 31, 1989", head = "THE QUIET BOY", sub = "Neighbors, co-workers: \"He raked our leaves\"", cap = "Ray Mercer, Halbrook High, 1985." }, new News { x = 1.1, z = -.45, r = .1, mast = "THE HALBROOK HERALD", date = "FRIDAY, NOVEMBER 3, 1989", head = "MISSING SHOP OWNER: COUNTY SEARCHES LANDFILL", sub = "Family of Dave Kessler asks for privacy", cap = "Ridgeway Photo, Route 9." }, new News { x = -.55, z = .75, r = -.08, mast = "NATIONAL WEEKLY", date = "NOVEMBER 13, 1989", head = "THE SLEEPWALKER OF HALBROOK", sub = "Did a whole town keep a secret for thirteen years?", cap = "Where he was found." }, new News { x = .6, z = .8, r = .04, mast = "THE HALBROOK HERALD", date = "SATURDAY, OCTOBER 27, 1990", head = "ONE YEAR LATER, A STREET WITH NO ONE ON IT", sub = "Maple Court's last house sold this week. Nobody rakes the leaves." } };
        each(papers, (p, i) => G.paper(p.x, .795 + i * .004, p.z, p.r, "paper_" + i));
        for (var i = 0; i < 12; i++) prop("polaroid", (Math.random() - .5) * 3.2, .792 + i * .001, .75 + Math.random() * .5, Math.random() * 6);
        var st = 0.0;
        G.map.updates.push(dt => {
            st += dt;
        });
        G.busy++;
        A.music(null, new Opt { fade = 2 });
        foreach (var p in papers) {
            G.cut();
            await sl(450);
            st = 0;
            G.camOverride = cam => {
                var k = Math.min(1, st / 5);
                cam.fov = 50;
                cam.position.set(p.x + Math.sin(p.r) * .02, 1.56 - k * .08, p.z + .14);
                cam.lookAt(p.x, .8, p.z - .01);
            };
            G.post.uFade.value = 1;
            A.rub();
            await sl(4300);
        }
        G.cut();
        G.camOverride = null;
        await sl(1800);
        G.busy = 0;
        await tina2009();
    }

    async Task tina2009() {
        await G.card("TWENTY YEARS LATER", 3000);
        await G.load("tina", "view", new Opt());
        A.amb("quiet");
        A.rainLoop(true);
        G.setDay("");
        var t = G.spawn("tina", PEOPLE.tinaOld, 1.82, 1.22, PI, "sit");
        t.anim = "still";
        var st = 0.0;
        G.map.updates.push(dt => {
            st += dt;
        });
        double ek(double a, double d) {
            var k = Math.min(1, Math.max(0, (st - a) / d));
            return k * k * (3 - 2 * k);
        }
        G.camOverride = cam => {
            var k = ek(0, 40);
            cam.fov = 55;
            cam.position.set(3.9 - k * 1.4, 1.55 - k * .25, 3.7 - k * 1.7);
            cam.lookAt(1.85, 1.0, .45);
        };
        await G.fade(1, 2500);
        G.busy++;
        await note("October 23rd, 2009. Twenty years to the day.");
        await note("Tina still keeps photo-counter hours. Up before six. Tea, black, two sugars.\nShe hasn't slept a whole night through since 1989.");
        async Task type(string s) {
            A.tick();
            await say("TINA (TYPING)", s);
        }
        await type("Everybody on Maple Court raked their leaves on Saturdays. Ray Mercer raked his every single day.");
        await type("Mrs. Abernathy. The Kowalskis. The Whitfields. Walt Muldoon. Pastor Lowell. Frank and Carol. Sarah, who was seven.");
        await type("And Dave, who gave him a job because Frank asked, and counted his keys every hour that last week, and still didn't let him go.");
        await type("They're all gone. I'm the only one left who worked with him. The only one who heard him say, in a little voice like a kid's: they're almost done.");
        await note("She stops. She drinks her tea. It went cold an hour ago. She drinks it anyway.");
        await type("People ask me if I saw it coming. I saw him every day that week. I saw a tired boy.");
        await type("Nobody on that street ever asked him what he dreamed about. I didn't either.");
        await note("She scrolls up to the title page. It's been blank for twenty years.\nShe types three words.");
        G.map.screenText("WHEN|I SLEEP");
        A.tick();
        await sl(2200);
        // she never sets it
        G.map.clock.set("6:47");
        A.click();
        await say("WHBK RADIO", "—and that's 6:47 here on WHBK, Halbrook's home for the hits. Cool and clear today—");
        await note("She never sets the alarm on that radio. She hasn't, since 1989.");
        t.headTrack = true;
        await sl(1800);
        await say("TINA", "(very quietly) ...Ray?");
        await sl(1200);
        A.rainLoop(false);
        A.amb("none");
        await G.fade(0, 4000);
        G.busy = 0;
        G.camOverride = null;
        showEnd("bad");
    }

    /* ======================================================================
    ENDING 1 (none of it): it was all a dream. Monday again, and everybody's here.
    ====================================================================== */
    async Task goodWake() {
        G.clearTasks();
        saveCh("day1");
        await G.load("town", "owen_bed", new Opt { time = "morning", day = 1, binsCurb = false });
        A.amb("house");
        G.map.setHouseLights(true, .6);
        G.setDay("MON  OCT 23 1989");
        A.music("morning", new Opt { day = 1, restart = true });
        G.spawn("carol", C.carol, 9.0, 1.05, PI);
        G.spawn("ray", C.ray, 11.5, 3.05, 0, "sit").headTrack = true;
        G.spawn("lily", C.lily, 12.5, 5.45, PI, "sit").headTrack = true;
        townLife(1);
        lieDown();
        await G.fade(1, 2500);
        G.busy++;
        await wakeRadio(new[] {
            "—and that's 6:47 here on WHBK, Halbrook's home for the hits. Cool and clear today, highs in the mid-fifties.",
            "Monday, October twenty-third. Good day to get those leaves up, folks, before the rain Thursday." });
        await note("Monday.\nIt's Monday again.");
        await say("MOM", "(from the kitchen) Ray! Leaves, hon!");
        G.busy--;
        await getUp();
        G.task("kitchen", "Go to the kitchen.");
        await G.waitZone("kitchen");
        G.done("kitchen");
        G.busy++;
        lookAt("ray", -.25);
        await say("DAD", "Morning, bud. You look like you saw a ghost.");
        var k = await choose(new[] { "I had a dream.", "Morning, Dad." });
        if (k == 0) {
            await say("DAD", "Yeah? Good one or bad one?");
            var b = await choose(new[] { "A long one.", "I don't remember it." });
            await say("DAD", b == 0 ? "(he folds his paper) Those are the worst. Eat something. It goes." : "Best kind.");
        }
        face("carol");
        await say("MOM", "Eggs or cereal, hon?");
        await choose(new[] { "Eggs.", "Cereal." });
        await say("MOM", "(on her way past she touches your cheek, just once) You sleep okay?");
        lookAt("lily", -.4);
        await say("SARAH", "Mr. Patches had a bad dream too. Everybody on the street was gone.");
        await say("SARAH", "Then he woke up, and everybody wasn't.");
        G.busy--;
        G.task("out", "Go outside.");
        G.spawn("abe", C.abernathy, -6.5, 16.6, PI / 2).anim = "rake";
        G.spawn("walt", C.muldoon, 33.6, 20.4, 0).headTrack = true;
        await G.waitZone("frontyard");
        G.done("out");
        G.busy++;
        G.lockMove = true;
        var abe = G.npcPos("abe");
        G.lookEase(abe.x, abe.z, -.05, 1400);
        await sl(1500);
        await note("Mrs. Abernathy is out on her lawn with her rake. She stops, and lifts her hand.\nYou wave back.");
        G.lookEase(33.6, 20.4, -.05, 1600);
        await sl(1700);
        await note("Mr. Muldoon's out on his porch with his coffee, like every Monday. His porch is just a porch.");
        await note("Everybody on Maple Court is right where they're supposed to be.\nThe leaves are all over the yard. Every single one of them.");
        // up and away: the street, in the morning, with everyone on it
        var p0 = P.pos.clone(); var yaw0 = P.yaw;
        var t = 0.0;
        var me = P.model;
        me.g.position.set(p0.x, 0, p0.z);
        me.g.rotation.y = yaw0 + PI;
        A.music("endGood", new Opt { fadeIn = 4 });
        G.map.updates.push(dt => {
            t += dt;
            me.g.visible = t > 1.4;
        });
        G.camOverride = cam => {
            double ease(double q) { q = Math.clamp(q, 0, 1); return q * q * (3 - 2 * q); }
            // out from under the porch first, then up, and back over the roof
            var k = ease(t / 16); double yard = Math.max(p0.z, 17.4), out_ = p0.z + (yard - p0.z) * ease(t / 2.6), z = out_ + (p0.z - 3 - out_) * ease((t - 7) / 8);
            cam.position.set(p0.x, 1.7 + k * 14, z);
            cam.lookAt(p0.x + 2, 0, p0.z + 9 + k * 3);
            cam.fov = 60;
        };
        await sl(9000);
        G.whisper("It was all a dream.", 4000);
        await sl(6000);
        await G.fade(0, 4500);
        G.busy = 0;
        G.camOverride = null;
        showEnd("good");
    }

    /* ======================================================================
    ENDING 3 (some of it): the one you spared stops you. A trial. Thirty years. The roof.
    ====================================================================== */
    async Task tackled() {
        G.busy++;
        G.lockMove = true;
        G.showTool = "camera";
        var who = spared(); var NAME = SPARED[who][0]; var def = sparedDef();
        await sl(900);
        // he comes up the street behind you, running
        var f = G.fwd(); var sx = Math.clamp(P.pos.x - (f.x >= 0 ? 13 : -13), -40, 46); var sz = 24.2;
        var st = G.spawn("stopper", def, sx, sz, Math.atan2(P.pos.x - sx, P.pos.z - sz));
        st.solid = false;
        A.shout();
        G.whisper(who == "dad" ? "RAY!" : "RAY! RAY, STOP!", 1500);
        await sl(400);
        G.lookEase(sx, sz, 0, 450);
        await sl(550);
        await say(NAME, new Strmap { ["kessler"] = "Bud. Bud, put it down. Put it down!", ["muldoon"] = "Ray Mercer, you put that thing down right now, son.", ["dad"] = "Ray. It's me. It's Dad. Put it down." }[who]);
        G.walkTo("stopper", P.pos.x, P.pos.z, 5.5);
        await race(G.waitFor(() => {
            var q = G.npcPos("stopper");
            return q == null || Math.hypot(q.x - P.pos.x, q.z - P.pos.z) < 1.15;
        }), sl(6000));
        A.thud();
        A.shout();
        G.shake = .06;
        G.despawn("stopper");
        // down in the street; the camera goes off in the gutter
        for (var i = 0; i < 14; i++) {
            P.pitch = Math.min(1.25, P.pitch + .13);
            G.eye = Math.max(.22, G.eye - .1);
            G.roll += .05;
            await sl(28);
        }
        G.showTool = null;
        A.shutter();
        G.flash(700);
        await sl(500);
        G.cut();
        G.shake = 0;
        G.roll = 0;
        await sl(700);
        // the two of you in the street, never more than a second at a time
        var x0 = P.pos.x; var z0 = P.pos.z;
        var me = P.model;
        me.g.visible = true;
        var him = G.spawn("stopper", def, x0 + .55, z0 + .2, 0);
        him.anim = "still";
        him.solid = false;
        var t = 0.0;
        G.map.updates.push(dt => {
            t += dt;
            var ph = t * 9; var j = Math.sin(ph) * .12; var k = Math.cos(ph * 1.3) * .1;
            me.g.position.set(x0 + j, 0, z0 + k);
            me.g.rotation.set(Math.sin(ph * .7) * .35, 1.2 + Math.sin(ph * .5) * .6, Math.cos(ph) * .2);
            if (G.npcs["stopper"]) {
                var g = him.p.g;
                g.position.set(x0 + .55 - j, 0, z0 + .2 - k);
                g.rotation.set(-Math.sin(ph * .8) * .35, -1.9 + Math.cos(ph * .6) * .6, Math.sin(ph) * .2);
            }
            me.struggle(ph);
            him.struggle(ph + 1);
        });
        A.siren(true);
        var shots = new (Action<G.Cam>, double)[] { (cam => {
            cam.fov = 55;
            cam.position.set(x0 - 4.5 + Math.sin(t * 13) * .05, 1.1 + Math.sin(t * 17) * .04, z0 + 2.5);
            cam.lookAt(x0 + .3, .9, z0);
        }, 900), (cam => {
            cam.fov = 40;
            cam.position.set(x0 + 3.2, .4, z0 - 2.6 + Math.sin(t * 11) * .06);
            cam.lookAt(x0 + .2, .7, z0 + .1);
        }, 700), (cam => {
            cam.fov = 70;
            cam.position.set(x0 + .8, 4.5, z0 + 1.6);
            cam.lookAt(x0 + .25, 0, z0 + .1);
        }, 800), (cam => {
            cam.fov = 35;
            cam.position.set(x0 - 2, .25, z0 - 1.5);
            cam.lookAt(x0, .3, z0);
        }, 650) };
        for (var i = 0; i < shots.len(); i++) {
            G.camOverride = shots[i].Item1;
            G.post.uFade.value = 1;
            A.thud();
            G.shake = .02;
            if (i == 3) {
                A.shutter();
                G.flash(400);
            }
            await sl(shots[i].Item2);
            G.cut();
            G.shake = 0;
            await sl(260);
        }
        G.camOverride = null;
        me.g.visible = false;
        G.despawn("stopper");
        await sl(1400);
        await say(NAME, new Strmap { ["kessler"] = "(out of breath, somewhere over you) I've got you, bud. I've got you. Stay down.", ["muldoon"] = "(out of breath, somewhere over you) Stay down, son. Just stay down. It's over.", ["dad"] = "(out of breath, somewhere over you) I've got you, bud. I've got you. I came this time." }[who]);
        A.chatter();
        await say("POLICE RADIO", "—we have him. Repeat, Mercer is in custody. Maple Court. Send everybody.");
        await sl(1500);
        A.siren(false);
        A.amb("none");
        G.busy = 0;
        await courtroom();
    }

    async Task courtroom() {
        G.clearTasks();
        G.setDay("");
        G.inv.Clear();
        G.renderInv();
        await G.card("MARCH 1990", 2600, "Halbrook County Superior Court");
        await G.load("court", "defense", new Opt());
        A.amb("quiet");
        var who = spared(); var NAME = SPARED[who][0];
        var judge = G.spawn("judge", PEOPLE.judge, 0, -8.35, 0, "sit");
        judge.p.g.position.y = .42;
        judge.headTrack = true;
        G.spawn("lawyer", PEOPLE.lawyer, -3.7, -2.25, PI, "sit");
        G.spawn("prosecutor", PEOPLE.prosecutor, 3.4, -2.25, PI, "sit");
        G.spawn("bailiff", PEOPLE.bailiff, -5.7, -1.7, PI / 2).anim = "still";
        each(G.map.jurySeats, (seat, i) => {
            var (x, z) = seat;
            var n = G.spawn("jury" + i, FOLK[i % FOLK.len()], x, z, -PI / 2, "sit");
            n.p.g.position.y = .22;
            n.headTrack = true;
        });
        var gal = new[] { new double[] { -5.6, 1.9 }, new double[] { -4.4, 1.9 }, new double[] { -3.0, 3.15 }, new double[] { 2.2, .65 }, new double[] { 3.6, .65 }, new double[] { 5.2, 1.9 }, new double[] { -5.0, 4.4 }, new double[] { 4.4, 4.4 } };
        each(gal, (q0, i) => {
            var (x, z) = q0;
            G.spawn("gal" + i, FOLK[(i + 3) % FOLK.len()], x, z, PI, "sit").headTrack = true;
        });
        G.spawn("spared", sparedDef(), -2.0, .65, PI, "sit").headTrack = true;
        sitAt(-2.6, -2.25, -2.6, -8.3);
        await G.fade(1, 2200);
        G.busy++;
        await sl(800);
        lookAt("bailiff", .02);
        await say("THE BAILIFF", "The defendant will rise.");
        standAt(-2.6, -2.25, 0);
        G.lockMove = true;
        lookAt("judge", .12);
        await say("JUDGE HOLLOWAY", "Ray Mercer. The jury has returned its verdict, and it has found you guilty on every count.");
        var counts = new List<string> { alive("dad") ? "the murders of Carol Mercer and Sarah Mercer, and the attempted murder of Frank Mercer" : "the murders of Frank, Carol and Sarah Mercer" };
        if (!alive("kessler")) counts.push("the murder of David Kessler");
        counts.push("the murders of six of your neighbors on Maple Court, whose names this court has read into the record, and will not read again");
        if (F.OBEYED_FIRE_D3) counts.push("the burning of the home of Walter Muldoon");
        foreach (var c in counts) await say("JUDGE HOLLOWAY", "For " + c + ".");
        await say("JUDGE HOLLOWAY", "Does the defendant wish to say anything before sentence is passed?");
        var k = await choose(new[] { "They told me to.", "I'm sorry.", "(Say nothing.)" });
        if (k == 0) await say("JUDGE HOLLOWAY", "(a long pause) Your doctors have explained to this court who \"they\" are, Mr. Mercer. The jury didn't believe them. Neither do I.");
        else if (k == 1) await say("JUDGE HOLLOWAY", "(he looks at you over his glasses for a long time) I believe that you are. It doesn't change what I have to do.");
        else await say("JUDGE HOLLOWAY", "Very well.");
        await say("JUDGE HOLLOWAY", "It is the judgment of this court that you be taken from this place to the state prison at Halbrook, and there be put to death, on a date to be set.");
        A.thud();
        await sl(900);
        await note("Somebody behind you starts to cry. Somebody else says Good. Out loud. Nobody tells them to be quiet.");
        G.lockLook = false;
        lookAt("spared", -.08);
        await sl(900);
        await say(NAME, new Strmap { ["kessler"] = "(he won't quite look at you) People come back, bud. I always said that. I'm sorry it had to be like this.", ["muldoon"] = "(his hat in both hands) I'd have brought you a pie, son. Every Sunday. You only had to knock.", ["dad"] = "(he looks right at you; he doesn't look away once) I'm here, bud. I'm not going anywhere. I'm here." }[who]);
        await say("THE BAILIFF", "Let's go.");
        await G.fade(0, 2500);
        G.busy = 0;
        await prison();
    }

    async Task prison() {
        G.clearTasks();
        var who = spared();
        await G.card("HALBROOK STATE PRISON", 2600, "Death row. Block D, cell 6.");
        await G.load("cellblock", "cot", new Opt { tally = 3 });
        A.amb("quiet");
        G.setDay("1990");
        standAt(1.6, -1.9, PI);
        await G.fade(1, 2000);
        G.busy++;
        await note("Five steps from the bars to the back wall. You count them every night.");
        await note("The first month you don't sleep at all. You're afraid of who'll be waiting for you.\nNobody's waiting. They don't come. Not once.");
        G.busy--;
        G.task("wait", "Wait.");
        await sl(5000);
        var letters = new Strmap { ["kessler"] = "A letter from Dave Kessler. Two lines.\n“I kept your last roll of film. I never developed it. I don't think I ever will.”", ["muldoon"] = "A card from Walt Muldoon, in the shaky hand of a very old man.\n“I left a pie on your folks' step every Sunday for a year. Nobody ever took it in.”", ["dad"] = "A letter from your father. He's written every month for nineteen years. He's never missed one. You've never written back.\nThis one says: I still listen for the radio." };
        var beats = new[] { ("1997", 2560, "Seven years. Your appeals run out one at a time, like porch lights going off along Maple Court."), ("2009", 6950, letters[who]), (null, 0, "And a hardcover in a padded envelope. WHEN I SLEEP. The photo on the back is Tina, from the photo counter, twenty years older.\nYou don't open it. You put it on the shelf with the letters.") };
        foreach (var (y, n, text) in beats) {
            G.busy++;
            if (y != null) {
                await G.fade(0, 1400);
                G.map.setTally(n);
                G.setDay(y);
                await G.card(y, 1800);
                standAt(1.6, -1.9, PI);
                await G.fade(1, 1400);
            }
            else G.map.book.visible = true;
            await note(text);
            G.busy--;
            await sl(1500);
        }
        G.done("wait");
        G.busy++;
        await G.fade(0, 1800);
        await G.card("THIRTY YEARS LATER", 3000);
        await G.card("OCTOBER 2019", 2000);
        G.map.setTally(10950);
        G.map.book.visible = true;
        G.setDay("OCT 2019");
        standAt(1.6, -1.2, PI);
        var guard = G.spawn("guard", PEOPLE.guard, 8, 1.6, -PI / 2);
        await G.fade(1, 1800);
        await G.walkTo("guard", 1.8, .9);
        G.faceTo("guard", 1.8, -2);
        lookAt("guard", .05);
        await say("C.O. BRANNIGAN", "Mercer. Warden set the date. Thursday. Midnight.");
        await say("C.O. BRANNIGAN", who == "dad" ? "Your father's on the list for the viewing room. He asked to be. He's eighty years old, Mercer. He took the bus." : who == "kessler" ? "Dave Kessler asked to be on the list for the viewing room. Don't ask me why. I didn't ask him." : "Walt Muldoon's on the list for the viewing room. He's ninety-nine. They're bringing him in a van.");
        var r = await choose(new[] { "Okay.", "(Say nothing.)" });
        await say("C.O. BRANNIGAN", r == 0 ? "Okay. Chaplain comes by tomorrow if you want him." : "Chaplain comes by tomorrow if you want him.");
        then(G.walkTo("guard", 14, 1.6), () => G.despawn("guard"));
        await sl(2600);
        // Wednesday night: the storm, the power, the door
        await G.fade(0, 1600);
        await G.card("WEDNESDAY NIGHT", 2000);
        A.rainLoop(true);
        G.map.winMat.color.set(0x05070c);
        standAt(1.6, -2.4, PI);
        await G.fade(1, 1600);
        await sl(2500);
        A.thud();
        G.shake = .015;
        await sl(600);
        G.shake = 0;
        each(G.map.blockLights, s => s.on = false);
        each(G.map.blockLamps, b => b.visible = false);
        await sl(1800);
        each(G.map.redLights, s => s.on = true);
        A.buzz();
        await note("The power's gone. Somewhere down the block, a door buzzes and doesn't stop.");
        // the lock lets go
        A.clash();
        var door = G.map.cellDoor;
        for (var i = 0; i <= 30; i++) {
            door.position.x = -1.25 * i / 30;
            await sl(40);
        }
        G.map.cellCol.off = true;
        await note("Your door is open.");
        G.busy = 0;
        G.task("out", "Go. The stair door at the end of the block.");
        var heard = false; var empty = false;
        G.map.updates.push(() => {
            if (!empty && P.pos.z > .4) {
                empty = true;
                G.whisper("Every other cell on the block is empty. It always was.", 3600);
            }
            if (!heard && P.pos.x > 10.5 && P.pos.z > .4) {
                heard = true;
                A.radioStatic(.4);
                G.whisper("— WHBK, Halbrook's home for the hits, still on the air at three in the morning —", 3800);
            }
        });
        await promise(res => once("stairdoor", "Go up", async () => {
            A.creak();
            G.map.stairDoor.visible = false;
            res();
        }, new Opt { pri = 2 }));
        G.done("out");
        await G.fade(0, 1400);
        A.rainLoop(false);
        await roofEscape();
    }

    async Task roofEscape() {
        await G.load("roof", "hut", new Opt());
        G.setRain(true);
        A.amb("none");
        A.siren(true);
        G.map.hutDoor.visible = false;
        var sp = G.lights.spots[0];
        sp.intensity = 2.6;
        sp.angle = .3;
        sp.tint = Space.Hex(0xe8f0ff);
        double t = 0, pin = 0;   // pin: how far the tower's searchlight has found him
        var pinned = false;
        G.map.updates.push(dt => {
            t += dt;
            pin += ((pinned ? 1 : 0) - pin) * Math.min(1, dt * 1.6);
            double a = Math.sin(t * .35) * 14, b = Math.cos(t * .27) * 9 - 2, c = Math.sin(t * .35 + .8) * 10, d = Math.cos(t * .27 + .5) * 7;
            sp.position.set(a + (33 - a) * pin, 18 - 5 * pin, b + (10 - b) * pin);
            sp.target.position.set(c + (17.9 - c) * pin, 1.1 * pin, d + (1.5 - d) * pin);
        });
        await G.fade(1, 1400);
        G.task("edge", "Get to the far edge of the roof.");
        setTimeout(() => {
            A.shout();
            G.whisper("(far below) He's on the roof! D-block roof!", 2800);
        }, 5000);
        var e = G.map.anchors["edge"];
        await G.waitNear(e.x, e.z, 4.8);
        G.done("edge");
        G.busy++;
        G.lockMove = true;
        // seen from behind now: an old man in orange, going to the place where the wall is down, and the town beyond it
        double k = 0, x0 = Math.min(P.pos.x, 14.2), z0 = P.pos.z, gx = 17.5, gz = 1.5;
        double ease(double q) { q = Math.clamp(q, 0, 1); return q * q * (3 - 2 * q); }
        var me = G.spawn("me", C.owenOld, x0, z0, PI / 2);
        me.solid = false;
        me.speed = Math.hypot(gx - x0, gz - z0) / 7.5;
        G.map.updates.push(dt => k += dt);
        G.camOverride = cam => {
            var q = ease(k / 9);
            cam.position.set(9.2 + q * 2.4, 4.6 - q * .7, 4.4 - q * .9);
            cam.lookAt(24, -.6 - q * .2, -.6);
            cam.fov = 54 - q * 8;
        };
        await me.GoTo(gx, gz);
        await sl(700);
        // what he sees from there
        me.p.g.visible = false;
        P.pos.set(gx, 0, gz);
        G.camOverride = null;
        G.lookEase(200, -18, -.05, 50);
        await sl(1100);
        await note("From up here you can see all the way to Halbrook. Route 9. The red light on top of First Church.\nMaple Court would be just past it, where the lights stop.");
        await note("Thirty years, and they never came back. Not the man. Not the woman. Not even the boy.\nIt was so quiet. That was the worst part.");
        // and from out where there is nothing to stand on. they have found the stairs, and the light has found him
        k = 0;
        pinned = true;
        me.p.g.visible = true;
        for (var i = 0; i < 2; i++) {
            var id = "roofguard" + i;
            var g = G.spawn(id, "guard", -12.6 + i * 1.6, -9.6 + i * .6, PI / 2);
            g.solid = false;
            g.speed = 2.2;
            double ex = -3.5 + i * 2.2, ez = -4.6 + i * 1.9;
            JS.Run(async () => {
                await G.walkTo(id, ex, ez);
                g.anim = "search";
                g.FaceTo(gx, gz);
            });
        }
        G.camOverride = cam => {
            var q = ease(k / 12);
            cam.position.set(21.6 - q * .9, 1.85 + q * .1, 3.7 - q * .5);
            cam.lookAt(16.6, 1.42, .95);
            cam.fov = 46 - q * 6;
        };
        await sl(3200);
        await choose(new[] { "(Close your eyes.)" });
        // up onto the footing of the wall, and Halbrook on the other side of the dark
        k = 0;
        me.anim = "step_up";
        A.step(true);
        G.map.updates.push(dt => {
            if (!me.p.g.visible) return;
            me.p.g.position.set(gx + .60 * ease((k - .3) / 1.3), .47 * ease((k - .55) / 1.0), gz);
        });
        G.camOverride = cam => {
            var q = ease(k / 7);
            cam.position.set(13.6 + q * 1.3, 3.15 - q * .2, 3.1 - q * .7);
            cam.lookAt(24, -.35 + q * .25, -.7);
            cam.fov = 50 - q * 7;
        };
        await sl(1700);
        me.anim = "edge";
        A.siren(false);
        await sl(3600);
        // his eyes. the town, for as long as they stay open
        me.p.g.visible = false;
        P.pos.set(gx + .6, 0, gz);
        G.eye = 1.62 + .47;
        G.camOverride = null;
        G.lookEase(200, -18, .015, 50);
        await sl(1500);
        await G.fade(0, 2600);
        // nothing after this is shown
        A.siren(false);
        G.setRain(false);
        G.cut();
        A.amb("none");
        G.despawn("me");
        await sl(3000);
        A.click();
        await say("WHBK RADIO", "—and that's 6:47 here on WHBK, Halbrook's home for the hits.");
        await sl(1500);
        G.busy = 0;
        showEnd("weird");
    }
}
}
