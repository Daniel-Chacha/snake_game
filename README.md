# Snake Game (x86_64 Assembly)

A classic terminal-based Snake game written in pure x86_64 Linux assembly
(NASM syntax) using **only direct syscalls** — no libc, no external libraries.

---

## Requirements

| Tool   | Purpose                          | Install (Debian/Ubuntu/Kali) |
| ------ | -------------------------------- | ---------------------------- |
| `nasm` | Assembler                        | `sudo apt install nasm`      |
| `ld`   | Linker (part of binutils)        | `sudo apt install binutils`  |
| `make` | Build automation (optional)      | `sudo apt install make`      |

- **Platform:** Linux x86_64 only (uses Linux syscall ABI).
- **Terminal:** Any ANSI-capable terminal (xterm, gnome-terminal, konsole,
  alacritty, kitty, the Linux console, etc.). Your window should be at least
  **42 columns × 25 rows**.

---

## Building

From the project directory:

```bash
make
```

This produces a single static ELF binary named `snake` (~13 KB).

Equivalent manual build:

```bash
nasm -f elf64 snake.asm -o snake.o
ld snake.o -o snake
```

To remove build artifacts:

```bash
make clean
```

---

## Running

```bash
./snake
```

Or as a one-shot build-and-launch:

```bash
make run
```

When you start the game you should see:

```
Score: 0
+----------------------------------------+
|                                        |
|                                        |
|                                        |
|                  ooooo@      *         |
|                                        |
|                                        |
|                                        |
|                                        |
|                                        |
+----------------------------------------+
  W/A/S/D or arrow keys to move | Q to quit
```

(The board is 40 columns wide × 20 rows tall; only a slice is shown above.)

---

## How to Play

### The board

| Symbol | Meaning            |
| :----: | ------------------ |
|  `@`   | Snake head         |
|  `o`   | Snake body segment |
|  `*`   | Food               |
|  `\|`  | Vertical wall      |
|  `-`   | Horizontal wall    |

### Controls

|  Key            | Action       |
| --------------- | ------------ |
| `W` / `↑`       | Move up      |
| `S` / `↓`       | Move down    |
| `A` / `←`       | Move left    |
| `D` / `→`       | Move right   |
| `Q`             | Quit         |

> Keys are case-sensitive: use **lowercase** `w a s d`. (Uppercase letters are
> reserved internally so that arrow-key escape sequences don't get
> misinterpreted.)

### Rules

1. The snake moves continuously in its current direction — one cell every
   **120 ms**.
2. You **cannot reverse** directly into yourself. For example, while moving
   right, pressing left has no effect. Turn through a perpendicular direction
   instead.
3. Eat the `*` food to **grow by one segment** and earn **+1 score**. A new
   piece of food spawns on a random empty cell.
4. The game ends when the head hits:
   - a wall (the `+ - |` border), or
   - any part of the snake's own body.
5. When the game ends, the terminal is restored to normal and your final
   score is printed.

### Tips

- Plan turns one step ahead — at 120 ms per tick you have a beat to react,
  not a full second.
- As the snake grows, leave yourself escape routes. Hugging the walls is
  efficient but unforgiving.
- Buffered input is fine: the game reads up to 32 bytes per frame, so a quick
  double-tap like `D` then `S` (right, then down) is registered as a
  two-step turn at the next tick boundary.

---

## Troubleshooting

**Nothing happens / terminal looks frozen.**
The game uses non-blocking input and a 120 ms tick — if your terminal is very
small the board may scroll. Resize to at least 42 × 25 and re-run.

**The cursor stays hidden after a crash.**
The game hides the cursor and switches the terminal to raw mode at startup,
and restores both on a clean exit. If it crashed or was killed with `SIGKILL`,
restore your terminal manually:

```bash
stty sane
printf '\e[?25h'
```

**Arrow keys printed letters instead of steering.**
Make sure your terminal sends standard ANSI escape sequences (most do). Fall
back to `W A S D` if needed.

**`nasm: command not found`.**
Install NASM (see *Requirements* above).

**Permission denied on `./snake`.**
Run `chmod +x snake`, or re-build with `make`.

---

## File Layout

```
snake_game/
├── snake.asm    Game source (NASM x86_64)
├── Makefile     Build rules
├── snake        Compiled binary (after make)
└── README.md    This file
```

---

## Implementation Notes (for the curious)

- **No libc.** Everything goes through Linux syscalls: `read`, `write`,
  `ioctl`, `fcntl`, `nanosleep`, `clock_gettime`, `exit`.
- **Raw terminal mode** is set with `ioctl(TCGETS/TCSETS)`, clearing `ICANON`
  and `ECHO` in `c_lflag` and zeroing `VMIN`/`VTIME`. Stdin is also flagged
  `O_NONBLOCK` via `fcntl`.
- **Snake body** is stored as two parallel byte arrays (`snake_y`,
  `snake_x`). The head is at index 0; each tick the array shifts right by
  one and a new head is written at index 0.
- **Self-collision detection** scans `[0 .. len-2]`, skipping the tail
  because the tail vacates its cell on the same tick — this lets the snake
  follow directly behind itself.
- **Random food placement** uses an `xorshift64` PRNG seeded from
  `clock_gettime(CLOCK_MONOTONIC).tv_nsec`. If the chosen cell collides with
  the snake, the routine retries.
- **Rendering** composes the entire frame into a single buffer (cursor-home
  + score + board + help line) and emits it with one `write()` per tick to
  minimize flicker.
- **Arrow keys** arrive as 3-byte ANSI sequences (`ESC [ A/B/C/D`); the
  input parser detects ESC and consumes the next two bytes atomically.

Have fun, and may your snake grow long. 🐍
