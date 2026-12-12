# ROUGHLITE

> A *rough*, zero-dependency terminal roguelite inspired by **Candy Box 2**, built from scratch in pure **Python 3.14**.

![Python](https://img.shields.io/badge/Python-3.14+-blue?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)

## Overview

**Roughlite** is an ASCII dungeon-crawling roguelite featuring mouse-driven UI, procedural tree-based cave generation, a dynamic tunnel minimap, and persistent meta-progression. Every system—from the layout engine and reactive signals to WinAPI mouse input—is written from scratch using only the Python standard library.

## Key Technical Features

* **Custom Terminal UI Engine (`lib/ui.py`):**
  * Responsive layout system powered by `UDim`, `UDim2`, and `AnchorPoint`.
  * True-color RGB rendering via ANSI escape codes with double-buffered frame output (flicker-free).
  * Z-index sorting, rounded Unicode borders (`╭─╮`), and ASCII sprite transparency.
* **Reactive State & Signals (`lib/react.py`, `lib/event.py`):**
  * Strongly typed variadic generic events (`Event[*T]`) and reactive `Source[T]` primitives.
  * Custom `Property[T]` descriptors enabling automatic UI re-renders and data binding without boilerplate.
* **Native WinAPI Input (`services/input_service.py`):**
  * Direct console input polling via `ctypes` (`ReadConsoleInputW`) for lag-free mouse hover, clicks, and keyboard handling without external libraries.
* **Procedural Cave & Meta-Progression (`app/`):**
  * Tree-based cave exploration with distance-scaled encounters (monsters, treasure chests, cave-ins, and dead ends).
  * 5×5 tunnel radar minimap with fog-of-war scouting via the Traveler's Lantern.
  * Persistent shop upgrades (Lantern, hyperbolic armor reduction, Max HP) with XOR + Base64 encrypted auto-saves (`save.dat`).

## Project Structure

```text
roughlite/
├── app/
│   ├── main.py          # Entry point & main game loop
│   ├── menu.py          # Title screen
│   ├── hub_menu.py      # Wanderer's Base (hub)
│   ├── cave_scene.py    # Dungeon exploration & minimap UI
│   ├── dungeon.py       # Tree-based procedural cave generator
│   ├── shop_menu.py     # Persistent upgrade shop
│   └── player.py        # Reactive player state & encrypted save system
├── lib/
│   ├── ui.py            # Console UI framework & screen buffer
│   ├── react.py         # Reactive Source & Effect implementation
│   ├── event.py         # Generic event/signal system
│   └── vector.py        # 2D vector math
├── services/
│   └── input_service.py # WinAPI mouse & keyboard listener
└── run.bat              # Quick launch script
```

## How to Run

1. Make sure you have **Python 3.14+** installed on Windows.
2. Run via the launcher script or directly from the project root in **Windows Terminal** / `cmd`:

```bash
py -m app.main
```

*(Note: Run in a standalone terminal window rather than an IDE's built-in console for full mouse support.)*