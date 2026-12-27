---
title: "Keyboard shortcuts"
---

These are plugdata's shortcuts for the system you're reading this on.<span class="web-only"> They're the defaults: the documentation in the app shows your own shortcuts.</span> On an iPhone or iPad without a keyboard, see [touch controls](faq.md#what-are-the-differences-on-ios).

You can change any shortcut under **Settings > Shortcuts**. **Reset to Pd defaults** and **Reset to Max defaults** reset all shortcuts. Only the shortcuts for [placing objects](#placing-objects) differ between the two styles.

In [plugin mode](basic-principles.md#edit-mode-and-run-mode), all shortcuts are off except the ones to leave plugin mode and to quit.

## File and window

| Action | Shortcut |
|---|---|
| New patch | <kbd data-command="New patch">Cmd+N</kbd> |
| Open patch | <kbd data-command="Open patch...">Cmd+O</kbd> |
| Save | <kbd data-command="Save patch">Cmd+S</kbd> |
| Save as | <kbd data-command="Save patch as...">Cmd+Shift+S</kbd> |
| Close tab | <kbd data-command="Close tab">Cmd+W</kbd> |
| Next tab | <span class="mac-only"><kbd data-command="Next Tab">Cmd+Shift+]</kbd></span><span class="pc-only"><kbd data-command="Next Tab">Cmd+Page Down</kbd></span> |
| Previous tab | <span class="mac-only"><kbd data-command="Previous Tab">Cmd+Shift+[</kbd></span><span class="pc-only"><kbd data-command="Previous Tab">Cmd+Page Up</kbd></span> |
| Settings | <kbd data-command="Open Settings">Cmd+,</kbd> |
| Compile... | <kbd data-command="Compile...">Cmd+Shift+C</kbd> |
| Quit the standalone app | <kbd data-command="Quit">Cmd+Q</kbd> |

## Editing

These work in edit mode.

| Action | Shortcut |
|---|---|
| Undo | <kbd data-command="Undo">Cmd+Z</kbd> |
| Redo | <kbd data-command="Redo">Cmd+Shift+Z</kbd> |
| Cut | <kbd data-command="Cut">Cmd+X</kbd> |
| Copy | <kbd data-command="Copy">Cmd+C</kbd> |
| Paste | <kbd data-command="Paste">Cmd+V</kbd> |
| Duplicate | <kbd data-command="Duplicate">Cmd+D</kbd>, or <kbd>Alt</kbd>+drag |
| Delete | <kbd data-command="Delete">Backspace or Delete</kbd> |
| Select all | <kbd data-command="Select all">Cmd+A</kbd> |
| With one object or connection selected, select the next one | <kbd>Tab</kbd> |
| Move the selection by one grid step | Arrow keys |
| Move the selection by one pixel | <kbd>Shift</kbd>+arrow keys |
| Move the selection by four grid steps | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+arrow keys |
| Connect the selected objects | <kbd data-command="Create connection">Cmd+K</kbd> |
| Remove the selected connections | <kbd data-command="Remove Connections">Cmd+Shift+K</kbd> |
| Encapsulate | <kbd data-command="Encapsulate">Cmd+Shift+E</kbd> |
| Triggerize | <kbd data-command="Triggerize">Cmd+T</kbd> |
| Tidy | <kbd data-command="Tidy">Cmd+Shift+R</kbd> |
| Switch a connection between curved and segmented | <kbd data-command="Connection style">Cmd+L</kbd> |
| Tidy connection | <kbd data-command="Tidy connection">Cmd+Shift+Y</kbd> |

While you're making a connection:

| Action | Shortcut |
|---|---|
| Cancel it | <kbd>Esc</kbd> |
| Move its start to the object's next outlet (or next inlet, if you started from an inlet) | <kbd>Tab</kbd> |
| Make it and keep dragging, to make several in a row | Tap <kbd>Shift</kbd> while over the target inlet |

[Editing patches](editing-patches.md) explains these in more detail.

## Placing objects

These place a new box under the mouse, in edit mode. With one object selected, the box goes below that object and is connected to it (see [Autopatching](editing-patches.md#autopatching)).

| To place a... | Pure Data style | Max/MSP style |
|---|---|---|
| Object | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>1</kbd> | <kbd>N</kbd> |
| Message | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>2</kbd> | <kbd>M</kbd> |
| Float box | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>3</kbd> | <kbd>F</kbd> |
| List box | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>4</kbd> | |
| Comment | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>5</kbd> | <kbd>C</kbd> |
| Bang | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> | <kbd>B</kbd> |
| Toggle | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>T</kbd> | <kbd>T</kbd> |
| Number box | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>N</kbd> | <kbd>I</kbd> |
| Vertical slider | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd> | <kbd>S</kbd> |
| Horizontal slider | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>J</kbd> | |
| Vertical radio | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>D</kbd> | |
| Horizontal radio | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>I</kbd> | |
| VU meter | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>U</kbd> | |
| Array | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>A</kbd> | |
| Graph | <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>G</kbd> | |

An empty cell means the Max/MSP style has no shortcut for that object. You can place those and other objects from the [add object menu](interface.md#adding-objects).

On an AZERTY keyboard, the Pure Data style shortcuts use the keys of the number row without <kbd>Shift</kbd> (<kbd>&</kbd> <kbd>é</kbd> <kbd>"</kbd> <kbd>'</kbd> <kbd>(</kbd> for 1 to 5).<span class="web-only"> The other pages show one style: pick it with the :icon-keyboard: menu in the bottom right corner, which is hidden when the window is narrow.</span>

## View and zoom

| Action | Shortcut |
|---|---|
| Zoom in | <kbd data-command="Zoom in">Cmd+=</kbd>, or <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+scroll |
| Zoom out | <kbd data-command="Zoom out">Cmd+-</kbd>, or <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+scroll |
| Zoom to 100% | <kbd data-command="Zoom 100%">Cmd+0</kbd> |
| [Zoom to fit](interface.md#zoom) | <kbd data-command="Zoom to fit all">Cmd+Shift+0</kbd> |
| Jump to origin | <kbd data-command="Go to origin">Cmd+9</kbd> |
| Move around | Scroll, or drag with <kbd data-command="Pan drag key">Space</kbd> held or with the middle mouse button |
| Scroll sideways | <kbd>Shift</kbd>+scroll |
| Show or hide the sidebar | <kbd data-command="Toggle Right Sidebar">Cmd+]</kbd> |
| Show or hide the left sidebar | <kbd data-command="Toggle Left Sidebar">Cmd+[</kbd> |
| Search the patch | <kbd data-command="Search Current Patch">Cmd+F</kbd> |
| Documentation browser | <kbd data-command="Show Browser">Cmd+B</kbd> |
| Clear the console | <kbd data-command="Clear Console">Cmd+Shift+L</kbd> |
| Object browser | <kbd data-command="Open Object Browser">Shift+?</kbd> |
| Reference of the selected object | <kbd data-command="Open Reference">F1</kbd> |
| Help file of the selected object | <kbd data-command="Open Help">F2</kbd>, or <kbd>Alt</kbd>+click in edit mode |
| Show the overlays set to appear with the overlay button | Hold <kbd>Alt</kbd>+<kbd>Shift</kbd> |

## Modes and audio

| Action | Shortcut |
|---|---|
| Switch between edit and run mode | <kbd data-command="Run mode">Cmd+E</kbd>, or <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+click on an empty part of the canvas |
| Use run mode while in edit mode | Hold <kbd>Cmd</kbd>/<kbd>Ctrl</kbd> |
| Presentation mode | <kbd data-command="Presentation Mode">Cmd+P</kbd> |
| Plugin mode | <kbd data-command="Plugin mode">Cmd+Shift+P</kbd> |
| DSP on or off | <kbd data-command="Toggle DSP">Cmd+.</kbd> |

The <kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+click switch can be turned off under **Settings > Advanced**.

## Mouse and modifier keys

These work in edit mode.

| Action | How |
|---|---|
| Create an object | Double-click an empty part of the canvas |
| Add to or remove from the selection | <kbd>Shift</kbd>+click |
| Select only connections | <kbd>Alt</kbd>+drag a selection rectangle |
| Move without snapping | Hold <kbd>Shift</kbd> while dragging |
| Insert an object into a connection | <kbd>Shift</kbd>+drag the object onto the connection |
| Take an object out of its connections | <kbd>Shift</kbd>+drag the connected object |
| Connect several selected objects to one inlet | <kbd>Shift</kbd>+drag from the first outlet of one of them to the inlet |
