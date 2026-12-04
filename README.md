# Desktop Cat (Windows) — Animated build

This updated build uses the supplied cat artwork plus **32 transparent animation frames**:

- Walk: 8-frame looping cycle (12 FPS)
- Jump: 8-frame one-shot take-off / airborne / landing sequence (12 FPS)
- Tail wag: 8 frames played forward and backward for a smooth loop (8 FPS)
- Meow: 8-frame one-shot expression cycle (10 FPS)

The original static poses are retained for sleeping, play, stretching and other idle behaviours.

## Run on Windows

1. Extract this ZIP to a folder, for example `D:\cat_prj`.
2. Open PowerShell in that folder.
3. Create a virtual environment if you do not already have one:

   ```powershell
   py -m venv .venv
   ```

4. Activate it. If PowerShell blocks activation scripts, run this once for your Windows user account:

   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
   ```

   Then activate:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

5. Install and launch:

   ```powershell
   python -m pip install -r requirements.txt
   python desktop_cat.py
   ```

## Controls

- Left-click the cat: it meows.
- Drag with the left mouse button: reposition the cat.
- Right-click: open the menu for Walk, Run, Jump, Meow, Tail Wag, Play, Sleep, Follow Cursor, Pause and Quit.
- The cat may occasionally approach a nearby cursor; this is deliberately throttled to avoid constant distraction.

## Sprite assets

- `assets/cat_animated_atlas.png`: clean 8-column × 4-row transparent atlas (224 × 224 pixels per frame).
- `assets/animations/`: the 32 individual transparent PNG frames used by the app.
- `assets/cat_animated_atlas_reference.png`: the generated reference sheet.

## Notes

The walk cycle is a generated 8-frame sequence. Run uses the same cycle at a higher playback rate; it does not have a separately authored run cycle. The jump, tail-wag and meow sequences are distinct. The generated character frames are close to, but not pixel-identical with, the original illustrations. The app remains a normal Windows process and cannot guarantee to stay above every exclusive-fullscreen or elevated window.


## Build Windows and macOS versions from GitHub (no Mac required)

This repository includes `.github/workflows/build.yml`. GitHub Actions builds the Windows and macOS packages on hosted machines, so you can trigger both builds from your Windows PC.

1. Create a new GitHub repository (for example, `desktop-cat`).
2. Extract this project ZIP and upload **all files and folders**, including the hidden `.github` folder, to the repository. The repository root must contain `desktop_cat.py`, `requirements.txt`, `assets/`, and `.github/`.
3. Commit the files to the `main` branch.
4. Open the repository on GitHub and select **Actions**.
5. Select **Build Desktop Cat**, then choose **Run workflow**. You can also trigger it automatically by pushing a commit to `main` or `master`.
6. When the run completes, open the run and download the artifacts at the bottom: `DesktopCat-Windows` and `DesktopCat-macOS`.

The Windows artifact contains the `DesktopCat.exe` application folder. The macOS artifact contains `DesktopCat.app`. The macOS build is compiled for the architecture of the GitHub macOS runner; it is not code-signed or notarized, so macOS may show a security warning when another person opens it. Distribution outside your own Mac may require signing and notarization.

**Important:** GitHub Actions builds the app, but it does not test the GUI on your computer. Download the macOS artifact on the Mac that will run it and test it there.
