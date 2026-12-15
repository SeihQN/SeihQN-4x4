# Set conventions

SeihQN 4x4 runs on any Live set. These conventions add songs, sections and the effect pages.

## Songs
- A top-level **group** named `SONG: <title>` (any case) is a song: its tracks and its run of scenes.
- A plain top-level **track** named `SONG: …` works as a marker: the song is the tracks to its right, up to the next song.
- With songs: the map stacks them; the Mixer shows one song; launching a scene or section stops the clips playing in other songs (single clips, group launches and shuffles don't).
- Without any `SONG:` names everything works as one set.

## Sections
- Scenes next to each other with the **same colour** form a section. Give every section its own colour.
- A section takes the name of its first scene ("Scene 5" if that has no name). It belongs to the song of its first scene.

## Groups
- Group tracks are columns that follow Live's folding. Group tile: push = launch the group's row, double push = stop the group, turn = trim of the row's clips.

## Scene settings, presets, starting point
- Each scene's and section's settings, the presets and the set's starting point (white marks) are stored inside the Live set. **Save the set** to keep them.
- Tablet settings › "Take current values as the set's starting point" sets the white marks.

## Effects
- **SeihQN FX Rack:** an Audio Effect Rack whose name starts with `SeihQN FX` (for example `SeihQN FX Rack`) on a track. Strips uses macros 1–6, Trk FX macros 1–11 and its Variations. Devices in the rack whose names match a macro (e.g. Auto Filter, Saturator, Beat Repeat, Redux, Auto Pan, Echo) are switched off while their macro is at 0, to save CPU.
- **Main FX:** the first rack on the Main track. Macros named **Filter**, **Wash** (or Space) and **Roll** become the Main row's Shape set.
- **Pitch:** a pitch device on the Main track (Live's Shifter works).
- **Freeze:** a return track with **FabFilter Pro-R (2)**. Freeze sends the playing tracks into it, catches the reverb tail and fades the mix under it.
- **Clip trims:** a **Utility named `E16 Trim`** at the end of each track carries the per-clip trim (−12 to +12 dB). Add it by hand (the script does not add devices to your set).

## Time signatures
A scene with an active time signature switches the set when it takes over (a section launch or a full scene launch); greyed-out signatures do nothing.
