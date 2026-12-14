
import argparse
from pathlib import Path
from src.isa import OPCODES, FIELD_WIDTHS, encode_instruction


def parse_source(source: str) -> list[dict[str, int | str]]:
    records = []

    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.split(";", 1)[0].strip()

        if not line:
            continue

        parts = line.split()

        if len(parts) != 2:
            raise ValueError(f"Строка {line_number}: ожидается команда и операнд")

        mnemonic = parts[0].upper()

        if mnemonic not in OPCODES:
            raise ValueError(f"Строка {line_number}: неизвестная команда {mnemonic}")

        try:
            operand = int(parts[1], 10)
        except ValueError as error:
            raise ValueError(f"Строка {line_number}: операнд должен быть целым") from error

        if operand < 0 or operand >= (1 << FIELD_WIDTHS[mnemonic]):
            raise ValueError(f"Строка {line_number}: операнд вне диапазона")

        records.append({
            "mnemonic": mnemonic,
            "A": OPCODES[mnemonic],
            "B": operand
        })

    return records


def show_ir(records: list[dict[str, int | str]]) -> None:
    for index, record in enumerate(records, start=1):
        print(
            f"{index}. A={record['A']}, B={record['B']} "
            f"({record['mnemonic']})"
        )


def assemble(records: list[dict[str, int | str]]) -> bytes:
    return b"".join(
        encode_instruction(str(item["mnemonic"]), int(item["B"]))
        for item in records
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины"
    )
    parser.add_argument("source")
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--test", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        records = parse_source(
            Path(args.source).read_text(encoding="utf-8")
        )

        if args.test:
            show_ir(records)

        machine_code = assemble(records)
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(machine_code)

        print(f"Размер машинного кода: {len(machine_code)} байт")

        if args.test:
            byte_text = ", ".join(
                f"0x{byte:02X}" for byte in machine_code
            )
            print("Байты: " + byte_text)

    except (OSError, ValueError) as error:
        print(f"Ошибка ассемблера: {error}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
