import unittest
from decimal import Decimal

from backend.app.formula import FormulaError, calculate_formula


class FormulaTest(unittest.TestCase):
    def test_calculate_formula_with_supported_variables(self):
        result = calculate_formula(
            "X * 1.5 + BASE",
            {
                "X": 500,
                "BASE": 6000,
            },
        )

        self.assertEqual(result, Decimal("6750.0"))

    def test_calculate_formula_with_parentheses_and_deductions(self):
        result = calculate_formula(
            "(X * 1.2) + BASE + NIGHT - LOAN - LATE",
            {
                "X": 500,
                "BASE": 6000,
                "NIGHT": 200,
                "LOAN": 1000,
                "LATE": 50,
            },
        )

        self.assertEqual(result, Decimal("5750.0"))

    def test_rejects_unknown_variable(self):
        with self.assertRaisesRegex(FormulaError, "Unsupported variable"):
            calculate_formula("X + SECRET", {"X": 1, "SECRET": 999})

    def test_rejects_function_calls(self):
        with self.assertRaisesRegex(FormulaError, "Unsupported formula expression"):
            calculate_formula("sum([X])", {"X": 1})

    def test_rejects_power_operator(self):
        with self.assertRaisesRegex(FormulaError, "Unsupported operator"):
            calculate_formula("X ** 2", {"X": 3})


if __name__ == "__main__":
    unittest.main()
