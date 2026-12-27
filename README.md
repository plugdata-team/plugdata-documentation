# plugdata documentation

The guides, tutorials and object reference for [plugdata](https://plugdata.org), published at [plugdata.org/documentation](https://plugdata.org/documentation/).

## Structure

- `content/`: the pages, with their icons and images. `index.json` lists the pages in reading order.
- `reference/`: the object reference, with a folder per library and a JSON file per object.
- `screenshots/`: the patches and script that generate `content/images/plugdata/`, which is mostly not in git. `screenshots.json` lists the screenshots. Each is taken in six of plugdata's themes: light, and dark, fangs, warm, classic and max in a folder of their own.

## Markdown format

Pages are standard Markdown with a `title` in the front matter, plus:

| Write | To get |
| --- | --- |
| `` `[osc~ 440]` `` | A link to the object's reference |
| `:icon-console:` | The icon `content/icons/console.svg` |
| `<kbd data-command="Save patch">Cmd+S</kbd>` | The shortcut of a plugdata command |
| `<kbd>Cmd</kbd>/<kbd>Ctrl</kbd>+click` | Any other key or mouse gesture |
| A code block that starts with `#N` or `#X` | A patch that can be copied |
| `:::note` or `:::caution[Title]`, closed by `:::` | An aside |
| `<span class="mac-only">…</span>`, or `pc-only` | Text for one system |
| `![Text](./images/plugdata/name.webp)` | A screenshot, in the reader's theme on the website |
| `<span class="web-only">…</span>` | Text that's hidden inside plugdata |

`data-command` is the command's exact name under **Settings > Shortcuts**, and the text is its default in the Pure Data style. Only write `Cmd` there, not `Cmd/Ctrl`: it's adapted to the reader's system and shortcut style.

## Deploying

### Locally

Clone this repository into the [website](https://github.com/plugdata-team/plugdata-website), and run that:

```bash
git clone https://github.com/plugdata-team/plugdata-website
git clone https://github.com/plugdata-team/plugdata-documentation plugdata-website/docs/documentation
cd plugdata-website/docs
npm install
npm run dev
```

Missing screenshots are downloaded from the latest release. To take one yourself, run this in the root of this repository, with Docker running:

```bash
python3 screenshots/screenshot.py screenshots/screenshots.json --only sine-wave
```

Add `--theme dark` to take it in one theme only.

### Releases

1. Push to `main`, and check the result at [plugdata.org/docs-testing](https://plugdata.org/docs-testing/). **Show changes** in its toolbar marks the differences with the live documentation.
2. Run the **Publish documentation** workflow under **Actions** to put `main` live.

Documentation for the next version of plugdata goes on the `develop` branch. A push to it shows up at [plugdata.org/docs-develop](https://plugdata.org/docs-develop/), with screenshots of the latest develop build of plugdata. To take them again after a new build, run the **Develop documentation** workflow on `develop`.

These workflows only take the screenshots that changed. To take others again, name them when you run **Publish documentation**, or fill in `all`.
