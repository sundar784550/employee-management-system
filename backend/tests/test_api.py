"""Functional tests for the Employee Management API.

These tests use the real MySQL database, so:
  1. Run database/employee_management.sql first (it creates the sample data).
  2. Check that backend/.env has the correct database settings.
  3. From the backend folder run:  python -m unittest tests.test_api -v

Every employee created by a test is deleted again at the end of that test.
"""
import unittest
import uuid
from datetime import date, timedelta

from app import create_app


class EmployeeApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = create_app().test_client()
        login = cls.client.post("/auth/login", json={"username": "admin", "password": "admin123"})
        cls.headers = {"Authorization": "Bearer " + login.get_json()["data"]["token"]}

    def setUp(self):
        self.created_ids = []

    def tearDown(self):
        for employee_id in self.created_ids:
            self.client.delete(f"/employees/{employee_id}", headers=self.headers)

    # ---------- helpers ----------

    def employee_data(self, **changes):
        """A valid employee with a unique email. Pass keyword arguments to change fields."""
        data = {
            "employee_name": "Test Person",
            "email": f"test.{uuid.uuid4().hex[:10]}@example.com",
            "mobile_number": "9000000001",
            "department": "IT",
            "designation": "Tester",
            "date_of_joining": "2023-01-15",
            "status": "Active",
        }
        data.update(changes)
        return data

    def create(self, **changes):
        response = self.client.post("/employees", json=self.employee_data(**changes), headers=self.headers)
        if response.status_code == 201:
            self.created_ids.append(response.get_json()["data"]["id"])
        return response

    # ---------- the 12 required test cases ----------

    def test_01_create_employee_successfully(self):
        response = self.create()
        body = response.get_json()
        self.assertEqual(response.status_code, 201)
        self.assertTrue(body["success"])
        self.assertEqual(body["message"], "Employee created successfully")
        self.assertGreaterEqual(body["data"]["id"], 101)

    def test_02_create_employee_with_missing_name(self):
        response = self.create(employee_name="")
        self.assertEqual(response.status_code, 400)
        self.assertIn("employee_name", response.get_json()["errors"])

    def test_03_create_employee_with_invalid_email(self):
        response = self.create(email="not-an-email")
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.get_json()["errors"])

    def test_04_create_employee_with_duplicate_email(self):
        first = self.create()
        email = first.get_json()["data"]["email"]
        second = self.create(email=email)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(second.get_json()["message"], "Email already exists")

    def test_05_create_employee_with_invalid_mobile_number(self):
        for bad_number in ["12345", "98765432101", "98765abcde", ""]:
            with self.subTest(mobile_number=bad_number):
                response = self.create(mobile_number=bad_number)
                self.assertEqual(response.status_code, 400)
                self.assertIn("mobile_number", response.get_json()["errors"])

    def test_06_create_employee_with_future_joining_date(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        response = self.create(date_of_joining=tomorrow)
        self.assertEqual(response.status_code, 400)
        self.assertIn("date_of_joining", response.get_json()["errors"])

    def test_07_retrieve_all_employees(self):
        response = self.client.get("/employees", headers=self.headers)
        data = response.get_json()["data"]
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(data["total"], 12)
        self.assertGreater(len(data["employees"]), 0)

    def test_08_retrieve_employee_by_id(self):
        employee_id = self.create(employee_name="Find Me").get_json()["data"]["id"]
        response = self.client.get(f"/employees/{employee_id}", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["data"]["employee_name"], "Find Me")

    def test_09_update_employee_details(self):
        created = self.create().get_json()["data"]
        changed = self.employee_data(
            employee_name="Updated Name", email=created["email"],
            department="Finance", status="Inactive",
        )
        response = self.client.put(f"/employees/{created['id']}", json=changed, headers=self.headers)
        data = response.get_json()["data"]
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["employee_name"], "Updated Name")
        self.assertEqual(data["department"], "Finance")
        self.assertEqual(data["status"], "Inactive")

    def test_10_delete_employee_successfully(self):
        employee_id = self.create().get_json()["data"]["id"]
        response = self.client.delete(f"/employees/{employee_id}", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        after = self.client.get(f"/employees/{employee_id}", headers=self.headers)
        self.assertEqual(after.status_code, 404)

    def test_11_retrieve_non_existing_employee(self):
        response = self.client.get("/employees/999999", headers=self.headers)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()["message"], "Employee not found")

    def test_12_search_employee_by_name_or_department(self):
        by_name = self.client.get("/employees?search=Arun", headers=self.headers).get_json()["data"]
        names = [employee["employee_name"] for employee in by_name["employees"]]
        self.assertIn("Arun Kumar", names)

        by_department = self.client.get("/employees?search=Finance", headers=self.headers).get_json()["data"]
        self.assertGreater(by_department["total"], 0)
        for employee in by_department["employees"]:
            self.assertEqual(employee["department"], "Finance")

    # ---------- extra tests ----------

    def test_13_update_to_another_employees_email_is_rejected(self):
        first = self.create().get_json()["data"]
        second = self.create().get_json()["data"]
        changed = self.employee_data(email=first["email"])
        response = self.client.put(f"/employees/{second['id']}", json=changed, headers=self.headers)
        self.assertEqual(response.status_code, 409)

    def test_14_update_and_delete_non_existing_employee(self):
        update = self.client.put("/employees/999999", json=self.employee_data(), headers=self.headers)
        delete = self.client.delete("/employees/999999", headers=self.headers)
        self.assertEqual(update.status_code, 404)
        self.assertEqual(delete.status_code, 404)

    def test_15_invalid_department_and_status_are_rejected(self):
        self.assertEqual(self.create(department="Space").status_code, 400)
        self.assertEqual(self.create(status="Retired").status_code, 400)

    def test_16_pagination_and_sorting(self):
        page = self.client.get(
            "/employees?page=1&page_size=3&sort_by=employee_name&sort_order=desc", headers=self.headers
        ).get_json()["data"]
        names = [employee["employee_name"] for employee in page["employees"]]
        self.assertEqual(len(names), 3)
        self.assertEqual(names, sorted(names, reverse=True))

    def test_17_dashboard_statistics(self):
        data = self.client.get("/employees/stats", headers=self.headers).get_json()["data"]
        self.assertEqual(data["total"], data["active"] + data["inactive"])
        self.assertEqual(data["total"], sum(item["count"] for item in data["departments"]))

    def test_18_csv_export(self):
        response = self.client.get("/employees/export", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)
        first_line = response.get_data(as_text=True).splitlines()[0]
        self.assertTrue(first_line.startswith("id,employee_name,email"))

    def test_19_login_and_protected_routes(self):
        wrong = self.client.post("/auth/login", json={"username": "admin", "password": "wrong"})
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(self.client.get("/employees").status_code, 401)
        self.assertEqual(
            self.client.get("/employees", headers={"Authorization": "Bearer fake"}).status_code, 401
        )

    def test_20_sql_injection_text_is_treated_as_plain_text(self):
        response = self.client.get("/employees?search=' OR '1'='1", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["data"]["total"], 0)


if __name__ == "__main__":
    unittest.main()
