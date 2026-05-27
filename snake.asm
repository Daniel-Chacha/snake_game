; ============================================================================
; snake.asm  -  Terminal Snake game in x86_64 Linux NASM assembly
; ----------------------------------------------------------------------------
;   Pure-syscall implementation (no libc).  Renders an ASCII playfield in
;   raw, non-blocking terminal mode.  Snake body is stored as parallel
;   byte arrays of y/x coordinates with the head at index 0.
;
;   Build : nasm -f elf64 snake.asm -o snake.o && ld snake.o -o snake
;   Run   : ./snake
;   Keys  : W/A/S/D or arrow keys to steer, Q to quit
; ============================================================================

; ---- Linux x86_64 syscall numbers ----
%define SYS_READ           0
%define SYS_WRITE          1
%define SYS_IOCTL          16
%define SYS_NANOSLEEP      35
%define SYS_EXIT           60
%define SYS_FCNTL          72
%define SYS_CLOCK_GETTIME  228

%define STDIN_FD           0
%define STDOUT_FD          1

; ---- ioctl / fcntl ----
%define TCGETS             0x5401
%define TCSETS             0x5402
%define F_GETFL            3
%define F_SETFL            4
%define O_NONBLOCK         0x800

; ---- termios flag bits ----
%define ICANON             0x00000002
%define ECHO_FLAG          0x00000008

; ---- clock_gettime clock id ----
%define CLOCK_MONOTONIC    1

; ---- game constants ----
%define BOARD_W            40
%define BOARD_H            20
%define MAX_SNAKE          800           ; BOARD_W * BOARD_H

%define DIR_UP             0
%define DIR_DOWN           1
%define DIR_LEFT           2
%define DIR_RIGHT          3

%define TICK_NS            120000000     ; 120 ms per frame

default rel

; ============================================================================
section .bss
; ============================================================================
    termios_orig    resb 64
    termios_new     resb 64
    timespec_buf    resq 2                ; tv_sec, tv_nsec
    read_buf        resb 32
    render_buf      resb (BOARD_W + 3) * (BOARD_H + 5) + 128

    snake_y         resb MAX_SNAKE        ; head at index 0
    snake_x         resb MAX_SNAKE

    snake_len       resq 1
    food_y          resq 1
    food_x          resq 1
    direction       resq 1
    next_direction  resq 1
    score           resq 1
    rng_state       resq 1
    game_over       resq 1
    grew_flag       resq 1

; ============================================================================
section .data
; ============================================================================
    clear_screen    db 27,"[2J",27,"[H"
    clear_len       equ $-clear_screen

    hide_cursor     db 27,"[?25l"
    hide_len        equ $-hide_cursor

    show_cursor     db 27,"[?25h"
    show_len        equ $-show_cursor

    score_label     db "Score: "
    score_label_len equ $-score_label

    erase_eol       db 27,"[K"
    erase_eol_len   equ $-erase_eol

    newline         db 10

    help_line       db "  W/A/S/D or arrow keys to move | Q to quit",27,"[K",10
    help_line_len   equ $-help_line

    game_over_msg   db 10,"GAME OVER! Final Score: "
    game_over_len   equ $-game_over_msg

; ============================================================================
section .text
; ============================================================================
global _start

; ----------------------------------------------------------------------------
_start:
    mov qword [snake_len], 5
    mov qword [direction], DIR_RIGHT
    mov qword [next_direction], DIR_RIGHT
    mov qword [score], 0
    mov qword [game_over], 0

    ; place initial snake horizontally in the middle, head at index 0
    xor rcx, rcx
.init_loop:
    cmp rcx, 5
    jge .init_done
    mov byte [snake_y + rcx], BOARD_H / 2
    mov rax, BOARD_W / 2
    sub rax, rcx
    mov [snake_x + rcx], al
    inc rcx
    jmp .init_loop
.init_done:

    call seed_rng
    call place_food
    call setup_terminal

    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    lea rsi, [rel hide_cursor]
    mov rdx, hide_len
    syscall

    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    lea rsi, [rel clear_screen]
    mov rdx, clear_len
    syscall

.game_loop:
    call read_input
    cmp qword [game_over], 0
    jne .game_end

    call update_snake
    cmp qword [game_over], 0
    jne .game_end

    call render
    call sleep_tick
    jmp .game_loop

.game_end:
    call restore_terminal

    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    lea rsi, [rel show_cursor]
    mov rdx, show_len
    syscall

    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    lea rsi, [rel game_over_msg]
    mov rdx, game_over_len
    syscall

    mov rdi, [score]
    call print_number

    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    lea rsi, [rel newline]
    mov rdx, 1
    syscall

    xor rdi, rdi
    mov rax, SYS_EXIT
    syscall


; ============================================================================
; setup_terminal -- save termios, switch stdin to raw + non-blocking
; ============================================================================
setup_terminal:
    mov rax, SYS_IOCTL
    mov rdi, STDIN_FD
    mov rsi, TCGETS
    lea rdx, [rel termios_orig]
    syscall

    cld
    lea rsi, [rel termios_orig]
    lea rdi, [rel termios_new]
    mov rcx, 64
    rep movsb

    ; clear ICANON and ECHO in c_lflag (offset 12)
    lea rax, [rel termios_new]
    mov edx, dword [rax + 12]
    and edx, (~(ICANON | ECHO_FLAG)) & 0xFFFFFFFF
    mov dword [rax + 12], edx

    ; c_cc[VTIME] @ offset 17+5=22, c_cc[VMIN] @ offset 17+6=23
    mov byte [rax + 22], 0
    mov byte [rax + 23], 0

    mov rax, SYS_IOCTL
    mov rdi, STDIN_FD
    mov rsi, TCSETS
    lea rdx, [rel termios_new]
    syscall

    ; fcntl(stdin, F_GETFL) | O_NONBLOCK
    mov rax, SYS_FCNTL
    mov rdi, STDIN_FD
    mov rsi, F_GETFL
    xor rdx, rdx
    syscall

    or rax, O_NONBLOCK
    mov rdx, rax
    mov rax, SYS_FCNTL
    mov rdi, STDIN_FD
    mov rsi, F_SETFL
    syscall
    ret

restore_terminal:
    mov rax, SYS_IOCTL
    mov rdi, STDIN_FD
    mov rsi, TCSETS
    lea rdx, [rel termios_orig]
    syscall
    ret


; ============================================================================
; read_input -- drain pending bytes, update next_direction or quit
; ============================================================================
read_input:
    mov rax, SYS_READ
    mov rdi, STDIN_FD
    lea rsi, [rel read_buf]
    mov rdx, 32
    syscall

    test rax, rax
    jle .done

    mov rcx, rax              ; bytes left
    lea rsi, [rel read_buf]

.loop:
    test rcx, rcx
    jz .done
    mov al, [rsi]

    cmp al, 0x1B              ; ESC -> arrow key sequence?
    je .esc

    cmp al, 'q'
    je .quit
    cmp al, 'Q'
    je .quit

    cmp al, 'w'
    je .up
    cmp al, 's'
    je .down
    cmp al, 'a'
    je .left
    cmp al, 'd'
    je .right
    jmp .next

.up:
    cmp qword [direction], DIR_DOWN
    je .next
    mov qword [next_direction], DIR_UP
    jmp .next
.down:
    cmp qword [direction], DIR_UP
    je .next
    mov qword [next_direction], DIR_DOWN
    jmp .next
.left:
    cmp qword [direction], DIR_RIGHT
    je .next
    mov qword [next_direction], DIR_LEFT
    jmp .next
.right:
    cmp qword [direction], DIR_LEFT
    je .next
    mov qword [next_direction], DIR_RIGHT
.next:
    inc rsi
    dec rcx
    jmp .loop

.esc:
    cmp rcx, 3
    jl .next                  ; partial sequence -- treat ESC as no-op
    cmp byte [rsi+1], '['
    jne .next
    mov al, [rsi+2]
    cmp al, 'A'
    je .up_arrow
    cmp al, 'B'
    je .down_arrow
    cmp al, 'C'
    je .right_arrow
    cmp al, 'D'
    je .left_arrow
    jmp .skip3

.up_arrow:
    cmp qword [direction], DIR_DOWN
    je .skip3
    mov qword [next_direction], DIR_UP
    jmp .skip3
.down_arrow:
    cmp qword [direction], DIR_UP
    je .skip3
    mov qword [next_direction], DIR_DOWN
    jmp .skip3
.left_arrow:
    cmp qword [direction], DIR_RIGHT
    je .skip3
    mov qword [next_direction], DIR_LEFT
    jmp .skip3
.right_arrow:
    cmp qword [direction], DIR_LEFT
    je .skip3
    mov qword [next_direction], DIR_RIGHT
.skip3:
    add rsi, 3
    sub rcx, 3
    jmp .loop

.quit:
    mov qword [game_over], 1
.done:
    ret


; ============================================================================
; update_snake -- step the head, detect collisions, optionally grow
; ============================================================================
update_snake:
    mov rax, [next_direction]
    mov [direction], rax

    movzx r10, byte [snake_y]         ; new head y
    movzx r11, byte [snake_x]         ; new head x

    cmp rax, DIR_UP
    je .move_up
    cmp rax, DIR_DOWN
    je .move_down
    cmp rax, DIR_LEFT
    je .move_left
    inc r11                            ; right
    jmp .bounds
.move_up:
    dec r10
    jmp .bounds
.move_down:
    inc r10
    jmp .bounds
.move_left:
    dec r11

.bounds:
    cmp r10, 0
    jl .die
    cmp r10, BOARD_H
    jge .die
    cmp r11, 0
    jl .die
    cmp r11, BOARD_W
    jge .die

    ; self-collision check against body [0 .. len-2]; the tail will vacate
    mov rcx, [snake_len]
    dec rcx
    xor rdx, rdx
.coll:
    cmp rdx, rcx
    jge .nocoll
    movzx rax, byte [snake_y + rdx]
    cmp rax, r10
    jne .coll_next
    movzx rax, byte [snake_x + rdx]
    cmp rax, r11
    jne .coll_next
    jmp .die
.coll_next:
    inc rdx
    jmp .coll

.nocoll:
    mov qword [grew_flag], 0
    ; did we eat the food?
    mov rax, [food_y]
    cmp rax, r10
    jne .shift
    mov rax, [food_x]
    cmp rax, r11
    jne .shift

    ; grow
    mov rax, [snake_len]
    cmp rax, MAX_SNAKE
    jge .scored
    inc rax
    mov [snake_len], rax
.scored:
    inc qword [score]
    mov qword [grew_flag], 1

.shift:
    ; shift body right by one (from tail down to index 1)
    mov rcx, [snake_len]
    dec rcx
.shloop:
    test rcx, rcx
    jz .place_head
    mov al, [snake_y + rcx - 1]
    mov [snake_y + rcx], al
    mov al, [snake_x + rcx - 1]
    mov [snake_x + rcx], al
    dec rcx
    jmp .shloop

.place_head:
    mov [snake_y], r10b
    mov [snake_x], r11b

    cmp qword [grew_flag], 0
    je .ret
    call place_food
.ret:
    ret

.die:
    mov qword [game_over], 1
    ret


; ============================================================================
; place_food -- pick a random empty cell
; ============================================================================
place_food:
.try:
    call rand_byte
    movzx rax, al
    xor rdx, rdx
    mov rcx, BOARD_H
    div rcx
    mov [food_y], rdx

    call rand_byte
    movzx rax, al
    xor rdx, rdx
    mov rcx, BOARD_W
    div rcx
    mov [food_x], rdx

    mov rcx, [snake_len]
    xor rdx, rdx
.chk:
    cmp rdx, rcx
    jge .ok
    movzx rax, byte [snake_y + rdx]
    cmp rax, [food_y]
    jne .nx
    movzx rax, byte [snake_x + rdx]
    cmp rax, [food_x]
    jne .nx
    jmp .try
.nx:
    inc rdx
    jmp .chk
.ok:
    ret


; ============================================================================
; render -- compose one full frame into render_buf, then write() it
; ============================================================================
render:
    lea rdi, [rel render_buf]

    ; cursor home (no full clear -> reduces flicker)
    mov byte [rdi],   27
    mov byte [rdi+1], '['
    mov byte [rdi+2], 'H'
    add rdi, 3

    cld
    lea rsi, [rel score_label]
    mov rcx, score_label_len
    rep movsb

    mov rax, [score]
    call append_number

    lea rsi, [rel erase_eol]
    mov rcx, erase_eol_len
    rep movsb
    mov byte [rdi], 10
    inc rdi

    ; top border
    mov byte [rdi], '+'
    inc rdi
    mov rcx, BOARD_W
    mov al, '-'
    rep stosb
    mov byte [rdi], '+'
    inc rdi
    mov byte [rdi], 10
    inc rdi

    xor r8, r8                         ; row
.row_loop:
    cmp r8, BOARD_H
    jge .rows_done
    mov byte [rdi], '|'
    inc rdi
    xor r9, r9                         ; col
.col_loop:
    cmp r9, BOARD_W
    jge .col_done

    mov al, ' '

    ; food?
    mov rdx, [food_y]
    cmp rdx, r8
    jne .not_food
    mov rdx, [food_x]
    cmp rdx, r9
    jne .not_food
    mov al, '*'
    jmp .put
.not_food:
    ; snake segment?
    mov rcx, [snake_len]
    xor rdx, rdx
.scan:
    cmp rdx, rcx
    jge .put
    movzx rbx, byte [snake_y + rdx]
    cmp rbx, r8
    jne .scan_next
    movzx rbx, byte [snake_x + rdx]
    cmp rbx, r9
    jne .scan_next
    test rdx, rdx
    jne .body
    mov al, '@'
    jmp .put
.body:
    mov al, 'o'
    jmp .put
.scan_next:
    inc rdx
    jmp .scan

.put:
    mov [rdi], al
    inc rdi
    inc r9
    jmp .col_loop

.col_done:
    mov byte [rdi], '|'
    inc rdi
    mov byte [rdi], 10
    inc rdi
    inc r8
    jmp .row_loop

.rows_done:
    mov byte [rdi], '+'
    inc rdi
    mov rcx, BOARD_W
    mov al, '-'
    rep stosb
    mov byte [rdi], '+'
    inc rdi
    mov byte [rdi], 10
    inc rdi

    lea rsi, [rel help_line]
    mov rcx, help_line_len
    rep movsb

    ; write(STDOUT, render_buf, len)
    lea rsi, [rel render_buf]
    mov rdx, rdi
    sub rdx, rsi
    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    syscall
    ret


; ============================================================================
; append_number -- write rax as decimal to [rdi], advance rdi
; ============================================================================
append_number:
    push rbp
    mov rbp, rsp
    sub rsp, 32

    lea r8, [rsp + 24]                ; one past end of scratch
    mov r9, r8                         ; r9 grows backward as we write digits
    test rax, rax
    jnz .next_digit
    dec r9
    mov byte [r9], '0'
    jmp .copy
.next_digit:
    test rax, rax
    jz .copy
    xor rdx, rdx
    mov rcx, 10
    div rcx
    add dl, '0'
    dec r9
    mov [r9], dl
    jmp .next_digit
.copy:
    cmp r9, r8
    jge .done
    mov al, [r9]
    mov [rdi], al
    inc r9
    inc rdi
    jmp .copy
.done:
    add rsp, 32
    pop rbp
    ret


; ============================================================================
; print_number -- write rdi as decimal to stdout
; ============================================================================
print_number:
    push rbp
    mov rbp, rsp
    sub rsp, 32

    mov rax, rdi
    lea r9, [rsp + 24]
    mov r10, r9
    test rax, rax
    jnz .nd
    dec r10
    mov byte [r10], '0'
    jmp .out
.nd:
    test rax, rax
    jz .out
    xor rdx, rdx
    mov rcx, 10
    div rcx
    add dl, '0'
    dec r10
    mov [r10], dl
    jmp .nd
.out:
    mov rsi, r10
    mov rdx, r9
    sub rdx, rsi
    mov rax, SYS_WRITE
    mov rdi, STDOUT_FD
    syscall
    add rsp, 32
    pop rbp
    ret


; ============================================================================
; seed_rng / rand_byte -- xorshift64
; ============================================================================
seed_rng:
    mov rax, SYS_CLOCK_GETTIME
    mov rdi, CLOCK_MONOTONIC
    lea rsi, [rel timespec_buf]
    syscall
    mov rax, [timespec_buf + 8]       ; nanoseconds
    or  rax, 1                         ; never zero
    mov [rng_state], rax
    ret

rand_byte:
    mov rax, [rng_state]
    mov rcx, rax
    shl rcx, 13
    xor rax, rcx
    mov rcx, rax
    shr rcx, 7
    xor rax, rcx
    mov rcx, rax
    shl rcx, 17
    xor rax, rcx
    mov [rng_state], rax
    ret


; ============================================================================
; sleep_tick -- nanosleep TICK_NS
; ============================================================================
sleep_tick:
    mov qword [timespec_buf], 0
    mov qword [timespec_buf + 8], TICK_NS
    mov rax, SYS_NANOSLEEP
    lea rdi, [rel timespec_buf]
    xor rsi, rsi
    syscall
    ret
