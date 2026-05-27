ASM := nasm
LD  := ld

TARGET := snake
SRC    := snake.asm
OBJ    := snake.o

ASMFLAGS := -f elf64 -g -F dwarf
LDFLAGS  :=

.PHONY: all run clean

all: $(TARGET)

$(TARGET): $(OBJ)
	$(LD) $(LDFLAGS) -o $@ $<

$(OBJ): $(SRC)
	$(ASM) $(ASMFLAGS) $< -o $@

run: $(TARGET)
	./$(TARGET)

clean:
	rm -f $(OBJ) $(TARGET)
