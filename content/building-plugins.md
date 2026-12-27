---
title: "Building plugins"
---

You'll give a small synth its own interface, automate its controls in your digital audio workstation (DAW) and package it for others to use.

The synth runs inside the plugdata plugin. To make a plugin that works without plugdata, see [Compiling patches](compiling-patches.md).

## The example patch

First, get the example running in your DAW. It's a synth called Tiny Synth, with three knobs and an on-screen keyboard. The previous chapters used the standalone app, but your DAW can only control the knobs if the patch runs in the plugdata plugin.

1. Add **plugdata** as an instrument to an empty MIDI track (see [In a DAW](audio-setup.md#in-a-daw)). Use VST3, AU or CLAP for this tutorial. The LV2 version doesn't let you rename [automation parameters](#daw-parameters) or change their ranges in the sidebar.
2. In the plugin, create a new patch and paste the one below. If pasting doesn't work, your DAW may be keeping keyboard shortcuts for itself: see [Keyboard input in DAW not working](troubleshooting.md#keyboard-input-in-daw-not-working).
3. Switch to run mode and play a few notes on Tiny Synth's keyboard.
4. Save the patch as `tiny-synth.pd` in a new folder called `tiny-synth`, so that you can package it later.

![Tiny Synth in edit mode](./images/plugdata/tiny-synth.webp)

```
#X text 20 15 Tiny Synth;
#X obj 30 50 knob 60 200 8000 1 2000 cutoff-knob cutoff-set #dfdfdf #7c7c7c #000000 1 0 0 0 1 320 0 0 2000 empty empty 0 8 0 0 0 1 0 0 0 0;
#X obj 130 50 knob 60 0.5 10 0 2 resonance-knob resonance-set #dfdfdf #7c7c7c #000000 1 0 0 0 1 320 0 0 2 empty empty 0 8 0 0 0 1 0 0 0 0;
#X obj 230 50 knob 60 0 0.5 0 0.2 volume-knob volume-set #dfdfdf #7c7c7c #000000 1 0 0 0 1 320 0 0 0.2 empty empty 0 8 0 0 0 1 0 0 0 0;
#X text 37 118 cutoff;
#X text 124 118 resonance;
#X text 243 118 volume;
#X obj 20 145 keyboard 14 70 3 3 0 0 empty empty;
#X obj 20 260 unpack f f;
#X obj 150 260 notein;
#X obj 20 300 mtof;
#X obj 20 340 bl.saw~;
#X obj 150 340 adsr~ 10 200 0.5 400;
#X obj 20 390 *~;
#X obj 70 430 r cutoff-knob;
#X obj 190 430 r resonance-knob;
#X obj 20 480 lowpass~ 2000 2;
#X obj 70 520 r volume-knob;
#X obj 20 560 *~ 0.2;
#X obj 20 600 dac~;
#X connect 7 0 8 0;
#X connect 8 0 10 0;
#X connect 8 1 12 0;
#X connect 9 0 10 0;
#X connect 9 1 12 0;
#X connect 10 0 11 0;
#X connect 11 0 13 0;
#X connect 12 0 13 1;
#X connect 13 0 16 0;
#X connect 14 0 16 1;
#X connect 15 0 16 2;
#X connect 16 0 18 0;
#X connect 17 0 18 1;
#X connect 18 0 19 0;
#X connect 18 0 19 1;
```

The patch has two parts:

- At the top is the interface: a title, three knobs and a `[keyboard]`.
- Below it is the wiring: a sawtooth oscillator, an envelope, a `[lowpass~]` filter and a volume control, much like the synth from [Creating your first patch](first-patch.md#a-simple-synth). `[notein]` lets the DAW play the synth too.

The knobs have no cables. Each one sends its value to a name, set as its **Send symbol** in the Inspector, and a `[receive]` in the wiring picks it up: the cutoff knob sends to `cutoff-knob`, and `[r cutoff-knob]` passes the value to the filter (see [Sending without connections](subpatches.md#sending-without-connections)). That keeps the interface free of cables.

:::note[Making an effect]
This chapter works the same way for effects. Load **plugdata-fx** instead of **plugdata**, and take the track's audio from `[adc~]` (see [Effects](daw.md#effects)).
:::

## Plugin mode

To play Tiny Synth, you only need its interface. **Plugin mode** hides everything else: the wiring, and plugdata's own toolbars, sidebar and tabs. To anyone using it, the patch looks like a regular plugin.

Open it from the mode menu in the bottom bar (the :icon-chevron: arrow next to the :icon-edit-mode: mode button), or with <kbd data-command="Plugin mode">Cmd+Shift+P</kbd>. The bar at the top has a zoom menu, and a pencil button to go back to the editor.

Try it with Tiny Synth. Depending on where you pasted the patch, you may see extra space around the controls or find that some are outside the window.

### Choosing what plugin mode shows

Plugin mode shows a fixed rectangle of your patch, the **patch bounds**. Its top left corner is at the [canvas origin](interface.md#zoom). To fit the window around Tiny Synth's interface, go back to the editor and switch to edit mode.

1. Click the :icon-chevron: arrow next to the :icon-overlay: overlay button in the bottom bar. Under **Canvas**, turn on the pencil switch for **Border**. The patch bounds now have a dashed outline.
2. Select the whole patch with <kbd data-command="Select all">Cmd+A</kbd> and drag it until the title sits just inside the top left corner of the outline.
3. Drag the dot at the bottom right corner of the outline until it fits around the title, all three knobs and the whole keyboard. If you don't see the dot, scroll down and to the right.

   ![Tiny Synth in edit mode, with the Border overlay around its interface](./images/plugdata/tiny-synth-border.webp)

4. Save the patch and open plugin mode again. The window now fits the interface.

   ![Tiny Synth in plugin mode](./images/plugdata/plugin-mode.webp)

You can also enter an exact size: right-click an empty spot of the canvas, choose **Properties** and change the **Width** and **Height** in the :icon-inspector: Inspector.

If a patch has [graph-on-parent](subpatches.md#graph-on-parent) enabled, plugin mode shows its graph area instead and ignores this size. Put your interface objects inside the graph area, and keep all the wiring outside it.

### Opening in plugin mode automatically

A patch can switch itself to plugin mode when it's opened, by sending the message `pluginmode` to `pd`. This `pd` isn't the `[pd]` of a subpatch: it's a built-in receiver that stands for plugdata itself. Combined with `[loadbang]`, the patch opens straight into its interface:

![A loadbang connected to a message that sends pluginmode to pd](./images/plugdata/pluginmode-loadbang.webp)

```
#X obj 250 480 loadbang;
#X msg 250 520 \; pd pluginmode;
#X connect 0 0 1 0;
```

The message box starts with a semicolon, which makes it send the rest of the message to the receiver whose name follows the semicolon (here: `pd`) instead of out of its outlet.

In edit mode, paste these two objects next to Tiny Synth's wiring. The new `[loadbang]` fires right away, so the patch switches to plugin mode as soon as you paste it. Use the pencil button at the top right to go back to edit mode and save the patch.

Some variations:

- `pluginmode 0` leaves plugin mode again.
- `pluginmode` followed by the name of a theme, like `pluginmode classic`, shows the patch in that theme while in plugin mode. You can also give the file name of a `.plugdatatheme` file that's saved next to your patch, to give your plugin a look of its own.

## DAW parameters

Your DAW can't automate the knobs in a patch directly. It automates **parameters** instead, and plugdata has up to 512 of them. You'll create one for each of Tiny Synth's knobs, then connect each knob to its parameter.

1. Open the :icon-parameters: **automation parameters** panel in the [sidebar](sidebar.md#automation-parameters).
2. Click **Add new parameter**. Double-click its name and type `cutoff`.
3. Click the `>` arrow on the left. Set the maximum to 8000 first, because the minimum can't be higher than the maximum. Then set the minimum to 200. Leave **Mode** set to **Float**.
4. Add `resonance` and `synth-level` the same way, using the ranges below. `synth-level` is for the volume knob, because plugdata already uses the name `volume` for its master gain.

| Parameter | Minimum | Maximum |
|---|---|---|
| `cutoff` | 200 | 8000 |
| `resonance` | 0.5 | 10 |
| `synth-level` | 0 | 0.5 |

To connect them, paste these three columns next to the wiring, below the border. Each `[param]` connects one knob to its parameter.

![Three columns, each with a receive, a param and a send](./images/plugdata/param-columns.webp)

```
#X obj 250 430 r cutoff-knob;
#X obj 250 470 param cutoff;
#X obj 250 510 s cutoff-set;
#X obj 430 430 r resonance-knob;
#X obj 430 470 param resonance;
#X obj 430 510 s resonance-set;
#X obj 610 430 r volume-knob;
#X obj 610 470 param synth-level;
#X obj 610 510 s volume-set;
#X connect 0 0 1 0;
#X connect 1 0 2 0;
#X connect 3 0 4 0;
#X connect 4 0 5 0;
#X connect 6 0 7 0;
#X connect 7 0 8 0;
```

Sending `[param cutoff]` a number changes the parameter in the DAW, and it outputs the parameter's value whenever the DAW changes it. So `[r cutoff-knob]` passes the knob's value to the DAW, and `[s cutoff-set]` sends automation back to the knob, which has `cutoff-set` as its **Receive symbol**. This doesn't cause a feedback loop: `[param]` doesn't send a value to the DAW if it's the same as the last value it got from the DAW.

Tiny Synth uses send and receive symbols here to keep its interface free of cables. When a knob sits right next to its `[param]`, you can use cables in both directions instead, as in this separate example:

![A knob and a param, connected in both directions](./images/plugdata/knob-param.webp)

```
#X obj 50 20 knob 50 200 8000 1 2000 empty empty #dfdfdf #7c7c7c #000000 1 0 0 0 1 320 0 0 2000 empty empty 0 8 0 0 0 1 0 0 0 0;
#X obj 90 100 param cutoff;
#X connect 0 0 1 0;
#X connect 1 0 0 0;
```

:::note[Recording automation]
When you turn a plugin's knob while the DAW is recording automation, the DAW needs to know when you start and stop touching it. Give `[param]` a second argument of 1, like `[param cutoff 1]`, and it tells the DAW when you start moving a knob, and when you let go of it.

To do this yourself instead, send 1 to the right inlet of `[param]` when the change starts, and 0 when it ends.
:::

### Parameters that travel with the patch

Parameters you add in the panel are stored in your DAW project, not in the patch file. If you open the same patch in another project, or share it, its `[param]` objects have no parameter to control.

To make a patch bring its own parameters, send each `[param]` a `create` message when the patch loads. The three numbers set the default, minimum and maximum, in that order. If the parameter already exists, the message updates its default and range.

In edit mode, paste this `[loadbang]` and its three messages above the columns you added to Tiny Synth.

![A loadbang connected to three create messages](./images/plugdata/param-create.webp)

```
#X obj 250 330 loadbang;
#X msg 250 370 create 2000 200 8000;
#X msg 430 370 create 2 0.5 10;
#X msg 610 370 create 0.2 0 0.5;
#X connect 0 0 1 0;
#X connect 0 0 2 0;
#X connect 0 0 3 0;
```

Connect each message to the **left inlet** of the existing `[param]` in its column. From left to right, these are `[param cutoff]`, `[param resonance]` and `[param synth-level]`. Leave the connections from the `[receive]` objects in place.

**Save `tiny-synth.pd` again.** Load a fresh instance of plugdata in your DAW and open the saved patch. Click the pencil to leave plugin mode and check the automation parameters panel. You should see `cutoff` at 2000, `resonance` at 2 and `synth-level` at 0.2.

## Packaging your plugin

A finished patch often consists of more than one file: the main patch, abstractions, audio files, images. To make it easy to install and share, package it all into a single `.plugdata` file: a zip file with the extension `.plugdata`. It contains:

- the main `.pd` patch, and every file it needs to load, like abstractions, audio files and images
- optionally, a `meta.json` file describing the package

For Tiny Synth, that's the `tiny-synth` folder with `tiny-synth.pd` in it. Add this `meta.json` to the folder:

```json
{
  "Title": "Tiny Synth",
  "Author": "Me",
  "Release date": "2026-01-31",
  "Description": "A small synth with a filter",
  "Version": "1.0",
  "Patch": "tiny-synth.pd",
  "Scale": 1.0,
  "Zoom": 3
}
```

- `Title`, `Author`, `Release date`, `Description` and `Version` are shown when you right-click the patch in the Library. Without a `meta.json`, plugdata creates one when it installs the package, with the name of the `.plugdata` file as the title.
- `Patch` is the file name of the patch to open.
- `Scale` multiplies the size of the interface in plugin mode, for example `2.0` for twice as large.
- `Zoom` is the entry in plugin mode's zoom menu that the patch opens with: `1` for 50%, `2` for 75%, `3` for 100%, up to `7` for 200%. When you change the zoom in plugin mode, plugdata saves it here.

Without `Patch`, plugdata opens any `.pd` file at the top level of the package, so make sure there's only one. Put abstractions in a subfolder, and tell your patch where to find them (see [Abstractions in other folders](subpatches.md#abstractions-in-other-folders)).

To make a `.plugdata` file:

1. Zip your patch's folder. It doesn't matter whether the zip contains the folder itself, or only the files in it.
2. Change the extension of the zip file from `.zip` to `.plugdata`. plugdata only installs files with the `.plugdata` extension.

To install a `.plugdata` file, open it in plugdata or drag it onto the plugdata window. plugdata installs it in its patch **Library**, shown on the welcome screen, so you can open it with one click, both in the standalone app and inside your DAW.

## Turning a patch into a real plugin

Everything above runs your patch inside the plugdata plugin. To create a separate plugin of your own, that runs without plugdata, see [Compiling patches](compiling-patches.md). That uses the Heavy compiler, which supports a subset of Pd's objects.

Next: [Writing objects in Lua](lua.md).
