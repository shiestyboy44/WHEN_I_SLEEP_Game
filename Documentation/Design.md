# When I Sleep: design of the Unity remake

Source: the browser version of 10 December 2026 (three.js). Its script is finished and is carried over word for word.
Everything else (models, animation, rooms, town, rendering, sound, menus) is new.

## Art bible

- **Style.** A lost 1998 PlayStation disc: 240 lines, 15-bit colour with ordered dither, snapping vertices, affine textures,
  light and fog worked out per vertex. Painted, streaky textures and long tired faces, after the owner's concept art.
- **Palette.** night `#0A120C`, moss `#2C3A2C`, flannel `#2F5A34`, bone `#C9BFA6`, skin `#B08A5E`, lamp `#E8B45A`, wrong `#A01818`.
- **Mood.** October 1989. Days are washed out and nearly kind. Nights are green-black with a few sodium lamps. Dreams are red.
- **Rule.** Violence is never shown. It is represented (a stopwatch, a bear, a shoe) and then the picture cuts.

## How the picture is made

1. The world camera draws into a 426x240 target with the `WIS/World`, `WIS/Figure`, `WIS/Sky` and `WIS/Glow` shaders.
   Colour space is gamma on purpose: the console multiplied texture and light in gamma.
2. The HUD draws into its own 426x240 target with a pixel font.
3. `WIS/Screen` puts both together: tint, wobble, split, noise, fade, dither, scanlines.

Lights are `PsxLight` components (not Unity lights). `LightRig` sends the nearest 24 to the shaders each frame.
Each light can carry a box: only surfaces inside the box are lit, so a kitchen lamp does not shine through the wall.
Vertex colour: rgb = tint x baked shade, alpha = how much sky the spot sees.

## Coordinates

Maps are written in "map space": x east, y up, z south, metres. Unity is (x, y, -z). Only `MapSpace.cs` and `ArtSource/kit/geo.py`
convert. The story uses map space everywhere.

## Pipeline

`ArtSource/*.py` (run in background Blender) -> FBX + PNG + WAV + a JSON per map (anchors, zones, lights, colliders, doors)
-> `Editor/MapSceneBuilder.cs` -> one scene per map in `Assets/_Game/Scenes/Maps`.
The builder refuses to overwrite a scene that was edited by hand unless told to.

## Play

- Chores are always "hold E". The world changes while you hold; no minigames.
- "The pull": motes, a warm edge of the picture and whispers lead to the next place. Q asks "which way?".
- Three endings by how many wrong tasks were obeyed: none = woke up, 1 to 4 = weird, all = the last night.
- Endings can be replayed from the title screen.

## Building the art again

Order matters. Textures: `ArtSource/textures.py`; pictures on the walls: `ArtSource/paintings.py` (small modelled
scenes rendered in Blender, then brushed or faded). Maps: `ArtSource/build_map.py -- <map>`. In Unity: `Materials.Make`
first, then import the map models, then `Setup.Library` and `MapSceneBuilder.All`. A map imported before its materials
exist comes out white. `ArtSource/check_clip.py` lists things that stand inside each other.

The Mercer house has one floor. Doors have one modelled knob, always on the side away from the hinges. Route 9 ends in
a road tunnel at both ends: bus and cars drive into the dark. Bus, cars and trucks are solid and brake for the player.
The roof ending shows the walk to the edge and the step up, then his eyes close. The fall is never shown.
