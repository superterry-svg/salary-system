CREATE TABLE IF NOT EXISTS salary_templates (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    formula TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS employees (
    id TEXT PRIMARY KEY,
    chinese_name TEXT NOT NULL,
    english_name TEXT NOT NULL DEFAULT '',
    job_type TEXT NOT NULL DEFAULT '',
    base_salary REAL NOT NULL DEFAULT 0,
    template_id TEXT,
    custom_formula TEXT NOT NULL DEFAULT '',
    rate_type TEXT NOT NULL DEFAULT '',
    hire_date TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Active' CHECK (status IN ('Active', 'Inactive')),
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (template_id) REFERENCES salary_templates(id)
        ON UPDATE CASCADE
        ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS payroll_inputs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id TEXT NOT NULL,
    payroll_month TEXT NOT NULL,
    x REAL NOT NULL DEFAULT 0,
    ot REAL NOT NULL DEFAULT 0,
    bonus REAL NOT NULL DEFAULT 0,
    night REAL NOT NULL DEFAULT 0,
    loan REAL NOT NULL DEFAULT 0,
    late REAL NOT NULL DEFAULT 0,
    holiday REAL NOT NULL DEFAULT 0,
    rate REAL NOT NULL DEFAULT 1,
    extra REAL NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (employee_id, payroll_month),
    FOREIGN KEY (employee_id) REFERENCES employees(id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS payroll_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    payroll_input_id INTEGER NOT NULL UNIQUE,
    employee_id TEXT NOT NULL,
    payroll_month TEXT NOT NULL,
    formula_used TEXT NOT NULL,
    input_snapshot TEXT NOT NULL,
    result_amount REAL NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (payroll_input_id) REFERENCES payroll_inputs(id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id TEXT NOT NULL,
    loan_date TEXT NOT NULL,
    amount REAL NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    is_deducted INTEGER NOT NULL DEFAULT 0 CHECK (is_deducted IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

