
from dataclasses import dataclass

OPCODES = {
    "PUSH": 76,
    "LOAD": 124,
    "STORE": 20,
    "EQ": 84,
}

FIELD_WIDTHS = {
    "PUSH": 23,
    "LOAD": 14,
    "STORE": 14,
    "EQ": 24,
}

WORD_BYTES = 4
WORD_MASK = (1 << 32) - 1


@dataclass(frozen=True)
class Instruction:
    mnemonic: str
    opcode: int
    operand: int


def encode_instruction(mnemonic: str, operand: int) -> bytes:
    name = mnemonic.upper()

    if name not in OPCODES:
        raise ValueError(f"Неизвестная команда: {mnemonic}")

    if operand < 0 or operand >= (1 << FIELD_WIDTHS[name]):
        raise ValueError(f"Операнд {operand} не помещается в поле {name}")

    word = OPCODES[name] | (operand << 7)

    return word.to_bytes(WORD_BYTES, byteorder="little")


def decode_word(word: int) -> Instruction:
    opcode = word & 0x7F

    for mnemonic, code in OPCODES.items():
        if code == opcode:
            width = FIELD_WIDTHS[mnemonic]
            operand = (word >> 7) & ((1 << width) - 1)
            return Instruction(mnemonic, opcode, operand)

    raise ValueError(f"Неизвестный код операции: {opcode}")
