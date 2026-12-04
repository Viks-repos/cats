# Desktop Cat

A transparent, always-on-top Windows/macOS desktop pet built with Python, PySide6 and OpenCV.

## Included behaviours

- Walk, run, jump, meow and tail-wag sprite animations (8 frames each).
- Eight selectable MP4-based animations in the cat's right-click menu.
- Transparent window, drag interaction, cursor-follow behaviour and system-tray pause/quit controls.
- Separate GitHub Actions builds for Windows and macOS.

## Project layout

```text
cat_prj/
├── desktop_cat.py
├── requirements.txt
├── .github/workflows/build.yml
└── assets/
    ├── animations/   # walk, jump, tail-wag and meow PNG frames
    ├── videos/       # the 8 supplied MP4 clips
    ├── idle.png
    ├── blink.png
    ├── belly_up.png
    ├── laptop.png
    ├── window_watch.png
    ├── suitcase.png
    └── cat_animated_atlas*.png
```

The blank pose assets previously identified were intentionally excluded: `box_peek.png`, `cat_bed.png`, `cool_cat.png`, `eat.png`, `nap_on_books.png`, `play_ball.png`, `sleep.png`, `under_blanket.png`, `watch_butterfly.png`, and `yawn.png`.

## Run on Windows

Open PowerShell in the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe desktop_cat.py
```

If PowerShell blocks activation scripts, activation is optional. Use the `.venv\Scripts\python.exe` commands above, or set a user-level policy with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` if allowed by your organisation.

To activate the environment after installing dependencies:

```powershell
.\.venv\Scripts\Activate.ps1
python desktop_cat.py
```

## Run on macOS

Build and run the source on a Mac (PyInstaller does not cross-build a macOS app from Windows):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python desktop_cat.py
```

## Build locally with PyInstaller

Windows:

```powershell
python -m pip install pyinstaller
python -m PyInstaller --clean --noconfirm --windowed --collect-all cv2 --name DesktopCat --add-data "assets;assets" desktop_cat.py
```

macOS:

```bash
python -m pip install pyinstaller
python -m PyInstaller --clean --noconfirm --windowed --collect-all cv2 --name DesktopCat --add-data "assets:assets" desktop_cat.py
```

## Build for both operating systems from GitHub

1. Push all project files, including the hidden `.github` folder, to a GitHub repository's `main` branch.
2. Open **Actions** and select **Build Desktop Cat**.
3. Click **Run workflow** (or push a commit to trigger a build).
4. Download the `DesktopCat-Windows` or `DesktopCat-macOS` artifact from the run Summary page.

The macOS artifact is unsigned and not notarized. macOS may warn before opening it. The generated `.app` must be tested on a Mac.

## Video transparency notes

The supplied MP4 clips have light backgrounds rather than alpha channels. OpenCV converts them to transparent frames at application startup by removing the light, edge-connected background. This can leave minor edge halos where the source background and the cat's cream fur meet. The MP4 animations are optional at runtime: if a clip is absent or OpenCV cannot decode it, the app still starts and the PNG sprite animations remain available.

## Controls

- Left-click the cat: play the meow animation; drag while holding the left button to reposition.
- Right-click: open the action menu, including the eight extra video animations.
- The cursor may attract the cat when nearby.
- System-tray menu: pause/resume or quit.
