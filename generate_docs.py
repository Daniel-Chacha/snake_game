"""Generate Snake_Game_Documentation.docx from the project files."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def set_cell_shading(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill_hex)
    tc_pr.append(shd)


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    return h


def add_para(doc, text, bold=False, italic=False, size=11, align=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    p.paragraph_format.space_after = Pt(6)
    return p


def add_code(doc, code_text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.space_before = Pt(4)
    run = p.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    rPr = run._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Courier New')
    rFonts.set(qn('w:hAnsi'), 'Courier New')
    rPr.append(rFonts)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'F4F4F4')
    pPr.append(shd)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(text, style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    return p


def add_numbered(doc, text):
    p = doc.add_paragraph(text, style='List Number')
    p.paragraph_format.space_after = Pt(3)
    return p


def make_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ''
        p = hdr_cells[i].paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(10)
        set_cell_shading(hdr_cells[i], '1F3A5F')
        for r in p.runs:
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.rows[i].cells[j]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(10)
    doc.add_paragraph()
    return table


doc = Document()

# global styles
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

# ============================================================
# COVER PAGE
# ============================================================
doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('SNAKE GAME')
run.bold = True
run.font.size = Pt(40)
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run('A Terminal-Based Game Implemented in Pure x86_64 Linux Assembly')
run.italic = True
run.font.size = Pt(14)

doc.add_paragraph()

ptype = doc.add_paragraph()
ptype.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = ptype.add_run('Assembly Language Project')
run.font.size = Pt(16)
run.bold = True
run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

# author block
author_lbl = doc.add_paragraph()
author_lbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = author_lbl.add_run('Submitted by')
run.font.size = Pt(11)
run.italic = True

name = doc.add_paragraph()
name.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = name.add_run('Daniel Chacha Mwita')
run.bold = True
run.font.size = Pt(18)

doc.add_paragraph()

prog = doc.add_paragraph()
prog.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = prog.add_run('BSc in Computer Science')
run.font.size = Pt(13)

uni = doc.add_paragraph()
uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = uni.add_run('Multimedia University of Kenya')
run.bold = True
run.font.size = Pt(13)

doc.add_paragraph()
doc.add_paragraph()

env = doc.add_paragraph()
env.alignment = WD_ALIGN_PARAGRAPH.CENTER
env.add_run('Language: NASM x86_64 (Linux)   |   Platform: Linux x86_64\n').font.size = Pt(10)
env.add_run('Build Tools: NASM, GNU ld, GNU make').font.size = Pt(10)

doc.add_page_break()

# ============================================================
# TABLE OF CONTENTS
# ============================================================
add_heading(doc, 'Table of Contents', level=1)
toc_entries = [
    '1. Abstract',
    '2. Introduction',
    '3. System Requirements',
    '4. Project Structure',
    '5. Repository',
    '6. Building and Running',
    '7. Gameplay and Controls',
    '8. System Architecture',
    '9. Implementation Details',
    '    9.1 Memory Layout',
    '    9.2 Terminal Setup (Raw Non-blocking Mode)',
    '    9.3 Input Handling',
    '    9.4 Snake Movement and Collision',
    '    9.5 Food Placement and Random Number Generation',
    '    9.6 Rendering Pipeline',
    '    9.7 Frame Timing',
    '10. Linux Syscalls Used',
    '11. Game Constants',
    '12. Testing and Troubleshooting',
    '13. Limitations and Possible Extensions',
    '14. Conclusion',
    '15. References',
]
for entry in toc_entries:
    p = doc.add_paragraph(entry)
    p.paragraph_format.space_after = Pt(3)

doc.add_page_break()

# ============================================================
# 1. ABSTRACT
# ============================================================
add_heading(doc, '1. Abstract', level=1)
add_para(doc,
    'This document describes the design and implementation of a classic Snake '
    'game written entirely in x86_64 Linux assembly using NASM syntax. The '
    'program is implemented without any dependency on the C standard library '
    '(libc); every system interaction is performed through direct Linux '
    'kernel system calls. The game renders an ASCII playfield in a raw, '
    'non-blocking terminal, supports both WASD and ANSI arrow-key input, and '
    'runs at a fixed tick rate of 120 milliseconds per frame. The resulting '
    'static ELF binary is approximately 13 KB.')

# ============================================================
# 2. INTRODUCTION
# ============================================================
add_heading(doc, '2. Introduction', level=1)
add_para(doc,
    'Snake is one of the most recognisable arcade games: a growing line of '
    'segments moves across a bounded playfield, collecting food to grow longer '
    'while avoiding collisions with the walls or itself. While Snake is '
    'trivial to write in any high-level language, implementing it in pure '
    'assembly is an instructive exercise that exposes the programmer to:')
add_bullet(doc, 'Direct interaction with the Linux x86_64 system-call ABI.')
add_bullet(doc, 'Manual terminal control via ioctl, including raw mode and non-blocking I/O.')
add_bullet(doc, 'Manual memory layout in the .bss and .data sections.')
add_bullet(doc, 'Manual frame composition and ANSI escape-sequence rendering.')
add_bullet(doc, 'Software random-number generation (xorshift64).')
add_bullet(doc, 'Precise frame pacing using nanosleep.')

add_para(doc,
    'This document presents the project source organisation, build process, '
    'gameplay description, runtime architecture, and a detailed walk-through '
    'of the most important assembly routines.')

# ============================================================
# 3. SYSTEM REQUIREMENTS
# ============================================================
add_heading(doc, '3. System Requirements', level=1)
make_table(doc,
    ['Tool', 'Purpose', 'Install Command (Debian/Ubuntu/Kali)'],
    [
        ['nasm', 'Assembler', 'sudo apt install nasm'],
        ['ld', 'Linker (binutils)', 'sudo apt install binutils'],
        ['make', 'Build automation (optional)', 'sudo apt install make'],
    ])

add_para(doc, 'Runtime environment:', bold=True)
add_bullet(doc, 'Platform: Linux x86_64 only (uses the Linux syscall ABI).')
add_bullet(doc, 'Terminal: Any ANSI-capable terminal emulator (xterm, gnome-terminal, '
                'konsole, alacritty, kitty, the Linux console, etc.).')
add_bullet(doc, 'Terminal size: at least 42 columns x 25 rows.')

# ============================================================
# 4. PROJECT STRUCTURE
# ============================================================
add_heading(doc, '4. Project Structure', level=1)
add_code(doc,
    'snake_game/\n'
    'snake.asm    - Game source (NASM x86_64)\n'
    'Makefile     - Build rules\n'
    'snake        - Compiled binary (after make)\n'
    'README.md    - Quick-start guide')

add_para(doc,
    'The implementation is intentionally contained in a single source file, '
    'snake.asm, organised into clearly delimited sections: constants, .bss '
    '(uninitialised storage), .data (string literals and ANSI sequences), '
    'and .text (executable code).')

# ============================================================
# 5. REPOSITORY  (placeholder for the user's GitHub link)
# ============================================================
add_heading(doc, '5. Repository', level=1)
add_para(doc,
    'The complete source code for this project is hosted on GitHub. The '
    'repository contains the assembly source, Makefile, README, and this '
    'documentation.')
add_para(doc, 'GitHub repository:', bold=True)
add_code(doc, '[Insert GitHub repository URL here]')
add_para(doc,
    'Clone the repository with:',
    italic=True)
add_code(doc, 'git clone [Insert GitHub repository URL here]')

# ============================================================
# 6. BUILDING AND RUNNING
# ============================================================
add_heading(doc, '6. Building and Running', level=1)
add_para(doc, 'Build with make:', bold=True)
add_code(doc, 'make')

add_para(doc, 'Equivalent manual build:', bold=True)
add_code(doc,
    'nasm -f elf64 snake.asm -o snake.o\n'
    'ld snake.o -o snake')

add_para(doc, 'Run the game:', bold=True)
add_code(doc, './snake')

add_para(doc, 'Build and launch in one step:', bold=True)
add_code(doc, 'make run')

add_para(doc, 'Clean build artefacts:', bold=True)
add_code(doc, 'make clean')

add_para(doc, 'Makefile contents:', bold=True)
add_code(doc,
    'ASM := nasm\n'
    'LD  := ld\n\n'
    'TARGET := snake\n'
    'SRC    := snake.asm\n'
    'OBJ    := snake.o\n\n'
    'ASMFLAGS := -f elf64 -g -F dwarf\n'
    'LDFLAGS  :=\n\n'
    '.PHONY: all run clean\n\n'
    'all: $(TARGET)\n\n'
    '$(TARGET): $(OBJ)\n'
    '\t$(LD) $(LDFLAGS) -o $@ $<\n\n'
    '$(OBJ): $(SRC)\n'
    '\t$(ASM) $(ASMFLAGS) $< -o $@\n\n'
    'run: $(TARGET)\n'
    '\t./$(TARGET)\n\n'
    'clean:\n'
    '\trm -f $(OBJ) $(TARGET)')

# ============================================================
# 7. GAMEPLAY
# ============================================================
add_heading(doc, '7. Gameplay and Controls', level=1)

add_heading(doc, '7.1 Board Symbols', level=2)
make_table(doc,
    ['Symbol', 'Meaning'],
    [
        ['@', 'Snake head'],
        ['o', 'Snake body segment'],
        ['*', 'Food'],
        ['|', 'Vertical wall'],
        ['-', 'Horizontal wall'],
    ])

add_heading(doc, '7.2 Controls', level=2)
make_table(doc,
    ['Key', 'Action'],
    [
        ['W or Up arrow', 'Move up'],
        ['S or Down arrow', 'Move down'],
        ['A or Left arrow', 'Move left'],
        ['D or Right arrow', 'Move right'],
        ['Q', 'Quit'],
    ])

add_para(doc,
    'Keys are case-sensitive; use lowercase w, a, s, d. Uppercase letters are '
    'reserved internally so arrow-key escape sequences are not misinterpreted.',
    italic=True)

add_heading(doc, '7.3 Rules', level=2)
add_numbered(doc, 'The snake moves continuously in its current direction, one cell every 120 ms.')
add_numbered(doc, 'You cannot reverse directly into yourself. While moving right, pressing '
                  'left has no effect; turn through a perpendicular direction instead.')
add_numbered(doc, 'Eat the * food to grow by one segment and earn +1 score. A new food '
                  'spawns on a random empty cell.')
add_numbered(doc, 'The game ends when the head hits a wall (the + - | border) or any part '
                  'of the snake itself.')
add_numbered(doc, 'On game over, the terminal is restored and the final score is printed.')

add_heading(doc, '7.4 Example Initial Screen', level=2)
add_code(doc,
    'Score: 0\n'
    '+----------------------------------------+\n'
    '|                                        |\n'
    '|                                        |\n'
    '|                                        |\n'
    '|                  ooooo@      *         |\n'
    '|                                        |\n'
    '|                                        |\n'
    '|                                        |\n'
    '|                                        |\n'
    '|                                        |\n'
    '+----------------------------------------+\n'
    '  W/A/S/D or arrow keys to move | Q to quit')

# ============================================================
# 8. ARCHITECTURE
# ============================================================
add_heading(doc, '8. System Architecture', level=1)
add_para(doc,
    'The program follows a classic game-loop architecture. After one-time '
    'initialisation (placing the initial snake, seeding the PRNG, switching '
    'the terminal into raw non-blocking mode, hiding the cursor, and clearing '
    'the screen), the main loop runs the following steps until the game ends:')

add_numbered(doc, 'read_input: drain any pending bytes from stdin and update the desired direction or quit flag.')
add_numbered(doc, 'update_snake: commit the new direction, move the head, check collisions, and grow if food was eaten.')
add_numbered(doc, 'render: compose the next frame into a buffer and emit it with one write() call.')
add_numbered(doc, 'sleep_tick: nanosleep for 120 ms before the next iteration.')

add_para(doc,
    'When the game ends (either by collision or by the user pressing Q), the '
    'loop exits to the .game_end label which restores the original terminal '
    'settings, shows the cursor again, prints "GAME OVER! Final Score: <n>", '
    'and calls exit(0).')

# ============================================================
# 9. IMPLEMENTATION DETAILS
# ============================================================
add_heading(doc, '9. Implementation Details', level=1)

add_heading(doc, '9.1 Memory Layout', level=2)
add_para(doc,
    'All runtime state lives in the .bss section as fixed-size buffers and '
    'qword variables. The snake body is stored as two parallel byte arrays, '
    'snake_y[] and snake_x[], with the head at index 0 and each subsequent '
    'index following one segment behind.')
add_code(doc,
    'section .bss\n'
    '    termios_orig    resb 64     ; original termios for restore\n'
    '    termios_new     resb 64     ; modified termios for raw mode\n'
    '    timespec_buf    resq 2      ; tv_sec, tv_nsec\n'
    '    read_buf        resb 32     ; input drain buffer (up to 32 bytes/tick)\n'
    '    render_buf      resb (BOARD_W + 3) * (BOARD_H + 5) + 128\n\n'
    '    snake_y         resb MAX_SNAKE   ; 800 bytes\n'
    '    snake_x         resb MAX_SNAKE   ; 800 bytes\n\n'
    '    snake_len       resq 1\n'
    '    food_y          resq 1\n'
    '    food_x          resq 1\n'
    '    direction       resq 1      ; current direction\n'
    '    next_direction  resq 1      ; direction queued from input\n'
    '    score           resq 1\n'
    '    rng_state       resq 1      ; xorshift64 state\n'
    '    game_over       resq 1\n'
    '    grew_flag       resq 1')

add_heading(doc, '9.2 Terminal Setup (Raw Non-blocking Mode)', level=2)
add_para(doc, 'The setup_terminal routine performs three steps:')
add_numbered(doc, 'Read the current termios with ioctl(STDIN_FD, TCGETS, &termios_orig).')
add_numbered(doc, 'Copy it to termios_new, clear ICANON and ECHO in c_lflag (offset 12), '
                  'and zero c_cc[VMIN] (offset 23) and c_cc[VTIME] (offset 22) so read() '
                  'returns immediately even with no available data.')
add_numbered(doc, 'OR O_NONBLOCK into the stdin file flags via fcntl(F_GETFL) / fcntl(F_SETFL).')
add_para(doc,
    'On exit, restore_terminal applies termios_orig with TCSETS, returning '
    'the shell to its previous behaviour.')

add_heading(doc, '9.3 Input Handling', level=2)
add_para(doc,
    'read_input performs a single non-blocking read() of up to 32 bytes, '
    'then scans the buffer byte-by-byte. Plain letters (w, a, s, d, q) are '
    'handled directly. An ESC byte (0x1B) is treated as the start of a '
    '3-byte ANSI sequence "ESC [ X" where X is A, B, C, or D for the four '
    'arrow keys; the parser consumes all three bytes atomically.')
add_para(doc,
    'To prevent suicidal U-turns, an input that would reverse the current '
    'direction is silently ignored. The new direction is queued in '
    'next_direction and only committed at the start of the next update_snake '
    'call, so that fast double inputs within a single tick cannot bypass the '
    'anti-reverse check.')

add_heading(doc, '9.4 Snake Movement and Collision', level=2)
add_para(doc, 'update_snake performs the following sequence:')
add_numbered(doc, 'Commit next_direction into direction.')
add_numbered(doc, 'Compute the new head coordinates (r10 = y, r11 = x) by incrementing or '
                  'decrementing the current head based on direction.')
add_numbered(doc, 'Bounds check: if the new head is outside [0, BOARD_H) x [0, BOARD_W), the snake dies.')
add_numbered(doc, 'Self-collision: scan snake_y[0..len-2], snake_x[0..len-2] for a match with '
                  'the new head. The tail (index len-1) is excluded because it will vacate '
                  'its cell this very tick, allowing the snake to follow directly behind itself.')
add_numbered(doc, 'Food check: if the new head equals (food_y, food_x), increment snake_len '
                  '(capped at MAX_SNAKE), increment score, and set grew_flag.')
add_numbered(doc, 'Shift the body: copy snake_y[i-1] into snake_y[i] for i = len-1 down to 1 '
                  '(same for snake_x). This advances each segment one slot toward the tail.')
add_numbered(doc, 'Write the new head into snake_y[0] / snake_x[0].')
add_numbered(doc, 'If grew_flag is set, call place_food to spawn a new piece.')

add_heading(doc, '9.5 Food Placement and Random Number Generation', level=2)
add_para(doc,
    'Random numbers are produced by a 64-bit xorshift PRNG, seeded once at '
    'startup from clock_gettime(CLOCK_MONOTONIC).tv_nsec ORed with 1 (since '
    'xorshift cannot start from zero).')
add_code(doc,
    'rand_byte:\n'
    '    mov rax, [rng_state]\n'
    '    mov rcx, rax\n'
    '    shl rcx, 13\n'
    '    xor rax, rcx\n'
    '    mov rcx, rax\n'
    '    shr rcx, 7\n'
    '    xor rax, rcx\n'
    '    mov rcx, rax\n'
    '    shl rcx, 17\n'
    '    xor rax, rcx\n'
    '    mov [rng_state], rax\n'
    '    ret')
add_para(doc,
    'place_food generates two random bytes and reduces them modulo BOARD_H '
    'and BOARD_W respectively. If the chosen cell collides with any current '
    'snake segment, the routine restarts (the rejection sampling is bounded '
    'in practice because the board has many empty cells).')

add_heading(doc, '9.6 Rendering Pipeline', level=2)
add_para(doc,
    'The render routine composes one complete frame into render_buf and '
    'emits it with a single write() syscall. This minimises flicker because '
    'the terminal never sees a half-drawn frame. The composed frame contains, '
    'in order:')
add_numbered(doc, 'ESC [ H - move the cursor to the top-left corner (no full clear, which would flash).')
add_numbered(doc, 'The score line: "Score: <n>" followed by ESC [ K (erase to end of line) and a newline.')
add_numbered(doc, 'The top border: "+" then BOARD_W "-" characters then "+" then newline.')
add_numbered(doc, 'BOARD_H rows: "|" then BOARD_W cells then "|" then newline. Each cell is, '
                  'in priority order: "*" if it matches food, "@" if it is the snake head, '
                  '"o" if it is any other snake segment, otherwise a space.')
add_numbered(doc, 'The bottom border (same as the top border).')
add_numbered(doc, 'The help line ending with ESC [ K and a newline.')

add_heading(doc, '9.7 Frame Timing', level=2)
add_para(doc,
    'After each frame the game sleeps for exactly TICK_NS = 120,000,000 ns '
    '(120 ms) using the nanosleep syscall with a stack-resident timespec. '
    'The combined effect of non-blocking input and a fixed sleep means '
    'input latency is at most one tick.')

# ============================================================
# 10. SYSCALLS
# ============================================================
add_heading(doc, '10. Linux Syscalls Used', level=1)
make_table(doc,
    ['Number', 'Name', 'Purpose in this Program'],
    [
        ['0', 'read', 'Drain pending bytes from stdin each tick (non-blocking).'],
        ['1', 'write', 'Emit ANSI escape sequences and the composed frame to stdout.'],
        ['16', 'ioctl', 'TCGETS / TCSETS for raw-mode termios configuration.'],
        ['35', 'nanosleep', 'Sleep 120 ms between frames.'],
        ['60', 'exit', 'Clean program termination after game over.'],
        ['72', 'fcntl', 'F_GETFL / F_SETFL to enable O_NONBLOCK on stdin.'],
        ['228', 'clock_gettime', 'Read CLOCK_MONOTONIC nanoseconds to seed the PRNG.'],
    ])

# ============================================================
# 11. CONSTANTS
# ============================================================
add_heading(doc, '11. Game Constants', level=1)
make_table(doc,
    ['Constant', 'Value', 'Meaning'],
    [
        ['BOARD_W', '40', 'Playfield width in cells'],
        ['BOARD_H', '20', 'Playfield height in cells'],
        ['MAX_SNAKE', '800', 'BOARD_W * BOARD_H, the maximum snake length'],
        ['TICK_NS', '120000000', 'Game tick length in nanoseconds (120 ms)'],
        ['DIR_UP / DOWN / LEFT / RIGHT', '0 / 1 / 2 / 3', 'Direction enum values'],
        ['ICANON', '0x00000002', 'Canonical-mode bit (cleared for raw input)'],
        ['ECHO_FLAG', '0x00000008', 'Echo bit (cleared so input is invisible)'],
        ['O_NONBLOCK', '0x800', 'File flag for non-blocking I/O'],
        ['TCGETS / TCSETS', '0x5401 / 0x5402', 'ioctl requests to get / set termios'],
    ])

# ============================================================
# 12. TESTING & TROUBLESHOOTING
# ============================================================
add_heading(doc, '12. Testing and Troubleshooting', level=1)

add_heading(doc, '12.1 Manual Test Checklist', level=2)
add_bullet(doc, 'Build cleanly with "make" (no warnings, no errors).')
add_bullet(doc, 'Launch with "./snake" - the screen clears and the initial board is drawn.')
add_bullet(doc, 'Steer with W/A/S/D and verify the head moves in the expected direction.')
add_bullet(doc, 'Steer with the arrow keys and verify identical behaviour.')
add_bullet(doc, 'Verify that pressing the opposite of the current direction does not reverse the snake.')
add_bullet(doc, 'Eat food: score increments, the snake grows, a new food spawns.')
add_bullet(doc, 'Drive into a wall - the program ends, prints "GAME OVER! Final Score: <n>", '
                'restores the cursor, and exits.')
add_bullet(doc, 'Drive into the body - same game-over behaviour.')
add_bullet(doc, 'Press Q mid-game - same clean exit.')
add_bullet(doc, 'Confirm that the terminal returns to normal after exit (echo restored, cursor visible).')

add_heading(doc, '12.2 Common Issues', level=2)
add_para(doc, 'Nothing happens / terminal looks frozen:', bold=True)
add_para(doc,
    'The board may be scrolling off-screen if the terminal is smaller than '
    '42 x 25. Resize and re-run.')

add_para(doc, 'Cursor stays hidden after a crash:', bold=True)
add_para(doc,
    'The game hides the cursor and switches to raw mode at startup and '
    'restores both on a clean exit. If killed with SIGKILL, restore manually:')
add_code(doc, 'stty sane\nprintf \'\\e[?25h\'')

add_para(doc, 'Arrow keys print letters instead of steering:', bold=True)
add_para(doc, 'Ensure the terminal sends standard ANSI escape sequences, or fall back to W/A/S/D.')

add_para(doc, '"nasm: command not found":', bold=True)
add_para(doc, 'Install NASM with sudo apt install nasm.')

add_para(doc, 'Permission denied on ./snake:', bold=True)
add_para(doc, 'Run "chmod +x snake" or rebuild with "make".')

# ============================================================
# 13. LIMITATIONS / EXTENSIONS
# ============================================================
add_heading(doc, '13. Limitations and Possible Extensions', level=1)
add_para(doc, 'Known limitations:', bold=True)
add_bullet(doc, 'Linux x86_64 only - the syscall numbers and ABI are not portable.')
add_bullet(doc, 'Fixed board dimensions (40 x 20) and fixed 120 ms tick.')
add_bullet(doc, 'No persistent high-score storage.')
add_bullet(doc, 'No sound, colour, or multiplayer support.')
add_bullet(doc, 'Food placement uses rejection sampling, which becomes inefficient as the snake fills the board.')

add_para(doc, 'Natural extensions:', bold=True)
add_bullet(doc, 'Add ANSI colour escape codes for the snake, food, and walls.')
add_bullet(doc, 'Progressive difficulty: shorten TICK_NS as the score grows.')
add_bullet(doc, 'Replace rejection sampling with an indexed list of empty cells for late-game performance.')
add_bullet(doc, 'Persist high scores to disk via open/write/close syscalls.')
add_bullet(doc, 'Replace the global game state with a struct-pointer ABI so multiple boards could run in parallel.')
add_bullet(doc, 'Add a pause key (e.g. P) that suspends the tick loop until pressed again.')

# ============================================================
# 14. CONCLUSION
# ============================================================
add_heading(doc, '14. Conclusion', level=1)
add_para(doc,
    'This project demonstrates that a complete, interactive, real-time '
    'terminal game can be built in pure x86_64 assembly without any '
    'higher-level runtime support. By relying exclusively on Linux system '
    'calls and a single-file source, the program is small (~13 KB), fast, '
    'and entirely transparent at the instruction level. It exercises the '
    'main concepts of low-level Linux programming: the syscall ABI, '
    'terminal control via termios and fcntl, ANSI escape-sequence rendering, '
    'manual memory layout, and precise frame pacing - all in roughly seven '
    'hundred lines of NASM.')

# ============================================================
# 15. REFERENCES
# ============================================================
add_heading(doc, '15. References', level=1)
add_bullet(doc, 'Linux man-pages: read(2), write(2), ioctl(2), fcntl(2), nanosleep(2), '
                'clock_gettime(2), exit(2), termios(3).')
add_bullet(doc, 'NASM Manual - https://www.nasm.us/doc/')
add_bullet(doc, 'System V AMD64 ABI - calling convention and syscall conventions.')
add_bullet(doc, 'ANSI / VT100 escape sequences - cursor positioning, erase line, hide/show cursor.')
add_bullet(doc, 'Marsaglia, G. "Xorshift RNGs", Journal of Statistical Software, 2003.')

out_path = '/home/daniel/Documents/Studies/Y3S2/Assembly/snake_game/Snake_Game_Documentation.docx'
doc.save(out_path)
print('Saved:', out_path)
