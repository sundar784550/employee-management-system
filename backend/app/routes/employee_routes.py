import csv
import io

from flask import Blueprint, Response, request

from app.services import employee_service
from app.utils.auth import login_required
from app.utils.responses import error_response, success_response
from app.utils.validators import clean_employee_data, validate_employee

employee_bp = Blueprint("employees", __name__, url_prefix="/employees")

MAX_PAGE_SIZE = 100


def read_and_validate_body():
    """Read the JSON body and validate it.

    Returns (cleaned_data, error_response). Exactly one of them is None.
    """
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None, error_response("Request body must be valid JSON", 400)

    data = clean_employee_data(body)
    errors = validate_employee(data)
    if errors:
        message = "; ".join(errors.values())
        return None, error_response(message, 400, errors)
    return data, None


@employee_bp.get("")
@login_required
def list_employees():
    search = request.args.get("search", "").strip()
    sort_by = request.args.get("sort_by", "id")
    sort_order = request.args.get("sort_order", "asc")
    page = max(request.args.get("page", 1, type=int), 1)
    page_size = min(max(request.args.get("page_size", 10, type=int), 1), MAX_PAGE_SIZE)

    employees, total = employee_service.get_employees(
        search, sort_by, sort_order, page, page_size
    )
    data = {"employees": employees, "total": total, "page": page, "page_size": page_size}
    return success_response("Employees retrieved successfully", data)


@employee_bp.get("/stats")
@login_required
def dashboard_stats():
    return success_response("Statistics retrieved successfully", employee_service.get_dashboard_stats())


@employee_bp.get("/export")
@login_required
def export_employees_csv():
    employees = employee_service.get_all_employees_for_export(
        request.args.get("search", "").strip(),
        request.args.get("sort_by", "id"),
        request.args.get("sort_order", "asc"),
    )

    output = io.StringIO()
    columns = [
        "id", "employee_name", "email", "mobile_number",
        "department", "designation", "date_of_joining", "status",
    ]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows(employees)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=employees.csv"},
    )


@employee_bp.get("/<int:employee_id>")
@login_required
def get_employee(employee_id):
    employee = employee_service.get_employee_by_id(employee_id)
    if employee is None:
        return error_response("Employee not found", 404)
    return success_response("Employee retrieved successfully", employee)


@employee_bp.post("")
@login_required
def create_employee():
    data, error = read_and_validate_body()
    if error:
        return error

    if employee_service.email_exists(data["email"]):
        return error_response("Email already exists", 409)

    employee = employee_service.create_employee(data)
    return success_response("Employee created successfully", employee, 201)


@employee_bp.put("/<int:employee_id>")
@login_required
def update_employee(employee_id):
    if employee_service.get_employee_by_id(employee_id) is None:
        return error_response("Employee not found", 404)

    data, error = read_and_validate_body()
    if error:
        return error

    if employee_service.email_exists(data["email"], exclude_id=employee_id):
        return error_response("Email already exists", 409)

    employee = employee_service.update_employee(employee_id, data)
    return success_response("Employee updated successfully", employee)


@employee_bp.delete("/<int:employee_id>")
@login_required
def delete_employee(employee_id):
    if not employee_service.delete_employee(employee_id):
        return error_response("Employee not found", 404)
    return success_response("Employee deleted successfully")
