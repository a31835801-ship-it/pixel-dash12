# Metro City 3D — Ursina Edition

This repository now contains two versions:

- **Browser demo:** [Play on GitHub Pages](https://a31835801-ship-it.github.io/pixel-dash12/)
- **Native 3D prototype:** `ursina_game/main.py` — Python + Ursina (Panda3D renderer)

## Run the real 3D version on Windows

1. Install Python 3.12 or newer.
2. Open Command Prompt in the `ursina_game` folder.
3. Install the libraries:

```bash
python -m pip install -r requirements.txt
```

4. Start the game:

```bash
python main.py
```

Controls: W / Up = accelerate, S / Down / Space = brake, A / D or arrows = steer, Shift = boost.

The game creates its small surface texture images locally on first run. It does not download third-party game assets.

## Important

GitHub Pages cannot execute a native Python/Ursina application. The Pages link remains the browser version; this Ursina project runs as a Windows desktop game. The official Ursina build tool can package a Windows app later.
