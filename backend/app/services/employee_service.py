from app.database import execute, fetch_all, fetch_one

EMPLOYEE_COLUMNS = (
    "id, employee_name, email, mobile_number, department, "
    "designation, date_of_joining, status"
)

# Only these columns can be used for sorting. The user's text is never put
# into the SQL directly, which keeps the query safe from SQL injection.
SORTABLE_COLUMNS = {
    "id": "id",
    "employee_name": "employee_name",
    "email": "email",
    "department": "department",
    "designation": "designation",
    "date_of_joining": "date_of_joining",
    "status": "status",
}


def format_employee(row):
    """Convert a database row into a JSON-friendly dictionary."""
    if row is None:
        return None
    employee = dict(row)
    employee["date_of_joining"] = employee["date_of_joining"].isoformat()
    return employee


def build_search_filter(search):
    """Return the WHERE part of the SQL and its parameters."""
    if not search:
        return "", []
    pattern = f"%{search}%"
    return "WHERE employee_name LIKE %s OR department LIKE %s", [pattern, pattern]


def build_order_by(sort_by, sort_order):
    column = SORTABLE_COLUMNS.get(sort_by, "id")
    direction = "DESC" if str(sort_order).lower() == "desc" else "ASC"
    return f"ORDER BY {column} {direction}"


def get_employees(search="", sort_by="id", sort_order="asc", page=1, page_size=10):
    """Return one page of employees and the total number of matching employees."""
    where_clause, params = build_search_filter(search)
    order_clause = build_order_by(sort_by, sort_order)

    count_row = fetch_one(f"SELECT COUNT(*) AS total FROM employees {where_clause}", params)
    offset = (page - 1) * page_size
    rows = fetch_all(
        f"SELECT {EMPLOYEE_COLUMNS} FROM employees {where_clause} "
        f"{order_clause} LIMIT %s OFFSET %s",
        params + [page_size, offset],
    )
    return [format_employee(row) for row in rows], count_row["total"]


def get_all_employees_for_export(search="", sort_by="id", sort_order="asc"):
    """Return every matching employee (no paging). Used for the CSV export."""
    where_clause, params = build_search_filter(search)
    order_clause = build_order_by(sort_by, sort_order)
    rows = fetch_all(
        f"SELECT {EMPLOYEE_COLUMNS} FROM employees {where_clause} {order_clause}", params
    )
    return [format_employee(row) for row in rows]


def get_employee_by_id(employee_id):
    row = fetch_one(
        f"SELECT {EMPLOYEE_COLUMNS} FROM employees WHERE id = %s", (employee_id,)
    )
    return format_employee(row)


def email_exists(email, exclude_id=0):
    """True if another employee already uses this email."""
    row = fetch_one(
        "SELECT id FROM employees WHERE email = %s AND id != %s", (email, exclude_id)
    )
    return row is not None


def create_employee(data):
    """Insert a new employee and return it (with the generated ID)."""
    new_id, _ = execute(
        "INSERT INTO employees "
        "(employee_name, email, mobile_number, department, designation, "
        "date_of_joining, status) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (
            data["employee_name"],
            data["email"],
            data["mobile_number"],
            data["department"],
            data["designation"],
            data["date_of_joining"],
            data["status"],
        ),
    )
    return get_employee_by_id(new_id)


def update_employee(employee_id, data):
    """Update an employee and return the new values."""
    execute(
        "UPDATE employees SET employee_name = %s, email = %s, mobile_number = %s, "
        "department = %s, designation = %s, date_of_joining = %s, status = %s "
        "WHERE id = %s",
        (
            data["employee_name"],
            data["email"],
            data["mobile_number"],
            data["department"],
            data["designation"],
            data["date_of_joining"],
            data["status"],
            employee_id,
        ),
    )
    return get_employee_by_id(employee_id)


def delete_employee(employee_id):
    """Delete an employee. Returns True if a row was deleted."""
    _, deleted_rows = execute("DELETE FROM employees WHERE id = %s", (employee_id,))
    return deleted_rows > 0


def get_dashboard_stats():
    """Counts for the dashboard cards and the department-wise list."""
    totals = fetch_one(
        "SELECT COUNT(*) AS total, "
        "COALESCE(SUM(status = 'Active'), 0) AS active, "
        "COALESCE(SUM(status = 'Inactive'), 0) AS inactive "
        "FROM employees"
    )
    departments = fetch_all(
        "SELECT department, COUNT(*) AS count FROM employees "
        "GROUP BY department ORDER BY count DESC, department"
    )
    return {
        "total": int(totals["total"]),
        "active": int(totals["active"]),
        "inactive": int(totals["inactive"]),
        "departments": departments,
    }
