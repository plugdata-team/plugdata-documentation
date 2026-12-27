---
title: "Subpatches and abstractions"
---

Patches grow quickly. The drum sequencer from [Messages, math and timing](math-and-timing.md) already has over twenty objects, and a full instrument easily has hundreds. This chapter shows how to split a patch into smaller parts, and how to reuse them.

## Subpatches

A subpatch is an object that contains a patch of its own. In the main patch it's a single box, but everything inside it runs as part of your patch and is saved in the same file.

To try this, you'll replace the hi-hat of the drum sequencer with a subpatch. Open the sequencer you saved earlier, or paste the [finished patch](math-and-timing.md#the-finished-patch) into a new patch. In edit mode, paste the example below next to the existing hi-hat. It's a subpatch called `[pd hihat]`, with all the hi-hat objects inside.

![The pd hihat subpatch as a single box](./images/plugdata/pd-hihat.webp)

```
#N canvas 100 100 400 300 hihat 0;
#X obj 30 20 inlet;
#X obj 30 50 t b b;
#X obj 100 90 random 50;
#X obj 100 120 + 50;
#X msg 30 160 42;
#X obj 30 200 makenote 100 50;
#X obj 30 240 noteout 10;
#X connect 0 0 1 0;
#X connect 1 0 4 0;
#X connect 1 1 2 0;
#X connect 2 0 3 0;
#X connect 3 0 5 1;
#X connect 4 0 5 0;
#X connect 5 0 6 0;
#X connect 5 1 6 1;
#X restore 50 20 pd hihat;
```

Right-click `[pd hihat]` and choose **Open** to see how it's wired. It opens in a tab of its own. The `[inlet]` object at the top gives the `[pd hihat]` box its inlet, and passes on whatever you send to the box.

Click the sequencer's tab to go back. Delete the old hi-hat objects, from `[t b b]` down to the `[noteout 10]` on the right. Connect the **left outlet** of `[count 15]` to `[pd hihat]`. Start the sequencer in run mode. The hi-hat should still play on every step.

### Making a subpatch yourself

If the objects already exist, you can turn them into a subpatch in one go. Select them, right-click the selection and choose **Encapsulate** (<kbd data-command="Encapsulate">Cmd+Shift+E</kbd>). plugdata moves them into a new subpatch, and adds inlets and outlets for any connections to the rest of the patch.

To start with an empty subpatch, create an object named `[pd]` followed by a name, like `[pd snare]`. A new, empty canvas opens in a tab. For every inlet or outlet you want on the box, place an `[inlet]` or `[outlet]` object inside (`[inlet~]` or `[outlet~]` for signals). They appear on the box in the same left-to-right order. You can close the tab when you're done, because the contents stay in the box.

## Abstractions

If you copy `[pd hihat]` and change the velocity range in one copy, the other keeps its original range. Each copy is saved separately inside the main patch. But what if you want to change the velocity range for all your hi-hats at once?

An **abstraction** is a patch that you save in its own file and use as an object in other patches. It lets you build something once, like a drum sound or an effect, and reuse it wherever you need it.

For example, if you save the contents of `[pd hihat]` as `hihat.pd` in the same folder as your sequencer, you can create a `[hihat]` object just like you would create an `[osc~]` or `[metro]`. The object name is the file name without `.pd`.

You can create as many `[hihat]` objects as you like. Each runs independently, but they all load the same file. If you change the velocity range in `hihat.pd` and save it, every `[hihat]` uses the new range.

### Arguments

An abstraction can take **arguments**, like any other object. Inside an abstraction, `$1` stands for its first argument, `$2` for the second, and so on. The steps below turn the hi-hat into a general drum player, where the argument is the drum sound:

1. Stop the sequencer and switch to edit mode. Save the sequencer in a folder of its own (<kbd data-command="Save patch">Cmd+S</kbd>) if you haven't yet.
2. Create a new patch (<kbd data-command="New patch">Cmd+N</kbd>), paste the patch below, and save it as `drum.pd` in the same folder as your drum sequencer.
3. Back in the sequencer, replace `[pd hihat]` with `[drum 42]`, a closed hi-hat. Connect the left outlet of `[count 15]` to `[drum 42]` to play it on every step.
4. Add `[drum 39]` for a clap. To play it only on steps 2 and 10, connect the left outlet of `[count 15]` to `[sel 2 10]`, then connect the first two outlets of `[sel 2 10]` to `[drum 39]`.
5. Switch to run mode and turn on the toggle. Listen for two claps in each pattern, then turn the toggle off.

![The inside of drum.pd](./images/plugdata/drum-abstraction.webp)

```
#X obj 30 20 inlet;
#X obj 30 50 t b b;
#X obj 100 90 random 50;
#X obj 100 120 + 50;
#X obj 30 160 f \$1;
#X obj 30 200 makenote 100 50;
#X obj 30 240 noteout 10;
#X connect 0 0 1 0;
#X connect 1 0 4 0;
#X connect 1 1 2 0;
#X connect 2 0 3 0;
#X connect 3 0 5 1;
#X connect 4 0 5 0;
#X connect 5 0 6 0;
#X connect 5 1 6 1;
```

`[f]` (short for `[float]`) stores a number, and sends it out when it receives a bang. In the object box `[f $1]`, `$1` is replaced by the abstraction's first argument when the abstraction is created. In `[drum 39]` it becomes `[f 39]`, so each bang plays the clap.

:::note[$1 in message boxes]
In a message box, `$1` means something else. It's replaced by the first value of the message that arrives at the message box, each time one arrives. That's why `[f $1]` is an object box: a message box would replace `$1` with the incoming value, and a bang from `[t b b]` has none.
:::

### Abstractions in other folders

plugdata looks for abstractions next to the patch that uses them, and in the folders listed under **Settings > Paths**. To keep your abstractions in a subfolder, add `[declare -path foldername]` to your main patch, or include the folder in the name, like `[foldername/drum]`.

## Sending without connections

Sometimes a connection would have to cross the whole patch, or reach into a subpatch. `[send]` and `[receive]` (`[s]` and `[r]` for short) pass messages without a connection. For signals, use `[send~]` and `[receive~]`, or `[throw~]` and `[catch~]` to mix several signals into one.

One `[send]` can have many receivers: every message sent to `[s tempo]` comes out of every `[r tempo]`, across all open patches. In a DAW, only patches in the same instance of the plugdata plugin share send names.

Many interface objects, like knobs and sliders, can also send and receive directly: set their **Send symbol** and **Receive symbol** in the Inspector.

:::note[Local names with $0]
If two copies of an abstraction both use `[r tempo]`, they receive each other's messages. To keep a name local to one copy, start it with `$0`. Pd replaces `$0` with a number that's unique to each copy, so `[r $0-tempo]` in one copy never hears `[s $0-tempo]` in another. Subpatches inside the abstraction use the same number, so they share its local names.

You can also use `$0` in [array names](arrays.md#creating-an-array) and in a control's **Send symbol** and **Receive symbol**. In a message box, `$0` becomes 0.
:::

## Graph-on-parent

A subpatch or abstraction normally shows up as a plain box with its name. With **graph-on-parent**, it shows a part of its contents instead, so you can build interface objects with your own controls: a drum pad with a volume knob, or a synth voice with its own panel.

1. Open the subpatch or abstraction and switch it to edit mode (<kbd data-command="Run mode">Cmd+E</kbd>). Then right-click an empty spot of its canvas and choose **Properties**.
2. In the Inspector, set **Is graph** to **Yes**. A rectangle appears on the canvas: the **graph area**.
3. Move the knobs, sliders and other interface objects you want to show into the rectangle. To change its size, drag one of its corners; to move it, hold <kbd>Shift</kbd> and drag a corner. You can also set **Graph size** and **Graph position** in the Inspector.

   ![The graph area inside a subpatch](./images/plugdata/graph-on-parent-inside.webp)

On the parent patch, the box now shows the interface objects inside the graph area. The rest of the subpatch, with all its connections, stays hidden. The box also shows the subpatch's name and arguments in its top-left corner, behind your controls. To leave them out, set **Hide name and arguments** to **Yes**.

![The same subpatch seen from its parent patch](./images/plugdata/graph-on-parent.webp)

Graph-on-parent is also a way to design the interface of a patch you want to use as a plugin, because plugin mode then shows just the graph area (see [Building plugins](building-plugins.md#choosing-what-plugin-mode-shows)).

Next: [Arrays and audio files](arrays.md).
