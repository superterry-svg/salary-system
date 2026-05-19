from io import BytesIO
import sqlite3
import tempfile
import unittest
from pathlib import Path

import openpyxl

from backend.app.database import init_db
from backend.app.services.employees import create_employee
from backend.app.services.excel import (
    PAYROLL_IMPORT_HEADERS,
    export_employees,
    export_payroll_month,
    import_payroll_inputs,
)
from backend.app.services.payroll_inputs import create_payroll_input


class ExcelTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "payroll.sqlite3"
        init_db(self.db_path)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        create_employee(
            self.connection,
            {
                "id": "EMP001",
                "chinese_name": "陳大文",
                "base_salary": 6000,
                "custom_formula": "X * 1.5 + BASE",
            },
        )

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def test_export_employees_contains_headers_and_chinese_text(self):
        content = export_employees(self.connection)

        sheet = openpyxl.load_workbook(BytesIO(content)).active

        self.assertEqual(sheet["A1"].value, "id")
        self.assertEqual(sheet["B2"].value, "陳大文")

    def test_export_single_employee(self):
        content = export_employees(self.connection, "EMP001")

        sheet = openpyxl.load_workbook(BytesIO(content)).active

        self.assertEqual(sheet.max_row, 2)
        self.assertEqual(sheet["A2"].value, "EMP001")

    def test_export_payroll_month_contains_simple_table(self):
        create_payroll_input(
            self.connection,
            {
                "employee_id": "EMP001",
                "payroll_month": "2026-05",
                "x": 500,
            },
        )

        content = export_payroll_month(self.connection, "2026-05")
        sheet = openpyxl.load_workbook(BytesIO(content)).active

        self.assertEqual(sheet["A1"].value, "employee_id")
        self.assertEqual(sheet["C2"].value, "2026-05")
        self.assertEqual(sheet["D2"].value, 500)

    def test_import_payroll_inputs_reports_duplicate_without_confirm(self):
        create_payroll_input(
            self.connection,
            {
                "employee_id": "EMP001",
                "payroll_month": "2026-05",
                "x": 300,
            },
        )
        workbook = _build_import_workbook([["EMP001", "2026-05", 500, 0, 0, 0, 0, 0, 0, 1, 0, ""]])

        result = import_payroll_inputs(self.connection, workbook, confirm=False)

        self.assertEqual(result["imported_count"], 0)
        self.assertEqual(result["updated_count"], 0)
        self.assertEqual(result["errors"][0]["row"], 2)

    def test_import_payroll_inputs_updates_when_confirm_is_true(self):
        create_payroll_input(
            self.connection,
            {
                "employee_id": "EMP001",
                "payroll_month": "2026-05",
                "x": 300,
            },
        )
        workbook = _build_import_workbook([["EMP001", "2026-05", 500, 0, 0, 0, 0, 0, 0, 1, 0, ""]])

        result = import_payroll_inputs(self.connection, workbook, confirm=True)
        row = self.connection.execute(
            """
            SELECT x FROM payroll_inputs
            WHERE employee_id = ? AND payroll_month = ?
            """,
            ("EMP001", "2026-05"),
        ).fetchone()

        self.assertEqual(result["updated_count"], 1)
        self.assertEqual(row["x"], 500)


def _build_import_workbook(rows):
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.append(PAYROLL_IMPORT_HEADERS)
    for row in rows:
        sheet.append(row)
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


if __name__ == "__main__":
    unittest.main()
