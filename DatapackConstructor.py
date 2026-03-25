import os

BASE_COMMAND = "execute at @e[type=armor_stand,tag=orange_rom,limit=1] run setblock "

def bit_position(i, b):
    """Returns (x, y, z, facing) for bit b (0=top/LSB, 15=bottom) of instruction i"""
    bank = i // 512  # 0 = first half (east), 1 = second half (west)
    local_i = i % 512
    r = local_i // 16  # row 0-31
    c = local_i % 16  # column 0-15

    x_base = (2 if bank == 1 else 0) + c * 8
    z_base = 4 + 2 * r + (c % 2)
    y = -2 * b  # bit 0 at y=0 (top), bit 15 at y=-30

    facing = "west" if bank == 0 else "east"
    return x_base, y, z_base, facing


def generate_load_function(instructions, filename="load_rom.mcfunction"):
    """instructions = list of up to 1024 integers (0-65535)"""
    lines = [
        "# === ROM LOADER - place armor_stand with tag rom_origin ===",
        "# Run with: /function rom:load",
        ""  # optional full clear (adjust coords if needed)
    ]

    for i in range(1024):
        instr = instructions[i] if i < len(instructions) else 0
        for b in range(16):  # 0 = LSB/top, 15 = MSB/bottom
            x, y, z, facing = bit_position(i, b)
            if (instr & (1 << b)) != 0:  # bit set → repeater
                lines.append(BASE_COMMAND + f"~{x} ~{y} ~{z} minecraft:repeater[facing={facing}]")
            else:  # bit clear → air
                lines.append(BASE_COMMAND + f"~{x} ~{y} ~{z} minecraft:air")

    with open(f"{filename}", "w") as f:
        f.write("\n".join(lines))
    print(f"✅ Generated {len(lines) - 2} setblock commands → datapack/functions/load_rom.mcfunction")
    print("   Ready for one-command load!")


# ====================== EXAMPLE USAGE ======================
# Replace with your real assembly output (from your Google Sheet)
# example_program = [0xFFFF] * 1024  # blank ROM
# example_program[0] = 0b1010101010101010  # test pattern on first instruction

example_program =[]

for i in range(1024):
    if i % 2 == 0:
        example_program.append(0b1111111111111111)
    else:
        example_program.append(0b0000000000000000)

generate_load_function(example_program)