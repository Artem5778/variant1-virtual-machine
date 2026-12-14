import unittest
from src.assembler import parse_source, assemble
from src.interpreter import execute


class AssemblerTests(unittest.TestCase):

    def test_specification_bytes(self):
        source = "PUSH 954\nLOAD 713\nSTORE 304\nEQ 468\n"
        actual = assemble(parse_source(source))
        expected = bytes.fromhex(
            "4c dd 01 00 fc 64 01 00 "
            "14 98 00 00 54 ea 00 00"
        )
        self.assertEqual(actual, expected)

    def test_rejects_unknown_command(self):
        with self.assertRaises(ValueError):
            parse_source("JUMP 10")

    def test_rejects_operand_overflow(self):
        with self.assertRaises(ValueError):
            parse_source("PUSH 8388608")


class InterpreterTests(unittest.TestCase):

    def run_source(self, source):
        machine_code = assemble(parse_source(source))
        words = [
            int.from_bytes(machine_code[i:i + 4], "little")
            for i in range(0, len(machine_code), 4)
        ]
        return execute(words)

    def test_array_copy(self):
        source = (
            "PUSH 11\nPUSH 100\nSTORE 0\n"
            "PUSH 100\nLOAD 0\nPUSH 200\nSTORE 0\n"
        )
        memory = self.run_source(source)
        self.assertEqual(memory[200], 11)

    
    def test_vector_comparison(self):
        source = (
            "PUSH 90\nPUSH 90\nSTORE 0\n"
            "PUSH 90\nPUSH 100\nSTORE 0\n"
            "PUSH 100\nLOAD 0\nEQ 90\n"
            "PUSH 200\nSTORE 0\n"
        )
        memory = self.run_source(source)
        self.assertEqual(memory[200], 1)


    def test_equality_false(self):
        source = (
            "PUSH 7\nPUSH 90\nSTORE 0\n"
            "PUSH 8\nEQ 90\nPUSH 300\nSTORE 0\n"
        )
        memory = self.run_source(source)
        self.assertEqual(memory[300], 0)


if __name__ == "__main__":
    unittest.main()
