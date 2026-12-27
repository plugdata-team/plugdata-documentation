---
title: "Creating your first patch"
---

In this chapter you'll build two patches: one that plays a steady tone, and a small synth you can play. If you haven't yet, read [Basic principles](basic-principles.md) first. It explains the terms used here.

You can build each patch by hand, or click **Copy** below its picture and paste the complete patch on an empty canvas with <kbd data-command="Paste">Cmd+V</kbd>.

:::note[Mind your ears]
A patch makes sound as soon as you build it, and a mistake can make it much louder than you expect. Turn your speakers down before you start, and use speakers rather than headphones when you try something for the first time. plugdata's [limiter](interface.md#limiter) helps reduce sudden jumps in volume. It's on by default. Leave it on while you experiment, but keep your volume low anyway.
:::

## A sine wave

Create a new patch (<kbd data-command="New patch">Cmd+N</kbd>), then place these three objects below each other:

- `[osc~ 440]`: a sine wave oscillator at 440 Hz
- `[*~ 0.1]`: multiplies the signal by 0.1, to lower the volume
- `[dac~]`: sends the signal to your speakers (*dac* stands for digital-to-analogue converter)

Connect the outlet of `[osc~]` to the left inlet of `[*~]`. Then connect the outlet of `[*~]` to **both** inlets of `[dac~]`: the left inlet is your left speaker, the right inlet the right one.

Make sure DSP is on: the :icon-power: power button in the toolbar should be on (it is by default). You should hear a steady tone.

Now control the pitch. Add a **float box** (<kbd data-command="New floatbox">Cmd+3</kbd>) above `[osc~]` and connect it to the left inlet. The box shows 0, but `[osc~]` keeps playing at 440 Hz until the box sends its first value.

Switch to run mode (<kbd data-command="Run mode">Cmd+E</kbd>) and drag the number upwards. The tone goes silent at first, because the frequency starts near 0 Hz, which is too low to hear. Keep dragging until it comes back, then listen to the pitch rise. Press <kbd data-command="Run mode">Cmd+E</kbd> again to go back to edit mode.

![The sine wave patch](./images/plugdata/sine-wave.webp)

```
#X floatatom 50 20 5 0 0 0 - - - 0;
#X obj 50 60 osc~ 440;
#X obj 50 100 *~ 0.1;
#X obj 50 140 dac~;
#X connect 0 0 1 0;
#X connect 1 0 2 0;
#X connect 2 0 3 0;
#X connect 2 0 3 1;
```

This patch shows the two kinds of connections side by side. The float box sends **control** messages (a new number every time the value changes while you drag), while everything below `[osc~]` is a **signal** that runs continuously.

`[osc~]` swings between -1 and 1, which already reaches full scale at the audio output. `[*~ 0.1]` lowers the volume and leaves room to mix in other sounds. Signals inside a patch can go beyond this range, but you need to bring them back down before they reach the output to avoid clipping.

Close this patch before you go on. Every open patch keeps running, so the tone would keep sounding under the next one.

## A simple synth

Next, build a synth you can play: an oscillator for the sound, and an **envelope** that shapes each note's volume over time, so notes fade in and out instead of playing forever.

Create a new patch and build this:

- `[keyboard]`: an on-screen piano (type `keyboard` in an object box). When you click a key, it sends a list of two numbers: the **MIDI note number** (60 is middle C) and the **velocity** (1 to 127), which sets how loud the note is. With the mouse, clicking lower on a key gives a higher velocity. Releasing the key ends the note, by sending the same note number with velocity 0.
- `[unpack f f]`: splits that list into its two numbers. Each `f` stands for a float, and gets its own outlet.
- `[mtof]`: converts the MIDI note number to a frequency in Hz ("MIDI to frequency").
- `[bl.square~]`: a square wave oscillator, which sounds brighter and buzzier than a sine. The *bl* stands for *band-limited*, which helps reduce [aliasing](glossary.md#aliasing).
- A **knob** (type `knob` in an object box): changes the **pulse width** of the square wave, the fraction of each cycle the wave spends above zero. At 0.5 you hear a hollow-sounding square wave. Values near 0 or 1 sound thinner and more nasal.
- `[adsr~ 10 200 0.5 400]`: an envelope with a 10 ms **A**ttack, 200 ms **D**ecay, a **S**ustain level of 0.5 and a 400 ms **R**elease. When a note starts, the level rises to its peak during the attack, then falls to the sustain level during the decay. It stays there while the key is held, and fades to 0 during the release. A velocity above 0 starts the envelope and sets its peak level to the velocity divided by 127, so a soft note is quieter. A velocity of 0 releases it.
- `[*~]`: multiplies the oscillator by the envelope.
- `[*~ 0.2]` and `[dac~]`: volume and output, as before.

To learn more about any of these objects, right-click it and choose **Help**. Its help file is a working example you can try.

Set the range of the knob first, then connect the objects:

1. A knob goes from 0 to 127 by default, but a pulse width is always between 0 and 1. Select the knob, open the :icon-inspector: **Inspector** in the sidebar and set **Minimum** to 0.05, **Maximum** to 0.95 and **Initial value** to 0.5.
2. Connect `[keyboard]` to `[unpack f f]`.
3. Connect the left outlet of `[unpack]` (the note) to `[mtof]`, then `[mtof]` to the left inlet of `[bl.square~]`.
4. Connect the knob to the second inlet of `[bl.square~]`, which sets the pulse width.
5. Connect the right outlet of `[unpack]` (the velocity) to the left inlet of `[adsr~]`.
6. Connect `[bl.square~]` to the left inlet of `[*~]`. Connect the left outlet of `[adsr~]` to the right inlet of `[*~]`.
7. Connect `[*~]` to `[*~ 0.2]`, then connect `[*~ 0.2]` to both inlets of `[dac~]`.

![The simple synth patch](./images/plugdata/simple-synth.webp)

```
#X obj 50 20 keyboard 17 80 3 3 0 0 empty empty;
#X obj 50 130 unpack f f;
#X obj 50 170 mtof;
#X obj 300 120 knob 50 0.05 0.95 0 0.5 empty empty #dfdfdf #7c7c7c #000000 1 0 0 0 1 320 0 0 0.5 empty empty 0 8 0 0 0 1 0 0 0 0;
#X text 355 140 pulse width;
#X obj 50 220 bl.square~;
#X obj 260 220 adsr~ 10 200 0.5 400;
#X obj 50 280 *~;
#X obj 50 320 *~ 0.2;
#X obj 50 360 dac~;
#X connect 0 0 1 0;
#X connect 1 0 2 0;
#X connect 1 1 6 0;
#X connect 2 0 5 0;
#X connect 3 0 5 1;
#X connect 5 0 7 0;
#X connect 6 0 7 1;
#X connect 7 0 8 0;
#X connect 8 0 9 0;
#X connect 8 0 9 1;
```

Switch to run mode, make sure DSP is on and click a few keys. Now <kbd>Shift</kbd>+click a key to hold the note while you turn the knob. Listen to how the sound changes as you change the pulse width.

With the first key still held, click a second key. The pitch changes, but you only hear one note at a time. This synth is **monophonic**. Release the second key and the sound fades out, even though the first key is still held. <kbd>Shift</kbd>+click the first key again to release it. In [Going polyphonic](polyphony.md), you'll give each note its own oscillator and envelope so you can play chords.

:::note[Playing from a MIDI keyboard]
To play the synth from a MIDI keyboard or your digital audio workstation (DAW), replace `[keyboard]` and `[unpack f f]` with `[notein]`: its first outlet is the note, its second the velocity. See [Audio setup](audio-setup.md) for enabling MIDI inputs.
:::

## Saving your synth

Press <kbd data-command="Save patch">Cmd+S</kbd> to save the patch as `synth.pd`.

When you open it again, the knob starts at its **Initial value**. If you want it to remember where you left it instead, switch to edit mode, select the knob and turn on **Save state** in the Inspector, then save the patch again.

Other controls don't remember their values by default either. For sliders and toggles, you can turn on **Initialise** in the Inspector. A float box always starts at 0, but in the next chapter you'll use `[loadbang]` to set its value when the patch opens.

Next: [Messages, math and timing](math-and-timing.md), where you'll build a drum sequencer.
