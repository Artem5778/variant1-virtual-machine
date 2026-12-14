import argparse
import csv
from pathlib import Path
from src.isa import WORD_BYTES, WORD_MASK, decode_word


def load_program(path: str) -> list[int]:
    data = Path(path).read_bytes()

    if len(data) % WORD_BYTES:
        raise ValueError("Размер BIN-файла не кратен четырём байтам")

    return [
        int.from_bytes(data[i:i + WORD_BYTES], "little")
        for i in range(0, len(data), WORD_BYTES)
    ]


def read_address(memory: list[int], address: int) -> int:
    if address < 0:
        raise ValueError("Отрицательный адрес памяти")

    if address >= len(memory):
        memory.extend([0] * (address + 1 - len(memory)))

    return memory[address]


def write_address(memory: list[int], address: int, value: int) -> None:
    if address < 0:
        raise ValueError("Отрицательный адрес памяти")

    if address >= len(memory):
        memory.extend([0] * (address + 1 - len(memory)))

    memory[address] = value & WORD_MASK


def pop_stack(stack: list[int], operation: str) -> int:
    if not stack:
        raise RuntimeError(
            f"Переполнение стека: нет операнда для {operation}"
        )

    return stack.pop()


def execute(program: list[int], max_steps: int = 100000) -> list[int]:
    memory = list(program)
    stack: list[int] = []
    pc = 0
    steps = 0

    while pc < len(program):
        if steps >= max_steps:
            raise RuntimeError("Превышен лимит шагов интерпретатора")

        instruction = decode_word(read_address(memory, pc))
        pc += 1
        steps += 1
        operand = instruction.operand

        if instruction.mnemonic == "PUSH":
            stack.append(operand)

        elif instruction.mnemonic == "LOAD":
            base = pop_stack(stack, "LOAD")
            stack.append(read_address(memory, base + operand))

        elif instruction.mnemonic == "STORE":
            address = pop_stack(stack, "STORE: адрес")
            value = pop_stack(stack, "STORE: значение")
            write_address(memory, address + operand, value)

        elif instruction.mnemonic == "EQ":
            left = pop_stack(stack, "EQ")
            stack.append(
                int(left == read_address(memory, operand))
            )

    return memory


def save_csv(
    memory: list[int],
    path: str,
    start: int,
    end: int
) -> None:
    if start < 0 or end < start:
        raise ValueError(
            "Диапазон должен удовлетворять 0 <= начало <= конец"
        )

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)

    with target.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])

        for address in range(start, end + 1):
            value = memory[address] if address < len(memory) else 0
            writer.writerow([address, value])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины"
    )
    parser.add_argument("binary")
    parser.add_argument("--dump", required=True)
    parser.add_argument("--range", dest="address_range", required=True)

    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        start_text, end_text = args.address_range.split(":", maxsplit=1)
        memory = execute(load_program(args.binary))

        save_csv(
            memory,
            args.dump,
            int(start_text),
            int(end_text)
        )

        print(f"Выполнение завершено. Ячеек памяти: {len(memory)}")
        print(f"CSV-дамп: {args.dump}")

    except (OSError, ValueError, RuntimeError) as error:
        print(f"Ошибка интерпретатора: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
