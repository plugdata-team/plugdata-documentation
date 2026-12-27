# plugdata documentation

The guides, tutorials and object reference for [plugdata](https://plugdata.org), published at [plugdata.org/documentation](https://plugdata.org/documentation/).

- `content/` is what readers get: the pages, their index, and the icons and images they use.
- `reference/` is the object reference: a file for every object.
- `screenshots/` makes the screenshots in `content/images/plugdata/`, which aren't kept in the repository.

## Pages

A page is a Markdown file in `content/` with its title in the front matter. The website and the documentation window of plugdata show the same files, so besides standard Markdown, pages only use:

| In a page | Shown as |
| --- | --- |
| `[Audio setup](audio-setup.md#in-a-daw)` | A link to another page |
| `` `[osc~ 440]` `` | A link to that object in the reference |
| `:icon-console:` | The icon `icons/console.svg` |
| A code block that starts with `#N` or `#X` | A patch that can be copied |
| `:::note` or `:::caution[Title]`, closed by `:::` | An aside |
| `<kbd data-command="Save patch">Cmd+S</kbd>` | The shortcut of a plugdata command: its default on the website, in the style the reader picks there, and the reader's own in plugdata |
| `<kbd>Shift</kbd>+click` | Any other key |
| `<span class="web-only">…</span>` | Text that plugdata leaves out |
| `<span class="mac-only">…</span>` and `pc-only` | Text for one system |

### Shortcuts

- `data-command` is the exact name of the command under **Settings > Shortcuts** in plugdata. The text is its default shortcut in the Pure Data style on a QWERTY keyboard, as one string.
- Always write `Cmd`, never `Cmd/Ctrl`. Separate alternatives with ` or `, as in `Backspace or Delete`.
- If the default differs per system, put one `<kbd data-command>` in a `mac-only` span and one in a `pc-only` span. Use `Cmd` in both, because iPads show the `pc-only` one.
- Everything else keeps plain `<kbd>` keys: mouse gestures such as `<kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+click`, fixed keys such as Enter, Esc and Tab, shortcuts of other programs, and the tables that compare the Pure Data and Max/MSP styles, which show defaults on purpose.
- Don't add the shortcut of another style, or say which style a shortcut belongs to. The website has a menu that shows the Max/MSP style or the Pure Data style for AZERTY keyboards instead. Their shortcuts are in `docs/src/plugins/plugdata.mjs` of its repository.
- Wrap a remark that's only true on the website in `web-only`, like where that menu is. The sentence must still read well without it.

## Index

`content/index.json` lists the pages in reading order. An entry is one of:

- `"first-patch"`: a page, named by its title
- `{ "slug": "interface", "label": "Overview" }`: a page under another name
- `{ "label": "Tutorial", "items": [] }`: a group of entries
- `{ "label": "Object reference", "link": "/reference/" }`: something that isn't a page here, relative to where the documentation is published

## Object reference

`reference/` has a folder per library, with a JSON file per object that's named after the object:

| Key | Holds |
| --- | --- |
| `title` | The object's name, followed by its aliases |
| `description` | What it does, in one line |
| `origin` | The library it comes from |
| `categories` | The categories it's listed under |
| `inlets`, `outlets` | From left to right, the `messages` that each one takes or sends, with their `type` and `description`. `repeat` is true for one that stands for any number of them |
| `arguments` | The `type`, `default` and `description` of each argument, in order |
| `flags` | The `name` and `description` of each flag |
| `methods` | The messages the object understands, with their `type` and `description` |
| `body` | The full description |

## Screenshots

`screenshots/screenshots.json` lists the screenshots. Each one shows a patch from `screenshots/patches/`, or the first patch under a heading of a page. Taking them needs Docker:

```bash
python3 screenshots/screenshot.py screenshots/screenshots.json
```

Add `--only sine-wave` for a single one. `screenshots/screenshot.py --help` explains the options. Images that aren't made this way, like those in `content/images/daw/`, are kept in the repository.

## Publishing

- Every push to `main` shows up at [plugdata.org/docs-testing](https://plugdata.org/docs-testing/), to look at a change first.
- Only **Publish documentation** puts `main` on [plugdata.org/documentation](https://plugdata.org/documentation/). It's a workflow under **Actions**, started with **Run workflow**.

Both take the screenshots, pack `content/` and `reference/` into `documentation.tar.gz`, and replace that file on a release: `documentation-testing` or `documentation`. The website shows what those two releases hold. A push takes every screenshot, which takes a while. When publishing a change that needs no new ones, fill in `none` for the screenshots, or the names of the ones to take: the others stay as they are in the release.

## Preview

To see the pages while you write, clone the [website](https://github.com/plugdata-team/plugdata-team.github.io) and this repository into its `docs/documentation` folder:

```bash
git clone https://github.com/plugdata-team/plugdata-team.github.io
git clone https://github.com/plugdata-team/plugdata-documentation plugdata-team.github.io/docs/documentation
```

Then run `npm install` and `npm run dev` in the website's `docs` folder. It shows the pages of that clone, and downloads the screenshots it doesn't have from the `documentation` release.
