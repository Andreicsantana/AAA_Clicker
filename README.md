<div align="center">

# AAA Clicker

**A lightweight Windows autoclicker with a graphical interface for mouse clicks and custom keyboard sequences.**

![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Builder](https://img.shields.io/badge/Packaged%20with-PyInstaller%20%26%20Inno%20Setup-4B8BBE?style=for-the-badge)

[**Download Latest Installer (`AAA_Clicker_Setup.exe`)**](https://github.com/Andreicsantana/AAA_Clicker/releases/latest/download/AAA_Clicker_Setup.exe)

</div>

> [!WARNING]
> Using an autoclicker in online games may violate the platform's Terms of Service and result in an account ban. Use at your own risk, and avoid using it in competitive modes or games with anti-cheat systems.

---

## Table of Contents

- [Features](#features)
- [Download & Installation](#download--installation)
- [How to Use](#how-to-use)
- [Saved Configuration](#saved-configuration)
- [Running from Source](#running-from-source)
- [Building the Executable (.exe)](#building-the-executable-exe)
- [Building the Installer (Setup.exe)](#building-the-installer-setupexe)
- [Troubleshooting](#troubleshooting)

---

## Features

| Feature | Description |
|---|---|
| **Mouse Mode** | Simulates single or double clicks on the left, right, or middle mouse button |
| **Keyboard Sequence Mode** | Presses a custom sequence of keys in a loop (letters, numbers, space, function keys, etc.) |
| **Flexible Intervals** | Configure delays in hours, minutes, seconds, and milliseconds (e.g., `50 ms` ≈ 20 CPS) |
| **Repeat Limit** | Run indefinitely or stop automatically after a fixed number of repetitions |
| **Custom Hotkey** | Start/stop shortcut (default `Shift + F6`), customizable to any key combination |
| **Emergency Stop** | Pressing `ESC` always stops the routine immediately regardless of the configured hotkey |
| **Persistent Settings** | Preferences are automatically saved to `autoclicker_config.json` on exit |

---

## Download & Installation

### Option 1 — Installer (Recommended)

1. Download [**`AAA_Clicker_Setup.exe`**](https://github.com/Andreicsantana/AAA_Clicker/releases/latest/download/AAA_Clicker_Setup.exe).
2. Double-click the installer to run it.
3. Windows SmartScreen may show *"Windows protected your PC"* because the installer is not digitally signed. Click **More info** → **Run anyway**.
4. Follow the setup wizard (you can optionally create a Desktop shortcut).
5. Once installed, **AAA Clicker** appears in the Start Menu and can be uninstalled via Windows **Installed apps**.

### Option 2 — Standalone Executable (Portable)

1. Download `Autoclicker.exe` from the [Releases](https://github.com/Andreicsantana/AAA_Clicker/releases) page.
2. Place it in any folder and run it directly — no installation required.
3. An `autoclicker_config.json` file is created next to the `.exe` the first time you close the app.

---

## How to Use

1. **Choose a mode**:
   - **Mouse Click**: repeatedly clicks the selected mouse button.
   - **Keyboard Sequence**: presses keys in the order you define, repeating in a loop.
2. **Set the interval** between actions (`hours` / `minutes` / `seconds` / `ms`). For fast clicks, use only the **ms** field.
3. **Mouse mode**: pick the button (`Left`, `Right`, or `Middle`) and click type (`Single` or `Double`).
4. **Keyboard mode**: click **"+ Add key"** and press the physical key you want in that slot. Click an existing slot to rebind it, or click the **`x`** below a slot to remove it.
5. **Fixed repetitions** *(optional)*: check the box to stop automatically after *X* actions.
6. **Start/Stop hotkey**: defaults to `Shift + F6`. Click **"Change..."** and press any key combination to customize it.
7. Click **Start** (or press your hotkey) to begin. Press **`ESC`** at any time for an immediate emergency stop.

---

## Saved Configuration

All preferences (mode, interval, key sequence, hotkey, etc.) are automatically saved to `autoclicker_config.json` in the application directory whenever you close the window. Delete this file to reset everything to defaults.

---

## Running from Source

Requires **Python 3.10+**.

```bash
pip install pynput
python AAA_Clicker.py
```

---

## Building the Executable (.exe)

```powershell
pip install pynput pyinstaller
pyinstaller --onefile --noconsole --name Autoclicker AAA_Clicker.py
```

The compiled executable will be generated at `dist\Autoclicker.exe`.

> [!TIP]
> If `pyinstaller` is not recognized in PowerShell (common with Microsoft Store Python installations), run:
> ```powershell
> python -m PyInstaller --onefile --noconsole --name Autoclicker AAA_Clicker.py
> ```

---

## Building the Installer (Setup.exe)

The installer is built using [Inno Setup](https://jrsoftware.org/isdl.php) with the script at [`installer/setup.iss`](installer/setup.iss):

1. Install **Inno Setup**.
2. Build `dist\Autoclicker.exe` first (see above).
3. Open `installer/setup.iss` in Inno Setup (or right-click → **Compile**).
4. The installer will be output to `installer/Output/AAA_Clicker_Setup.exe`.

---

## Troubleshooting

<details>
<summary><strong>"pyinstaller is not recognized as a command"</strong></summary>

Microsoft Store Python installs scripts in a directory outside `PATH`. Use `python -m PyInstaller ...` instead, or add your Python `Scripts` folder to the Windows `PATH`.

</details>

<details>
<summary><strong>"Script file ... does not exist" when running PyInstaller</strong></summary>

You are not in the folder containing `AAA_Clicker.py`. Run `cd` into the repository root first, or pass the full path wrapped in quotes.

</details>

<details>
<summary><strong>Windows Defender / SmartScreen blocks the installer or .exe</strong></summary>

This is expected for unsigned executables. Click **More info** → **Run anyway**. To eliminate the warning for distribution, sign the binary with a code-signing certificate.

</details>

<details>
<summary><strong>A configured key does nothing inside a game</strong></summary>

Some games require a key to be **held down** for a duration to register continuous movement (e.g., `W`/`A`/`S`/`D`), whereas the autoclicker sends a quick press-and-release tap. Single-action keys (such as hotbar slots) work best. Games with anti-cheat may also block simulated inputs.

</details>

<details>
<summary><strong>Trying to rebind a key in the sequence doesn't change it</strong></summary>

Click directly on the key slot itself (not the `x` button). The slot will display `...` to indicate it is waiting for your new key press.

</details>
