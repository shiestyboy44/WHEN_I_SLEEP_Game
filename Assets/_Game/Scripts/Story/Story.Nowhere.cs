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
    CHAPTER 5 — NOWHERE TO GO
    ====================================================================== */
    async Task nowhere(bool fromHouse) {
        if (!fromHouse) {
            G.clearTasks();
            saveCh("nowhere");
            await G.load("town", "backgate", new Opt { time = "deepnight", day = 5, noTraffic = true });
            F.OBEYED_OFFICE_D4 = true; F.OBEYED_MAN_D3 = true;
            G.map.backGate.visible = false;
            G.map.backGate.col.off = true;
            A.amb("woods");
            G.map.setNight(true);
            await G.card("CHAPTER 5", 2400, "Nowhere to Go");
            await G.fade(1, 1200);
        }
        else {
            saveCh("nowhere");
            A.amb("woods");
            G.map.trafficOn = false;
            await G.card("CHAPTER 5", 2400, "Nowhere to Go");
        }
        G.setDay("FRI  NIGHT");
        A.siren(true);
        setTimeout(() => A.siren(false), 14000);
        G.task("shed", "Get away. There's an old shed in the woods, along the path.");
        await G.waitZone("shed");
        G.done("shed");
        G.task("hide", "Hide.");
        await promise(res => once("shed_hide", "Hide behind the tarp", async () => {
            sitAt(21.4, -47.4, 20, -44, .8);
            G.hidden = true;
            res();
        }, new Opt { pri = 1.5 }));
        G.done("hide");
        G.busy++;
        await note("Your breathing is very loud.");
        G.addGuard("cop1", C.officer, new[] { new double[] { 14, -27 }, new double[] { 18, -38 }, new double[] { 22, -42 }, new double[] { 26, -41 }, new double[] { 20, -36 } }, new Opt { speed = 1.0 });
        G.addGuard("cop2", C.officer, new[] { new double[] { 30, -30 }, new double[] { 24, -40 }, new double[] { 18, -43.5 }, new double[] { 12, -40 } }, new Opt { speed = 1.0 });
        A.chatter();
        await say("POLICE RADIO", "—unit four, anything back by the creek?");
        await sl(5000);
        A.dog();
        await say("POLICE RADIO", "Negative. Footprints by the fence line, then nothing. He's in the trees.");
        await sl(7000);
        A.chatter();
        await say("POLICE RADIO", "Mercer's kid. Twenty-two. Green flannel, jeans. Don't approach him alone.");
        await sl(6000);
        G.busy--;
        G.hidden = false;
        standAt(21, -46.8, 0);
        G.task("tunnel", "Get to the drainage tunnel by Route 9 without being seen. (C to crouch.)");
        G.onCaught = async () => {
            await caught(async () => {
                standAt(21, -46.8, 0);
            });
        };
        await G.waitZone("tunnel");
        G.onCaught = null;
        G.clearGuards();
        G.done("tunnel");
        G.task("sleep", "Rest at the back of the tunnel.");
        await promise(res => once("tunnel_sleep", "Lie down", () => res()));
        G.done("sleep");
        G.clearTasks();
        G.busy++;
        lieDown(47.5, -40);
        P.yaw = -PI / 2;
        await sl(3000);
        await G.fade(0, 2000);
        G.busy = 0;
        await dreamArgue();
    }

    async Task caught(Func<Task> reset) {
        G.busy++;
        A.shout();
        await say("OFFICER", "HEY! Stop right there!");
        await G.fade(0, 600);
        await G.card("YOU WERE SEEN", 1400, "Try again.");
        G.detect = 0;
        await reset();
        G.caughtLock = false;
        G.busy = 0;
        await G.fade(1, 600);
    }

    async Task dreamArgue() {
        await G.load("redstreet", "owen_bed", new Opt());
        A.amb("dream");
        P.pos.set(6, 0, -6);
        P.yaw = 0;
        G.eye = 1.62;
        G.spawn("man", C.man, 4, -8.5, 0).anim = "still";
        G.spawn("woman", C.woman, 8, -8.5, 0).anim = "still";
        G.spawn("child", C.child, 6, -9.2, 0).anim = "still";
        G.npcs["man"].headTrack = true; G.npcs["woman"].headTrack = true;
        await G.fade(1, 1500);
        G.busy++;
        lookAt("man");
        await say("THE MAN", "Keep going. You've come this far. Don't you dare stop now. Do what's right.");
        lookAt("woman");
        await say("THE WOMAN", "Going where? It's ruined. Everything is already ruined. Look at him. Look at his hands, Frank—");
        lookAt("man");
        await sl(700);
        await say("THE MAN", "(very sharply) Don't call me that.");
        await note("Nobody moves. The woman puts her hand over her mouth, the way Mom does when she's said the wrong thing at dinner.");
        lookAt("woman");
        await say("THE WOMAN", "He did everything we asked. Every little thing. And now he's sleeping in a drainpipe like an animal. This isn't what I wanted for him.");
        lookAt("man");
        await say("THE MAN", "You wanted him safe. Safe is a list on a refrigerator. I wanted him to be something.");
        lookAt("woman");
        await say("THE WOMAN", "(to you, and for a second her voice is exactly your mother's) Sweetheart. I only ever wanted you to eat.");
        lookAt("child", -.2);
        await say("THE CHILD", "Come home.");
        lookAt("man");
        await say("THE MAN", "(after a while) There's no home. There's just the town. And the town is asleep.");
        await say("THE MAN", "Let's go wake it up.");
        if (await choose(new[] { "(Say nothing.)", "(Look at the boy.)" }) == 1) { lookAt("child", -.2); await say("THE CHILD", "I'll call again. I'll keep calling. You just have to pick up."); }
        G.cut();
        A.amb("none");
        G.busy = 0;
        await sl(1500);
        await saturday();
    }

    async Task saturday() {
        await G.card("SATURDAY", 2200);
        await G.load("town", "tunnel", new Opt { time = "rain", day = 6, noTraffic = true });
        G.setDay("SAT  OCT 28 1989");
        G.clearTasks();
        A.amb("woods");
        G.map.setNight(false);
        P.pos.set(47.2, 0, -40);
        P.yaw = PI / 2;
        await G.fade(1, 1500);
        G.task("food", "Find something to eat. There's an old house in the woods, west along the path.");
        // the old Pruitt place: what's still on the walls
        G.map.anchors["pruitt_clip"] = new Pt { x = -45.6, z = -69.2, r = 1.5 };
        G.map.anchors["pruitt_phone"] = new Pt { x = -40.2, z = -67.5, r = 1.4 };
        await G.waitZone("abhouse");
        await note("The old Pruitt place. Nobody's lived here since the summer of '76. Through the back window, out in the weeds: a long black rectangle of foundation where the barn was.");
        await note("You and the Dunn boys used to dare each other to touch the door. You never touched it. You never had to. You'd already been inside.");
        G.on("pruitt_clip", "Read the newspaper", async () => {
            await note("Pinned to the wall, yellow as a tooth. THE HALBROOK HERALD, SUNDAY, AUGUST 15, 1976.\nBARN FIRE ON PRUITT FARM; TWO HORSES LOST");
            await note("“Fire crews were called to the Pruitt farm on Old Mill Road at 6:47 a.m. Saturday. Telephone company records show the call was placed from inside the Pruitt home, which the family says was empty at the time.”");
            await note("“The caller, described by the operator as a young child, said only: ‘Come get me.’ A local boy, 9, was later found unhurt in a nearby field and returned to his family. No charges are expected.”");
            await note("Someone has circled “a local boy” in pencil. Over and over. Until the paper wore through.");
            G.off("pruitt_clip");
            ex("pruitt_clip", "Look at the newspaper", "A local boy, 9.");
        });
        G.on("pruitt_phone", "Pick up the phone", async () => {
            await note("A wall phone by the back door. Rotary. The cord's been cut short.\nYou know the weight of this receiver. You know it from a child's height.");
            A.radioStatic(.5);
            await sl(900);
            G.whisper("come get me", 3200);
            G.off("pruitt_phone");
            ex("pruitt_phone", "Look at the phone", "Dead. It's been dead for thirteen years. You can hear it anyway.");
        });
        await promise(res => once("pantry", "Search the shelves", async () => {
            await note("Canned peaches. Best before 1977. You open it on a nail and eat with your fingers.\nIt tastes like nothing. Like a summer that never finished.");
            G.done("food");
            res();
        }));
        G.busy++;
        await sl(1500);
        A.dog();
        await sl(800);
        await note("A car door. A dog. Somebody's coming up the path.");
        G.busy--;
        G.task("hide2", "Hide. Quickly.");
        var hidden = false;
        var hid = promise(res => once("ab_closet", "Hide in the closet", async () => {
            sitAt(-34.6, -72.5, -40, -72.5, 1.05);
            G.hidden = true;
            hidden = true;
            res();
        }, new Opt { pri = 1.5 }));
        await race(hid, sl(14000));
        if (!hidden) {
            await caught(async () => {
                standAt(-37, -70, 0);
            });
            { await saturday_hide(); return; }
        }
        await saturday_search();
    }

    async Task saturday_hide() {
        G.task("hide2", "Hide in the closet in the back room.");
        await promise(res => once("ab_closet", "Hide in the closet", async () => {
            sitAt(-34.6, -72.5, -40, -72.5, 1.05);
            G.hidden = true;
            res();
        }, new Opt { pri = 1.5 }));
        await saturday_search();
    }

    async Task saturday_search() {
        G.done("hide2");
        G.busy++;
        await note("Through the slats: a flashlight, even though it's daytime.");
        G.addGuard("cop1", C.officer, new[] { new double[] { -43, -64 }, new double[] { -43, -68 }, new double[] { -41, -69 }, new double[] { -38.5, -69 }, new double[] { -37, -73 }, new double[] { -38.5, -69 }, new double[] { -41, -69 }, new double[] { -43, -68 }, new double[] { -43, -62 } }, new Opt { speed = .9, range = 8 });
        // through the middle of the doorway, not its frame
        A.chatter();
        await say("POLICE RADIO", "—checking the old Pruitt place.");
        await sl(9000);
        await say("OFFICER", "(close) ...Ray? Ray, if you're in here, son, come on out. Pastor Lowell's down at the station. He's asking for you. Nobody's going to hurt you.");
        await sl(1500);
        await say("OFFICER", "(closer, quieter, to himself) Jesus. This place. This is where they found him the first time.");
        await sl(5000);
        await say("OFFICER", "(far) Clear. Nothing but raccoons.");
        await sl(5000);
        G.clearGuards();
        G.hidden = false;
        G.busy--;
        standAt(-36, -72.5, PI / 2);
        G.task("wait", "Wait for dark.");
        G.map.anchors["ab_rest"] = new Pt { x = -45, z = -75, r = 1.8 };
        await promise(res => once("ab_rest", "Lie down on the old mattress", () => res()));
        G.busy++;
        lieDown(-45, -75);
        await sl(2000);
        await G.fade(0, 1800);
        G.setSky("deepnight", 1);
        G.map.setNight(true);
        G.done("wait");
        await G.card("9:50 PM", 1500);
        standAt(-44, -73, 0);
        await G.fade(1, 1200);
        G.busy = 0;
        await saturday_night();
    }

    async Task saturday_night() {
        G.task("gas", "Get to the gas station on Route 9. Closed nights. The back door never locked.");
        G.addGuard("cop1", C.officer, new[] { new double[] { 47, 24 }, new double[] { 47, 31 }, new double[] { 44, 31 }, new double[] { 44, 24 } }, new Opt { speed = .8, range = 14 });
        G.addGuard("cop2", C.officer, new[] { new double[] { 49.3, 38 }, new double[] { 49.3, 72 }, new double[] { 48.9, 72 }, new double[] { 48.9, 38 } }, new Opt { speed = 1.1, range = 14 });
        G.addGuard("cop3", C.officer, new[] { new double[] { 24, 20.25 }, new double[] { -6, 20.25 }, new double[] { -6, 24 }, new double[] { 24, 24 } }, new Opt { speed = 1.0, range = 13 });
        // on the sidewalk: the old route walked through the truck and two fences
        var cr = prop("police_car", 51.4, 0, 16.2, 0);
        G.solid(50.5, 14, 52.3, 18.4);
        G.lightSrc(51.4, 1.8, 16, 0xff2020, 1.2, 9).flicker = .5;
        void resetSpot() {
            var p = F.lastSafe ?? new double[] { -38, -66 };
            standAt(p[0], p[1], 0);
        }
        G.onCaught = async () => {
            await caught(async () => resetSpot());
        };
        G.map.updates.push(() => {
            if (G.inZone("woods")) F.lastSafe = new double[] { P.pos.x, P.pos.z + .1 };
            else if (G.inZone("lawn")) F.lastSafe = new double[] { P.pos.x, P.pos.z };
        });
        await G.waitZone("gasStore");
        G.onCaught = null;
        G.clearGuards();
        G.done("gas");
        await gas_station();
    }

    async Task gas_station() {
        G.map.gasLight.on = true;
        G.map.gasLight.intensity = .35;
        var tv = G.tvs["gas"];
        tv.set("wanted");
        G.task("tv", "There's a TV on in the office.");
        await promise(res => once("gas_tv", "Watch", async () => {
            G.lookEase(26.7, 54.5, -.72, 700);
            A.@static(true);
            await say("TV", "—Ray Mercer, twenty-two, of Maple Court. Police are asking anyone who sees him not to approach, and to call—");
            await say("TV", alive("dad") ? "—a vigil for Carol Mercer and seven-year-old Sarah is planned for Sunday at First Church. Frank Mercer remains in serious condition at Halbrook General—" : "—a vigil for the Mercer family, Frank, Carol, and seven-year-old Sarah, is planned for Sunday at First Church—");
            await say("TV", (alive("kessler") ? "—police will not say whether Thursday's break-in at Ridgeway Photo" : "—police will not say whether the disappearance of local businessman Dave Kessler") + (F.OBEYED_FIRE_D3 ? ", or Wednesday's fire on the same street, are connected—" : " is connected—"));
            A.@static(false);
            tv.set("static");
            res();
        }));
        G.done("tv");
        G.busy++;
        await sl(900);
        A.engine(.4);
        await note("Headlights sweep across the ceiling. A car is pulling in.");
        G.busy--;
        G.task("hide3", "Hide.");
        var hidden = false;
        var hid = promise(res => once("gas_closet", "Hide in the storage locker", async () => {
            sitAt(28.4, 59.7, 28.4, 62, 1.05);
            G.hidden = true;
            hidden = true;
            res();
        }, new Opt { pri = 1.5 }));
        await race(hid, sl(12000));
        if (!hidden) {
            await caught(async () => standAt(27.5, 62, 0));
            G.hidden = true;
            sitAt(28.4, 59.7, 28.4, 62, 1.05);
        }
        G.done("hide3");
        G.busy++;
        G.lights.spots[0].intensity = 2.5;
        G.lights.spots[0].position.set(36, 2, 59);
        G.lights.spots[0].target.position.set(28, 0, 59);
        await sl(3000);
        A.chatter();
        await say("POLICE RADIO", "—gas station's dark. Moving on. Check the church, the vigil folks are setting up early.");
        await sl(3000);
        G.lights.spots[0].intensity = 0;
        A.engine(0);
        G.hidden = false;
        G.busy--;
        standAt(28, 61, 0);
        G.task("cot", "Lie down on the cot in the office.");
        await promise(res => once("gas_cot", "Lie down", () => res()));
        G.busy++;
        lieDown(27.2, 58);
        await sl(3000);
        await G.fade(0, 2500);
        A.siren(false);
        G.busy = 0;
        await lastNight();
    }
}
}
