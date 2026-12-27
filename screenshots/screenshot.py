#!/usr/bin/env python3
"""Screenshots of patches, rendered by a plugdata Linux release on a virtual X11 display in Docker.

  screenshot.py patch.pd                        crop to the patch contents, writes patch.webp and patch@2x.webp
  screenshot.py patch.pd --area 40,60,300,200   crop to x,y,width,height in patch coordinates
  screenshot.py patch.pd --grid                 label the patch coordinates, to pick an --area
  screenshot.py patch.pd --edit                 edit mode (grid dots, coloured iolets) instead of run mode
  screenshot.py patch.pd --window               the whole plugdata window
  screenshot.py patch.pd --window --grid        label the window coordinates, to pick a --crop or click positions
  screenshot.py patch.pd --window --crop 0,0,400,300
  screenshot.py patch.pd --step "rightclick patch 80 40" --step "key Down"
  screenshot.py patch.pd --label "60 40 at 130 20 An inlet" --label "60 75 1"
  screenshot.py page.md#a-heading               the first patch in the code blocks under that heading
  screenshot.py --object "knob -size 60"        a single object
  screenshot.py shots.json --cache folder       only the shots that changed since the last time with that folder
  screenshot.py shots.json                      many at once; paths are relative to the json file:
      [{"patch": "osc.pd", "out": "images/osc.webp", "area": [40, 60, 300, 200]},
       {"object": "vsl", "out": "images/vsl.webp", "scale": 4}]
Keys in shots.json have the same names as the options; options on the command line apply to all shots.
Each of these shots is taken in light, dark, fangs, warm, classic and max, unless it has a "theme" or --theme is given.
The light one is written to "out", the others to a folder next to it with the name of the theme: images/dark/osc.webp.
"themes" has other values for the keys of a shot in some themes: {"classic": {"steps": ["move patch 44 85"]}}.
Keys for json only: "settings" is merged into plugdata's settings.json, "toolchain": true makes plugdata think
the compiler toolchain is installed, to screenshot the compile dialog, "audio": false runs plugdata without an audio device,
"library": ["synth.pd", "page.md#a-heading"] puts patches in the Library of the welcome screen,
and "ignore": [x, y, w, h] is a box in @2x image pixels (not counting the shadow) whose content changes on every run.

Images are lossless webp with rounded corners, rendered at 2x and scaled down for the 1x version. "frame" is "border" (the default for canvas shots), "shadow"
(the default for --window without --crop) or "none" (the default with --crop).

Steps are performed in order, after the patch has started (and after switching to edit mode with --edit):
  click|rightclick|doubleclick|move X Y      window coordinates, or patch coordinates: click patch X Y
  drag X1 Y1 X2 Y2                           likewise: drag patch X1 Y1 X2 Y2
  key|keydown|keyup NAME                     xdotool key names, like ctrl+period
  type TEXT
  wait SECONDS
A step gets 6 seconds to show something, and is done once nothing new has shown for 2 seconds: add a wait for what comes later.
The mouse is moved out of the way afterwards, unless the last step is a move.

Labels are drawn over the image, looking like plugdata's tooltips. They use the coordinates that --grid shows:
  X Y TEXT                                   a label centred on that point
  X Y at X2 Y2 TEXT                          a dot on that point, with a line to a label centred on X2 Y2
A text of one or two characters, like a number, becomes a round marker.

Needs Docker. The first run builds the image, which downloads plugdata. Each shot takes 10 to 60 seconds, in a container
of its own with two CPUs, and as many are taken at the same time as Docker has CPUs for. --parallel sets another number:
with more than that, each container gets one CPU.
An existing image is only overwritten when something visibly changed: faint rendering noise, the CPU meter and the window
corners don't count. Scopes and running metros still differ on every run.

--cache also keeps the images in a folder, under a name made from all that a shot depends on: its keys in shots.json,
its patches, this script and the plugdata build. A shot that is in there is copied instead of taken, unless --retake names it.
"""
import argparse, concurrent.futures, contextlib, functools, hashlib, io, json, os, platform, re, shutil, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

VERSION = "v0.9.4"
RELEASES = "https://github.com/plugdata-team/plugdata/releases/download"
THEMES = ["light", "dark", "fangs", "warm", "classic", "max"]  # that a shots.json is taken in
DEFAULTS = {"area": None, "theme": "light", "scale": 2, "margin": 20, "size": None, "edit": False,
            "grid": False, "window": False, "wait": 1.5, "crop": None, "steps": [], "settings": {},
            "toolchain": False, "ignore": None, "frame": None, "audio": True, "labels": [], "library": []}

DOCKERFILE = """FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \\
    xvfb xauth xdotool xcompmgr python3-pil xz-utils ca-certificates libasound2t64 libjack-jackd2-0 \\
    libgl1 libglx-mesa0 libgl1-mesa-dri libegl1 libfreetype6 libfontconfig1 libcurl4t64 libxkbcommon0 \\
    libx11-6 libxext6 libxinerama1 libxrandr2 libxcursor1 libxi6 libxcomposite1 libxrender1 && rm -rf /var/lib/apt/lists/*
{source} /opt/plugdata.tar.xz
RUN tar -xf /opt/plugdata.tar.xz -C /opt && rm /opt/plugdata.tar.xz
ENV HOME=/home/shot
RUN mkdir -p $HOME && (timeout 10 xvfb-run -a /opt/plugdata/Standalone/plugdata || true) \\
    && cp $HOME/Documents/plugdata/settings.json /opt/settings.json && chmod -R a+rwX $HOME
"""


def download(plugdata):
    arch = "aarch64" if platform.machine() in ("arm64", "aarch64") else "x64"
    return f"{RELEASES}/{plugdata}/plugdata-Ubuntu-24.04-{arch}.tar.xz"


def docker_image(plugdata):
    local = Path(plugdata).is_file()
    # ADD would unpack a local archive
    source = "COPY plugdata.tar.xz" if local else f"ADD {download(plugdata)}"
    dockerfile = DOCKERFILE.replace("{source}", source)
    stamp = f"{Path(plugdata).stat().st_mtime_ns}" if local else ""
    tag = "plugdata-screenshot:" + hashlib.sha1((dockerfile + stamp).encode()).hexdigest()[:12]
    if subprocess.run(["docker", "image", "inspect", tag], capture_output=True).returncode:
        with tempfile.TemporaryDirectory() as context:
            Path(context, "Dockerfile").write_text(dockerfile)
            if local:
                shutil.copy(plugdata, Path(context, "plugdata.tar.xz"))
            subprocess.run(["docker", "build", "-t", tag, context], check=True)
    return tag


def build_id(plugdata):
    """Tells one plugdata build from another, also when a release got new files under the same tag."""
    if Path(plugdata).is_file():
        return hashlib.sha1(Path(plugdata).read_bytes()).hexdigest()
    with urllib.request.urlopen(urllib.request.Request(download(plugdata), method="HEAD")) as response:
        return plugdata + response.headers["ETag"]


def cache_key(job, build):
    """A name for all that a shot depends on: this script, the plugdata build, its keys in shots.json and its patches."""
    digest = hashlib.sha1(Path(__file__).read_bytes() + build.encode())
    digest.update(json.dumps({k: v for k, v in job.items() if k not in ("out", "patch", "library")}, sort_keys=True).encode())
    patches = [(job["patch"], job["heading"])] if job.get("patch") else []
    for path, heading in patches + [entry.partition("#")[::2] for entry in job["library"]]:
        digest.update(f"{Path(path).name}#{heading}".encode())
        if heading:
            digest.update(markdown_patch(Path(path), heading).encode())
        else:  # it can use the files next to it
            for file in sorted(Path(path).parent.iterdir()):
                if file.is_file() and not file.name.startswith("."):
                    digest.update(file.name.encode() + file.read_bytes())
    return digest.hexdigest()[:16]


def host():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help="a .pd patch or a .json list of shots")
    parser.add_argument("-o", "--out")
    parser.add_argument("--object", help="screenshot a single object box with this text")
    parser.add_argument("--area", type=lambda s: [int(v) for v in s.split(",")], help="x,y,width,height")
    parser.add_argument("--theme", help="one of plugdata's own themes (default: light, or several for a shots.json)")
    parser.add_argument("--frame", choices=["border", "shadow", "none"])
    parser.add_argument("--scale", type=float, help="pixels per patch unit of the @2x image (default 2)")
    parser.add_argument("--margin", type=int, help="space around the contents when there's no --area (default 20)")
    parser.add_argument("--size", help="plugdata window size, default 1200x800, or 1000x660 with --window")
    parser.add_argument("--wait", type=float, help="seconds the patch runs before capturing (default 1.5)")
    parser.add_argument("--crop", type=lambda s: [int(v) for v in s.split(",")], help="x,y,width,height of the window")
    parser.add_argument("--step", dest="steps", action="append", help="mouse or keyboard action, can be repeated")
    parser.add_argument("--label", dest="labels", action="append", help="label or numbered marker, can be repeated")
    parser.add_argument("--only", action="append", help="only the shots with this file name (without .webp)")
    for flag in ("edit", "grid", "window"):
        parser.add_argument(f"--{flag}", action="store_true", default=None)
    parser.add_argument("--plugdata", default=VERSION, help=f"release tag or Linux .tar.xz (default {VERSION})")
    parser.add_argument("--cache", help="folder that keeps the shots: one that would come out the same is copied from it instead of taken")
    parser.add_argument("--retake", action="append", default=[], help="with --cache, a shot to take anyway, in every theme: its file name without .webp, or all")
    parser.add_argument("--parallel", type=int, help="shots taken at the same time (default: half of Docker's CPUs, most: all of them)")
    args = parser.parse_args()

    options = {k: v for k, v in vars(args).items() if k in DEFAULTS and v is not None}
    many = bool(args.input) and args.input.endswith(".json")
    if many:
        base, shots = Path(args.input).resolve().parent, json.loads(Path(args.input).read_text())
    else:
        if not args.input and not args.object:
            parser.error("give a patch, a shots.json or --object")
        base, shots = Path.cwd(), [{"patch": args.input, "object": args.object, "out": args.out}]
    if args.only:
        shots = [shot for shot in shots if Path(shot.get("out") or "").stem in args.only]
        if len(shots) < len(set(args.only)):
            parser.error("no shot with that name")
    if many:
        themes = lambda shot: [args.theme or shot["theme"]] if args.theme or "theme" in shot else THEMES
        shots = [{**shot, **overrides.get(theme, {}), "theme": theme} for shot in shots for overrides in [shot.pop("themes", {})] for theme in themes(shot)]

    jobs, mounts = [], {}
    for shot in shots:
        job = {**DEFAULTS, **shot, **options}
        if job["area"] and len(job["area"]) != 4:
            parser.error("--area takes x,y,width,height")
        if job["window"] and job["area"]:
            parser.error("--window can't be combined with --area, use --crop")
        if job["crop"] and (not job["window"] or len(job["crop"]) != 4):
            parser.error("--crop takes x,y,width,height, together with --window")
        job["size"] = job["size"] or ("1000x660" if job["window"] else "1200x800")
        if job.get("patch"):
            path, _, job["heading"] = job["patch"].partition("#")
            job["patch"] = str((base / path).resolve())
            if not Path(job["patch"]).is_file():
                parser.error(f"no such patch: {job['patch']}")
            mounts.setdefault(str(Path(job["patch"]).parent), "ro")
        job["library"] = [str((base / entry).resolve()) for entry in job["library"]]
        for entry in job["library"]:
            mounts.setdefault(str(Path(entry).parent), "ro")
        name = job.get("heading") or Path(job["patch"]).stem if job.get("patch") else job["object"].split()[0].split("/")[-1]
        out = (base / (job.get("out") or name + ".webp")).resolve()
        if many and job["theme"] != "light":
            out = out.parent / job["theme"] / out.name
        out.parent.mkdir(parents=True, exist_ok=True)
        job["out"], mounts[str(out.parent)] = str(out), "rw"
        jobs.append(job)

    todo, kept = jobs, {}
    if args.cache:
        if set(args.retake) - {"all", *(Path(job["out"]).stem for job in jobs)}:
            parser.error("no shot with that name to retake")
        cache, build = Path(args.cache), build_id(args.plugdata)
        cache.mkdir(parents=True, exist_ok=True)
        for job in jobs:
            out = Path(job["out"])
            kept[job["out"]] = [(image, cache / f"{cache_key(job, build)}-{image.name}") for image in (out, out.with_stem(out.stem + "@2x"))]
        if not args.only and not args.theme:  # what no shot uses anymore
            for file in set(cache.iterdir()) - {copy for pairs in kept.values() for _, copy in pairs}:
                file.unlink()
        retake = lambda job: {"all", Path(job["out"]).stem} & set(args.retake) or not all(copy.is_file() for _, copy in kept[job["out"]])
        todo = [job for job in jobs if retake(job)]
        for job in jobs:
            if not retake(job):
                for image, copy in kept[job["out"]]:
                    shutil.copy(copy, image)
        print(f"{len(jobs) - len(todo)} of {len(jobs)} shots are in {cache}", flush=True)
        if not todo:
            return

    command = ["docker", "run", "--rm", "--init", "-v", f"{Path(__file__).resolve()}:/screenshot.py:ro"]
    if hasattr(os, "getuid"):
        command += ["-u", f"{os.getuid()}:{os.getgid()}"]
    for folder, mode in mounts.items():
        command += ["-v", f"{folder}:{folder}:{mode}"]
    script = [docker_image(args.plugdata), "python3", "/screenshot.py", "--in-container"]
    cpus = int(subprocess.check_output(["docker", "info", "-f", "{{.NCPU}}"]))
    width = 2 if (args.parallel or 0) <= cpus // 2 else 1
    free = list(range(0, cpus - width + 1, width))[:args.parallel] or [0]

    def docker(job, **kwargs):
        """Runs a container on CPUs of its own. With two, plugdata has one to itself."""
        cpu = free.pop()
        try:
            return subprocess.run([*command, "--cpuset-cpus", f"{cpu}-{min(cpu + width - 1, cpus - 1)}", *script, json.dumps(job)], **kwargs)
        finally:
            free.append(cpu)

    def take(job):
        code = docker(job).returncode
        for image, copy in kept.get(job["out"], []) if not code else []:
            shutil.copy(image, copy.with_suffix(".part"))  # a run that is cancelled must not leave half an image in the cache
            copy.with_suffix(".part").replace(copy)
        return code

    with concurrent.futures.ThreadPoolExecutor(len(free)) as pool:
        # Where the canvas is in each size of window is found first. After that, every shot runs in a container of its own
        uses_canvas = lambda job: not job["window"] or any(" patch " in step for step in job["steps"])
        windows = sorted({(job["scale"], job["size"]) for job in todo if uses_canvas(job)})
        found = list(pool.map(lambda window: docker(dict(zip(("scale", "size"), window)), stdout=subprocess.PIPE), windows))
        if any(process.returncode for process in found):
            sys.exit(1)
        canvases = {window: json.loads(process.stdout) for window, process in zip(windows, found)}
        for job in todo:
            job["canvas"] = canvases.get((job["scale"], job["size"]))
        sys.exit(max(pool.map(take, todo)))


# Everything below runs inside the container

SHADOW = 18  # plugdata's window shadow, which is outside the screenshots
SHADOW_PAD = 30  # room for the shadow that add_frame draws
audio_starts = []  # when the current plugdata began playing into the sound card
ELEMENT = re.compile(r"^(#X (?:obj|msg|text|floatatom|symbolatom|listbox|restore)\s+)(-?\d+)(\s+)(-?\d+)")
COORDS = re.compile(r"^(#X coords (?:\S+ ){6}[12] )(-?\d+) (-?\d+)")


def top_level(patch):
    """Splits a patch into records, and also returns the indices of those placed on the top-level canvas."""
    records, depth, indices = re.split(r"(?<!\\);\r?\n", patch), 0, []
    for i, record in enumerate(records):
        if record.startswith("#N canvas"):
            depth += 1
            continue
        if record.startswith("#X restore"):
            depth -= 1
        if depth == 1 and ELEMENT.match(record):
            indices.append(i)
    return records, indices


def markdown_patch(path, heading):
    """The first patch in a code block under the heading (a slug like "a-simple-synth")."""
    current, block = "", None
    for line in path.read_text().splitlines():
        if block is None:
            if line.startswith("```"):
                block = []
            elif line.startswith("#"):
                current = re.sub(r"[^\w\- ]", "", line.lstrip("#").strip().lower()).replace(" ", "-")
        elif not line.startswith("```"):
            block.append(line)
        else:
            if current == heading and block and block[0].startswith("#"):
                return "#N canvas 0 0 450 300 12;\n" + "\n".join(block) + "\n"
            block = None
    sys.exit(f"no patch under #{heading} in {path.name}")


def prepare_patch(job, folder):
    """Writes a copy of the patch, moved so that the wanted part is in view. Returns its path and the offset."""
    if job.get("patch"):
        source = Path(job["patch"])
        for sibling in source.parent.iterdir():  # keeps abstractions and relative files working
            if sibling.name != source.name:
                (folder / sibling.name).symlink_to(sibling)
        name, text = source.name, source.read_text(errors="surrogateescape")
        if job["heading"]:
            name, text = job["heading"] + ".pd", markdown_patch(source, job["heading"])
    else:
        box = job["object"].replace("$", "\\$").replace(",", " \\,").replace(";", " \\;")
        name, text = "object.pd", f"#N canvas 0 0 450 300 12;\n#X obj 0 0 {box};\n"

    dx = dy = 0
    if not job["window"]:
        records, indices = top_level(text)
        pad = max(job["margin"], 20)
        if job["area"]:
            x, y = job["area"][:2]
        else:
            positions = [ELEMENT.match(records[i]) for i in indices] or sys.exit(f"{name} is empty")
            x, y = min(int(m[2]) for m in positions), min(int(m[4]) for m in positions)
        dx, dy = pad - x, pad - y
        for i in indices:
            records[i] = ELEMENT.sub(lambda m: f"{m[1]}{int(m[2]) + dx}{m[3]}{int(m[4]) + dy}", records[i])
        # the graph-on-parent area of the patch itself has to move along
        for i in (-2, -1):
            records[i] = COORDS.sub(lambda m: f"{m[1]}{int(m[2]) + dx} {int(m[3]) + dy}", records[i])
        text = ";\n".join(records)

    (folder / name).write_text(text, errors="surrogateescape")
    return folder / name, (dx, dy)


def built_in_themes():
    """The default themes, which are a JSON string inside the plugdata binary."""
    binary = Path("/opt/plugdata/Standalone/plugdata").read_bytes()
    start = binary.rfind(b"[", 0, binary.index(b'"name": "max"'))
    themes = json.JSONDecoder().raw_decode(binary[start:start + 100000].decode(errors="ignore"))[0]
    return {theme["name"]: theme for theme in themes}


def write_settings(job, size):
    themes = built_in_themes()
    if job["theme"] not in themes:
        sys.exit(f"unknown theme {job['theme']}, choose from: " + ", ".join(themes))
    background = themes[job["theme"]]["canvas_background"]
    settings = json.loads(Path("/opt/settings.json").read_text())
    settings.update(onboarding_completed=True, autosave_enabled=False, theme=job["theme"], global_scale=job["scale"],
                    active_themes=[job["theme"], "dark" if job["theme"] == "light" else "light"],
                    window_size=[v + 2 * SHADOW for v in size], default_zoom=100.0,
                    audio_setup={"device_type": "ALSA", "audio_output_device_name": "Built-in Audio",
                                 "audio_input_device_name": ""})
    if not job["window"]:
        settings.update(show_minimap=0, overlays={"edit": 0, "lock": 256, "run": 0, "alt": 0})
    settings.update(job["settings"])
    Path(os.environ["HOME"], "Documents/plugdata/settings.json").write_text(json.dumps(settings))
    return tuple(bytes.fromhex(background[2:]))


def perform(step, scale, origin, xdotool):
    """One step of job["steps"]. origin is where patch coordinate (0, 0) is, in window coordinates."""
    name, _, rest = step.partition(" ")
    args = rest.split()
    if name == "wait":
        time.sleep(float(rest))
    elif name in ("key", "keydown", "keyup"):
        xdotool(name, *args)
    elif name == "type":
        xdotool("type", "--delay", "50", rest)
    else:
        x0, y0 = origin if args[0] == "patch" else (0, 0)
        values = [float(v) for v in args[args[0] == "patch":]]
        points = [(str(round((x0 + x + SHADOW) * scale)), str(round((y0 + y + SHADOW) * scale)))
                  for x, y in zip(values[::2], values[1::2])]
        xdotool("mousemove", *points[0])
        time.sleep(0.2)
        if name == "drag":
            xdotool("mousedown", "1")
            for fraction in (0.1, 0.5, 1):
                xdotool("mousemove", *(str(round(int(a) + (int(b) - int(a)) * fraction)) for a, b in zip(*points)))
                time.sleep(0.1)
            xdotool("mouseup", "1")
        elif name != "move":
            button = {"click": ["1"], "rightclick": ["3"], "doubleclick": ["--repeat", "2", "--delay", "100", "1"]}
            xdotool("click", *button[name])


def run_plugdata(patch, job, size, origin=(0, 0)):
    """Opens the patch in a new plugdata on a new display. Returns screenshots of run mode and of the wanted mode."""
    from PIL import ImageChops, ImageGrab

    screen = "x".join(str(round((v + 2 * SHADOW) * job["scale"])) for v in size) + "x24"
    edge = round(SHADOW * job["scale"])
    window = (edge, edge, edge + round(size[0] * job["scale"]), edge + round(size[1] * job["scale"]))
    read, write = os.pipe()
    xvfb = subprocess.Popen(["Xvfb", "-displayfd", str(write), "-screen", "0", screen, "-nolisten", "tcp"],
                            pass_fds=[write], stderr=subprocess.DEVNULL)
    os.close(write)
    app = compositor = None
    try:
        with os.fdopen(read) as pipe:
            display = ":" + pipe.readline().strip()
        # softpipe takes seconds to draw a frame, so that clicks and keys arrive before plugdata is ready for them
        env = {**os.environ, "DISPLAY": display, "GALLIUM_DRIVER": "llvmpipe"}
        if not job["audio"]:
            env["ALSA_CONFIG_PATH"] = "/dev/null"  # ALSA finds no devices
        # without a compositor, plugdata draws rectangular popups without shadows
        compositor = subprocess.Popen(["xcompmgr"], env=env, stderr=subprocess.DEVNULL)
        time.sleep(0.5)
        audio_starts.clear()
        app = subprocess.Popen(["taskset", "-c", str(plugdata_cpu), "/opt/plugdata/Standalone/plugdata", str(patch)], env=env,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def xdotool(*args):
            return subprocess.run(["xdotool", *args], env=env, capture_output=True, text=True).stdout.split()

        def screenshot():
            return ImageGrab.grab(xdisplay=display).crop(window).convert("RGB")

        def watched(image):
            """Without the toolbar (live CPU meter) and status bar (hover effects)."""
            bar = round(40 * job["scale"])
            return image.crop((0, bar, image.width, image.height - bar))

        def mode_button(image):
            """The bottom of the window, where only the name of the mode changes: some patches look the same in edit mode."""
            return image.crop((0, image.height - round(30 * job["scale"]), image.width, image.height))

        seen = []  # the pictures so far: a blinking text cursor shows nothing new

        def grab(run_time, unlike=None, timeout=60, settle=2):
            """Returns the window once it has settled, and whether its watched part stood still. Until something new shows, settling takes `settle` seconds."""
            deadline, limit, appeared, first = time.time() + timeout, run_time + settle + 3, None, None
            clock = changed = moved = 0
            last, resend = time.time(), 10
            while True:
                time.sleep(0.4)
                # Stands still while the machine is too busy to poll: plugdata doesn't get to draw then either
                clock, last = clock + min(time.time() - last, 0.6), time.time()
                if app.poll() is not None:
                    sys.exit(f"plugdata exited with code {app.returncode}")
                image = screenshot()
                content = watched(image)
                drawn = content.getcolors(8) is None
                if drawn and unlike:
                    drawn = any(ImageChops.difference(part(image), part(unlike)).getbbox() for part in (watched, mode_button))
                    if not drawn and clock > resend:  # plugdata sometimes ignores the key
                        xdotool("key", "ctrl+e")
                        resend += 10
                picture = hash(content.tobytes())
                if seen[-1:] != [picture]:
                    moved = clock
                if not drawn or picture not in seen:
                    changed, settle = clock, 2
                seen.append(picture)
                if drawn:
                    appeared = appeared or time.time()
                if drawn and (audio_starts or not job["audio"]):  # Pd's clock only runs once audio does
                    first = clock if first is None else first
                    # Wait for the screen to settle, but not forever: animated patches never do
                    if time.time() - max([appeared, *audio_starts]) >= run_time and (clock - changed >= settle or clock - first >= limit):
                        return image, clock - moved >= settle
                if time.time() > deadline:
                    sys.exit("couldn't switch to edit mode" if unlike else "plugdata didn't draw or didn't start audio")

        xdotool("mousemove", "100000", "100000")
        image, still = grab(job["wait"])
        final = image
        if job["edit"]:
            # Patches open in run mode. A click on empty canvas gives the window keyboard focus
            xdotool("mousemove", str(round((SHADOW + 5) * job["scale"])), str(round((SHADOW + size[1] - 50) * job["scale"])), "click", "1")
            xdotool("mousemove", "100000", "100000")
            xdotool("key", "ctrl+e")
            final, still = grab(0, unlike=image)
        if job["steps"]:
            for step in job["steps"]:
                seen.append(hash(watched(screenshot()).tobytes()))
                perform(step, job["scale"], origin, xdotool)
                if step.split()[0] not in ("wait", "keydown", "keyup"):
                    grab(0, settle=6)  # a panel gets 6 s to show, as that can take seconds. The next step must not arrive earlier
            if not job["steps"][-1].startswith("move "):
                xdotool("mousemove", "100000", "100000")
            final, still = grab(job["wait"])
        if not still:  # a text cursor blinks: of the frames over a few cycles, always take the same one
            frames, bar = [final], round(40 * job["scale"])
            for _ in range(8):
                time.sleep(0.25)
                frames.append(screenshot())
            final = min(frames, key=lambda frame: frame.crop((0, bar, frame.width, frame.height)).tobytes())
        return (image if job["edit"] else final), final
    finally:
        for process in (app, compositor, xvfb):
            if process:
                process.kill()
                process.wait()


def find_canvas(scale, size, tmp):
    """Where the patch canvas is on screen: a huge magenta [cnv] at (1, 1) fills all of it."""
    from PIL import Image, ImageChops

    patch = tmp / "calibrate.pd"
    patch.write_text("#N canvas 0 0 450 300 12;\n"
                     "#X obj 1 1 cnv 15 4000 4000 empty empty empty 20 12 0 14 #ff00ff #404040 0;\n")
    job = {**DEFAULTS, "scale": scale}
    write_settings(job, size)
    image = run_plugdata(patch, job, size)[0]
    difference = ImageChops.difference(image, Image.new("RGB", image.size, (255, 0, 255))).convert("L")
    box = difference.point(lambda p: 255 if p == 0 else 0).getbbox() or sys.exit("couldn't find the patch canvas")
    scrollbar = round(12 * scale)
    return box[0], box[1], box[2] - scrollbar, box[3] - scrollbar


def draw_grid(image, scale, left, top):
    """Lines every 50 patch units, where (left, top) is the patch coordinate of the image's corner."""
    from PIL import ImageDraw, ImageFont

    draw, font, step = ImageDraw.Draw(image, "RGBA"), ImageFont.load_default(10 * scale), 50
    for vertical, start, length in ((True, left, image.width), (False, top, image.height)):
        value = int(start // step + 1) * step
        while (p := (value - start) * scale) < length:
            line = (p, 0, p, image.height) if vertical else (0, p, image.width, p)
            draw.line(line, fill=(255, 0, 128, 110))
            draw.text((p + 2, 2) if vertical else (2, p + 2), str(value), fill=(200, 0, 100, 255), font=font)
            value += step


def inter(size):
    """plugdata's interface font in semibold, which is in its resource file."""
    from PIL import ImageFont

    data = Path("/opt/plugdata/Standalone/plugdata-resources.bin").read_bytes()
    for match in re.finditer(rb"\0\x01\0\0.{8}[A-Z]", data, re.S):  # the start of a TrueType font
        try:
            font = ImageFont.truetype(io.BytesIO(data[match.start():]), size)
        except OSError:
            continue
        if font.getname()[0].startswith("Inter"):
            font.set_variation_by_axes([14, 600])  # optical size, weight
            return font
    sys.exit("couldn't find the Inter font in plugdata's resources")


def draw_labels(image, labels, theme, density, zoom, left, top):
    """Labels like plugdata's tooltips, and round markers. (left, top) is the coordinate of the image's corner, zoom its pixels per unit."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    colour, d = lambda key: tuple(bytes.fromhex(theme[key][2:])), density
    font = inter(12.5 * d) if labels else None
    for label in labels:
        m = re.fullmatch(r"(\S+) (\S+)(?: at (\S+) (\S+))? (.+)", label) or sys.exit(f"can't read the label: {label}")
        tx, ty = (float(m[1]) - left) * zoom, (float(m[2]) - top) * zoom
        cx, cy = ((float(m[3]) - left) * zoom, (float(m[4]) - top) * zoom) if m[3] else (tx, ty)
        text, h = m[5], 22 * d
        marker = len(text) < 3
        w = h if marker else round(font.getlength(text)) + 16 * d
        x, y, pad = round(cx - w / 2), round(cy - h / 2), 20 * d
        x0, y0 = int(min(x, tx)) - pad, int(min(y, ty)) - pad
        size = int(max(x + w, tx)) + pad - x0, int(max(y + h, ty)) + pad - y0
        # drawn 4 times too large, for smooth edges
        art = Image.new("RGBA", (size[0] * 4, size[1] * 4))
        draw, p = ImageDraw.Draw(art), lambda *v: tuple((c - (x0, y0)[i % 2]) * 4 for i, c in enumerate(v))
        accent = colour("toolbar_active")
        if m[3]:
            draw.line(p(cx, cy, tx, ty), fill=accent, width=6 * d)
            draw.ellipse(p(tx - 3.5 * d, ty - 3.5 * d, tx + 3.5 * d, ty + 3.5 * d), fill=accent, outline="white", width=5 * d)
        if marker:
            draw.ellipse(p(x, y, x + w, y + h), fill=accent, outline="white", width=6 * d)
        else:
            box = p(x, y, x + w, y + h)
            draw.rounded_rectangle(box, 24 * d, fill=colour("popup_background"), outline=colour("outline_colour"), width=4 * d)
        art = art.resize(size, Image.LANCZOS)
        shadow, layer = Image.new("RGBA", size), Image.new("RGBA", image.size)
        blurred = art.getchannel("A").filter(ImageFilter.GaussianBlur(3 * d)).point(lambda v: round(v * 0.28))
        shadow.putalpha(ImageChops.offset(blurred, 0, round(1.5 * d)))
        layer.paste(Image.alpha_composite(shadow, art), (x0, y0))
        image.alpha_composite(layer)
        fill = "white" if marker else colour("popup_text")
        ImageDraw.Draw(image).text((x + w / 2, y + h / 2), text, font=font, anchor="mm", fill=fill)


def rounded(size, radius, inset=0):
    """An antialiased mask of a rounded rectangle, filling an image of this size apart from the inset."""
    from PIL import Image, ImageDraw

    mask = Image.new("L", (size[0] * 4, size[1] * 4))
    box = (inset * 4, inset * 4, mask.width - inset * 4 - 1, mask.height - inset * 4 - 1)
    ImageDraw.Draw(mask).rounded_rectangle(box, (radius - inset) * 4, fill=255)
    return mask.resize(size, Image.LANCZOS)


def add_frame(image, frame, scale, theme):
    """Rounds the corners, and draws the border of the reference page's object view, or a window shadow."""
    from PIL import Image, ImageChops, ImageFilter

    image = image.crop((0, 0, image.width // 2 * 2, image.height // 2 * 2))  # so that 1x is exactly half
    corners = rounded(image.size, round(12 * scale))
    if frame == "border":
        ring = ImageChops.subtract(corners, rounded(image.size, round(12 * scale), round(scale)))
        image.paste(tuple(bytes.fromhex(theme["toolbar_outline_colour"][2:])), mask=ring)
    image.putalpha(corners)
    if frame != "shadow":
        return image

    pad = round(SHADOW_PAD * scale)
    size = (image.width + 2 * pad, image.height + 2 * pad)
    alpha = Image.new("L", size)
    for offset, blur, opacity in ((6, 8, 0.25), (0, 0.75, 0.2)):  # drop shadow and a faint outline
        layer = Image.new("L", size)
        layer.paste(corners, (pad, pad + round(offset * scale)))
        layer = layer.filter(ImageFilter.GaussianBlur(blur * scale)).point(lambda p: round(p * opacity))
        alpha = ImageChops.screen(alpha, layer)
    framed = Image.new("RGBA", size)
    framed.putalpha(alpha)
    framed.alpha_composite(image, (pad, pad))
    return framed


def unchanged(image, path, noisy):
    """Whether the file at path already shows this image, apart from faint rendering noise and the noisy boxes."""
    from PIL import Image, ImageChops

    if not Path(path).is_file():
        return False
    old = Image.open(path)
    if (old.mode, old.size) != (image.mode, image.size):
        return False
    difference = ImageChops.difference(old, image)
    for box in noisy:
        difference.paste(0, box)
    return sum(functools.reduce(ImageChops.lighter, difference.split()).histogram()[6:]) <= 8


def capture(job, tmp):
    from PIL import Image, ImageChops

    scale = job["scale"]
    size = [int(v) for v in job["size"].split("x")]
    folder = Path(tempfile.mkdtemp(dir=tmp))
    patch, (dx, dy) = prepare_patch(job, folder)

    origin = (0, 0)
    if job["canvas"]:
        left, top = job["canvas"][:2]
        origin = left / scale + dx - 1, top / scale + dy - 1

    background = measured = write_settings(job, size)
    toolchain = Path(os.environ["HOME"], "Documents/plugdata/Toolchain")
    if job["toolchain"]:
        toolchain.mkdir()
        (toolchain / "VERSION").write_text("999.0.0")
    library = Path(os.environ["HOME"], "Documents/plugdata/Patches")
    for entry in job["library"]:  # the Library shows one patch per folder
        path, _, heading = entry.partition("#")
        name = heading or Path(path).stem
        (library / name).mkdir()
        (library / name / f"{name}.pd").write_text(markdown_patch(Path(path), heading) if heading else Path(path).read_text())
    try:
        plain, image = run_plugdata(patch, job, size, origin)
        theme = built_in_themes()[job["theme"]]
        if not job["window"] and not job["area"] and theme["object_outline_colour"] == theme["canvas_background"]:
            # Outlines can't be seen in fangs: the light theme shows where the patch ends
            light = {**job, "theme": "light", "edit": False, "steps": []}
            measured = write_settings(light, size)
            plain = run_plugdata(patch, light, size)[0]
    finally:
        shutil.rmtree(toolchain, ignore_errors=True)
        for folder in library.iterdir():
            shutil.rmtree(folder)

    x, y, w, h = job["ignore"] or (0, 0, 0, 0)
    noisy = [(x, y, x + w, y + h)]
    if not job["window"]:
        view = job["canvas"]
        plain, image = plain.crop(view), image.crop(view)
        pixel = lambda x, y: (round((x + dx - 1) * scale), round((y + dy - 1) * scale))
        if job["area"]:
            x, y, w, h = job["area"]
            box = (*pixel(x, y), *pixel(x + w, y + h))
            if box[2] > image.width or box[3] > image.height:
                sys.exit("the area doesn't fit in the window, use a bigger --size")
        else:
            difference = ImageChops.difference(plain, Image.new("RGB", plain.size, measured))
            bounds = difference.point(lambda p: 255 if p > 3 else 0).getbbox() or sys.exit("nothing to see in this patch")
            if bounds[2] >= image.width or bounds[3] >= image.height:
                print("warning: the patch is cut off, use a bigger --size", file=sys.stderr)
            m = round(job["margin"] * scale)
            box = (max(bounds[0] - m, 0), max(bounds[1] - m, 0), bounds[2] + m, bounds[3] + m)
        cropped = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), background)  # the margin may reach past the view
        cropped.paste(image, (-box[0], -box[1]))
        image = cropped
        left, top = box[0] / scale + 1 - dx, box[1] / scale + 1 - dy
        if job["grid"]:
            draw_grid(image, scale, left, top)
    else:
        left, top = 0, 0
        if job["crop"]:
            left, top, w, h = job["crop"]
            image = image.crop(tuple(round(v * scale) for v in (left, top, left + w, top + h)))
        if job["grid"]:
            draw_grid(image, scale, left, top)
        w, h = size
        boxes = [(w - 390, 0, w - 340, 40)]  # CPU meter
        boxes += [(x, y, x + 12, y + 12) for x in (0, w - 12) for y in (0, h - 12)]
        noisy += [tuple(round((v - (left, top)[i % 2]) * scale) for i, v in enumerate(box)) for box in boxes]

    frame = job["frame"] or ("border" if not job["window"] else "none" if job["crop"] else "shadow")
    theme = built_in_themes()[job["theme"]]
    image = add_frame(image.convert("RGBA"), frame, scale, theme)
    if frame == "shadow":
        pad = round(SHADOW_PAD * scale)
        noisy = [tuple(v + pad for v in box) for box in noisy]
        left, top = left - SHADOW_PAD, top - SHADOW_PAD
    small = image.resize((image.width // 2, image.height // 2), Image.LANCZOS)
    for picture, density in ((image, 2), (small, 1)):  # separately, so that the text is sharp in both
        draw_labels(picture, job["labels"], theme, density, scale * density / 2, left, top)
    out = Path(job["out"])
    retina = out.with_stem(out.stem + "@2x")
    same = out.is_file() and unchanged(image, retina, noisy)
    if not same:
        for picture, path in ((image, retina), (small, out)):
            picture.save(path, lossless=True, exact=True, method=6)
    print(f"{job['out']}  {image.width}x{image.height}" + ("  unchanged" if same else ""))


def audio_clock(tmp):
    """A silent sound card that plays into a pipe, drained in real time, so that DSP, metros and delays run."""
    fifo = tmp / "audio"
    os.mkfifo(fifo)
    Path(os.environ["HOME"], ".asoundrc").write_text(
        f'pcm.clock {{\n type file\n slave.pcm "null"\n file "{fifo}"\n format "raw"\n'
        ' hint {\n show on\n description "Built-in Audio"\n }\n}\n')

    def drain():
        due = 0
        with contextlib.suppress(FileNotFoundError):  # the pipe is removed once the shot is done
            while True:
                with open(fifo, "rb", buffering=0) as pipe:
                    while data := pipe.read(4096):
                        if not audio_starts:
                            audio_starts.append(time.time())
                        due = max(due, time.time() - 0.1) + len(data) / (44100 * 8)
                        time.sleep(max(0, due - time.time()))

    threading.Thread(target=drain, daemon=True).start()


def container(job):
    # plugdata gets a CPU to itself. Sharing one, its threads start in a different order every time, and the edges of its text change with that
    global plugdata_cpu
    plugdata_cpu, *others = sorted(os.sched_getaffinity(0))
    os.sched_setaffinity(0, others or [plugdata_cpu])
    with tempfile.TemporaryDirectory() as tmp:
        audio_clock(Path(tmp))
        if "out" not in job:
            size = [int(v) for v in job["size"].split("x")]
            return print(json.dumps(find_canvas(job["scale"], size, Path(tmp))))
        try:
            capture(job, Path(tmp))
        except (Exception, SystemExit) as error:
            sys.exit(f"{job['out']}: {error}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--in-container"]:
        container(json.loads(sys.argv[2]))
    else:
        host()
