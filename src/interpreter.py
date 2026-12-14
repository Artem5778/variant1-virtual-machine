from src.isa import WORD_MASK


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


def execute(program: list[int]) -> list[int]:
    memory = list(program)
    stack: list[int] = []

    for word in program:
        if word < 0:
            raise ValueError("Недопустимое машинное слово")

    return memory
