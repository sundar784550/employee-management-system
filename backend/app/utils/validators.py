import re
from datetime import date, datetime

DEPARTMENTS = ["IT", "HR", "Finance", "Sales", "Marketing", "Operations"]
STATUSES = ["Active", "Inactive"]

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MOBILE_PATTERN = re.compile(r"^\d{10}$")

TEXT_FIELDS = [
    "employee_name",
    "email",
    "mobile_number",
    "department",
    "designation",
    "date_of_joining",
    "status",
]


def clean_employee_data(data):
    """Keep only the expected fields and trim extra spaces from text values."""
    cleaned = {}
    for field in TEXT_FIELDS:
        value = data.get(field, "")
        cleaned[field] = value.strip() if isinstance(value, str) else value
    cleaned["email"] = str(cleaned["email"] or "").lower()
    return cleaned


def validate_employee(data):
    """Check the employee fields. Returns a dictionary {field: error message}.

    An empty dictionary means the data is valid.
    """
    errors = {}

    if not data["employee_name"]:
        errors["employee_name"] = "Employee name is required"
    elif len(data["employee_name"]) > 100:
        errors["employee_name"] = "Employee name must be 100 characters or less"

    if not data["email"]:
        errors["email"] = "Email is required"
    elif not EMAIL_PATTERN.match(data["email"]) or len(data["email"]) > 150:
        errors["email"] = "Email is not valid"

    if not MOBILE_PATTERN.match(str(data["mobile_number"] or "")):
        errors["mobile_number"] = "Mobile number must contain exactly 10 digits"

    if data["department"] not in DEPARTMENTS:
        errors["department"] = "Department must be one of: " + ", ".join(DEPARTMENTS)

    if not data["designation"]:
        errors["designation"] = "Designation is required"
    elif len(data["designation"]) > 100:
        errors["designation"] = "Designation must be 100 characters or less"

    date_error = check_joining_date(data["date_of_joining"])
    if date_error:
        errors["date_of_joining"] = date_error

    if data["status"] not in STATUSES:
        errors["status"] = "Status must be Active or Inactive"

    return errors


def check_joining_date(value):
    """Return an error message if the date is missing, badly formatted or in the future."""
    if not value:
        return "Date of joining is required"
    try:
        joining_date = datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        return "Date of joining must be in YYYY-MM-DD format"
    if joining_date > date.today():
        return "Date of joining cannot be in the future"
    return None
