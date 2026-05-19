import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.app.database import init_db
from backend.app.services.employees import create_employee, update_employee
from backend.app.services.payroll_calculation import calculate_payroll
from backend.app.services.payroll_inputs import create_payroll_input, update_payroll_input
from backend.app.services.templates import create_template


class PayrollFlowTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "payroll.sqlite3"
        init_db(self.db_path)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def test_calculates_payroll_with_template_formula(self):
        create_template(
            self.connection,
            {
                "id": "TPL-A",
                "name": "Template A",
                "formula": "X * 1.5 + BASE",
            },
        )
        create_employee(
            self.connection,
            {
                "id": "EMP001",
                "chinese_name": "陳大文",
                "base_salary": 6000,
                "template_id": "TPL-A",
            },
        )
        payroll_input = create_payroll_input(
            self.connection,
            {
                "employee_id": "EMP001",
                "payroll_month": "2026-05",
                "x": 500,
            },
        )

        result = calculate_payroll(self.connection, payroll_input["id"])

        self.assertEqual(result["result_amount"], 6750.0)
        self.assertEqual(result["formula_used"], "X * 1.5 + BASE")
        snapshot = json.loads(result["input_snapshot"])
        self.assertEqual(snapshot["BASE"], "6000.0")
        self.assertEqual(snapshot["X"], "500.0")

    def test_custom_formula_overrides_template_formula(self):
        create_template(
            self.connection,
            {
                "id": "TPL-A",
                "name": "Template A",
                "formula": "X * 1.5 + BASE",
            },
        )
        create_employee(
            self.connection,
            {
                "id": "EMP002",
                "chinese_name": "李小明",
                "base_salary": 6000,
                "template_id": "TPL-A",
                "custom_formula": "BASE + BONUS - LOAN",
            },
        )
        payroll_input = create_payroll_input(
            self.connection,
            {
                "employee_id": "EMP002",
                "payroll_month": "2026-05",
                "bonus": 800,
                "loan": 300,
            },
        )

        result = calculate_payroll(self.connection, payroll_input["id"])

        self.assertEqual(result["result_amount"], 6500.0)
        self.assertEqual(result["formula_used"], "BASE + BONUS - LOAN")

    def test_recalculate_updates_existing_result(self):
        create_employee(
            self.connection,
            {
                "id": "EMP003",
                "chinese_name": "王美玲",
                "base_salary": 6000,
                "custom_formula": "BASE + BONUS",
            },
        )
        payroll_input = create_payroll_input(
            self.connection,
            {
                "employee_id": "EMP003",
                "payroll_month": "2026-05",
                "bonus": 500,
            },
        )
        first_result = calculate_payroll(self.connection, payroll_input["id"])

        update_payroll_input(self.connection, payroll_input["id"], {"bonus": 900})
        update_employee(self.connection, "EMP003", {"custom_formula": "BASE + BONUS + EXTRA"})
        second_result = calculate_payroll(self.connection, payroll_input["id"])

        self.assertEqual(first_result["id"], second_result["id"])
        self.assertEqual(second_result["result_amount"], 6900.0)
        self.assertEqual(second_result["formula_used"], "BASE + BONUS + EXTRA")


if __name__ == "__main__":
    unittest.main()
