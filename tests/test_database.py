import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.app.database import init_db


class DatabaseTest(unittest.TestCase):
    def test_init_db_creates_required_tables(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "payroll.sqlite3"

            init_db(db_path)

            connection = sqlite3.connect(db_path)
            try:
                rows = connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
            finally:
                connection.close()

        table_names = {row[0] for row in rows}
        self.assertTrue(
            {
                "employees",
                "salary_templates",
                "payroll_inputs",
                "payroll_results",
                "loans",
            }.issubset(table_names)
        )


if __name__ == "__main__":
    unittest.main()
