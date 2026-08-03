# How to run Star Breaker in VS Code

Takes about two minutes the first time.

---

## Step 1 — Install Python

If you don't already have it, get it from [python.org/downloads](https://www.python.org/downloads/).

**On Windows, tick "Add Python to PATH" on the first screen of the installer.**
Almost every "python is not recognised" problem comes from missing that box.

Check it worked by opening any terminal and typing:

```bash
python --version
```

You should see something like `Python 3.12.1`. On macOS and Linux, use
`python3` everywhere instead of `python`.

---

## Step 2 — Open the project in VS Code

1. Unzip `star_breaker.zip`.
2. In VS Code: **File → Open Folder…** and choose the `star_breaker` folder
   (the one containing `main.py`, not the folder above it).

You should see this in the sidebar:

```
star_breaker/
├── main.py          ← the file you run
├── sprites.py
├── settings.py
├── README.md
├── tools/
└── assets/
```

If you're asked to install the **Python extension** for VS Code, say yes — it
gives you the Run button.

---

## Step 3 — Install Pygame

Open the built-in terminal with **Ctrl + `** (backtick, the key above Tab), or
**Terminal → New Terminal**. Then type:

```bash
pip install pygame
```

Wait for it to finish. You only ever do this once per computer.

---

## Step 4 — Run the game

Either press the **▶ Run** button in the top-right of VS Code while `main.py`
is open, or type in the terminal:

```bash
python main.py
```

A window opens with the title screen. Press **Space** to start.

| Action | Key |
| --- | --- |
| Move | Left / Right arrows (or `A` / `D`) |
| Shoot | `Space` (hold it down) |
| Start / restart | `Space` |
| Quit | `Esc` |

---

## If something goes wrong

**`python is not recognised` / `command not found`**
Try `python3 main.py` or `py main.py`. If none work, Python isn't on your PATH —
reinstall it and tick "Add Python to PATH".

**`ModuleNotFoundError: No module named 'pygame'`**
Pygame went into a different Python than the one VS Code is using. Fix it by
installing into the exact interpreter VS Code runs:

```bash
python -m pip install pygame
```

If it still happens, press **Ctrl + Shift + P**, type *Python: Select
Interpreter*, and pick your main Python 3 installation, then try again.

**`FileNotFoundError` mentioning `assets`**
You opened the wrong folder, or you're running from the wrong place. In the
terminal, `cd` into the folder that contains `main.py` and run it from there:

```bash
cd star_breaker
python main.py
```

**The window opens and closes instantly**
That means the program crashed. Run it from the terminal rather than the Run
button so the error message stays visible, and read the last line.

**No sound**
Harmless — the game checks for a sound card and plays silently if there isn't
one. Everything else works normally.

---

## Optional: record a backup video

Useful insurance for a presentation. This runs the game with a bot instead of a
keyboard and saves `demo.mp4` next to `main.py`:

```bash
pip install opencv-python
python tools/record_demo.py 30
```

The number is how many seconds to record. Keep the video on your laptop so you
have something to show if the live demo misbehaves on the day.

---

## Optional: rebuild the artwork

All images and sounds are already included, so you never need this. If you want
to prove they're generated rather than downloaded:

```bash
python tools/make_assets.py
```

It redraws every sprite and re-synthesises every sound effect from code.
