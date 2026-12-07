# Employee Management System

A full stack web application to manage employee records: add, view, edit, delete and search employees, with a dashboard, login, pagination, sorting and CSV export.

Built for the *Full Stack Development Assignment – Employee Management System*.

| Layer | Technology |
|---|---|
| Frontend | Angular 22 (standalone components), TypeScript, Reactive Forms, HttpClient, Angular Router, Bootstrap 5 |
| Backend | Python, Flask, Flask-CORS, mysql-connector-python, python-dotenv |
| Database | MySQL |
| API testing | Postman (collection included) |
| Version control | Git / GitHub |

## Features

**Required**
- Add, view, edit and delete employees
- Confirmation dialog before an employee is deleted
- Search by employee name or department
- Employee ID is generated automatically (starts at 101)
- Validation on both the frontend (Angular) and the backend (Flask)
- Duplicate emails are rejected
- Postman collection, database script and 12+ functional test cases

**Bonus (all implemented)**
- Login and logout (the whole app and API are protected)
- Pagination and sorting (click a column heading)
- Export employees to CSV
- Responsive layout for mobile devices
- Dashboard with total / active / inactive counts and department-wise counts

## Project structure

```
employee-management-system/
├── backend/
│   ├── app/
│   │   ├── __init__.py              # creates the Flask app, CORS, error handlers
│   │   ├── config.py                # reads settings from the .env file
│   │   ├── database.py              # MySQL connection + small query helpers
│   │   ├── routes/
│   │   │   ├── employee_routes.py   # /employees endpoints (HTTP only)
│   │   │   └── auth_routes.py       # /auth/login and /auth/logout
│   │   ├── services/
│   │   │   ├── employee_service.py  # all employee SQL queries
│   │   │   └── auth_service.py      # checks username and password
│   │   └── utils/
│   │       ├── validators.py        # validation rules
│   │       ├── responses.py         # consistent JSON responses
│   │       └── auth.py              # login token + @login_required
│   ├── tests/test_api.py            # 20 automated API tests
│   ├── run.py                       # starts the server
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── src/app/
│       ├── components/
│       │   ├── layout/              # sidebar + top bar
│       │   ├── login/
│       │   ├── dashboard/
│       │   ├── employee-list/       # table, search, sort, paging, delete dialog
│       │   ├── employee-form/       # one form for Add and Edit
│       │   └── employee-details/
│       ├── services/                # employee, auth, notification services
│       ├── models/employee.model.ts
│       ├── interceptors/            # adds the login token to every request
│       ├── guards/                  # blocks pages when not logged in
│       ├── utils/                   # date validator, error message helper
│       ├── app.routes.ts
│       └── app.config.ts
├── database/employee_management.sql # database, tables and sample data
├── postman/employee-management-api.json
├── screenshots/
└── README.md
```

## Prerequisites

- **Python 3.10 or newer** – check with `python --version`
- **Node.js 22.22 or newer** (Angular 22 requirement) – check with `node --version`
- **MySQL 8** (MariaDB 10.5+ also works) with a user that can create databases
- **Git**
- **Postman** (optional, for the API collection)

## 1. Database setup

From the project root:

```bash
mysql -u root -p < database/employee_management.sql
```

This creates the `employee_management` database, the `employees` and `users` tables, 12 sample employees and a login user.

> Warning: the script starts with `DROP TABLE IF EXISTS`, so running it again resets the data.

**Login for the app:** username `admin`, password `admin123`.

## 2. Backend setup (Flask)

```bash
cd backend

# create and activate a virtual environment
python -m venv venv
source venv/bin/activate          # macOS / Linux
venv\Scripts\activate             # Windows (Command Prompt or PowerShell)

# install the packages
pip install -r requirements.txt

# create your settings file
cp .env.example .env              # macOS / Linux
copy .env.example .env            # Windows
```

Open `backend/.env` and put in your own MySQL password:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=employee_management
SECRET_KEY=any-long-random-text
FRONTEND_URL=http://localhost:4200
FLASK_DEBUG=true
```

Start the server:

```bash
python run.py
```

The API now runs at **http://localhost:5000**. Quick check: open http://localhost:5000/employees in a browser – you should see `Please log in to continue` (this means the server works and is protected).

## 3. Frontend setup (Angular)

Open a **second terminal**:

```bash
cd frontend
npm install
npm start
```

Open **http://localhost:4200** and log in with `admin` / `admin123`.

If your backend does not run on `http://localhost:5000`, change the address in `frontend/src/app/services/api-url.ts`.

## API documentation

All endpoints except `/auth/login` need the header `Authorization: Bearer <token>`.

### Responses

```json
{ "success": true, "message": "Employee created successfully", "data": { } }
```

```json
{ "success": false, "message": "Email already exists" }
```

Validation errors (400) also contain an `errors` object with one message per field.

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Employee created |
| 400 | Validation error |
| 401 | Not logged in / wrong login |
| 404 | Employee not found |
| 409 | Email already exists |
| 500 | Server or database error |

### Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/login` | Log in. Body: `{"username","password"}`. Returns a token |
| POST | `/auth/logout` | Log out (the frontend deletes its token) |
| GET | `/employees` | Get employees (one page). Query options below |
| GET | `/employees/<id>` | Get one employee |
| POST | `/employees` | Create an employee |
| PUT | `/employees/<id>` | Update an employee (send all fields) |
| DELETE | `/employees/<id>` | Delete an employee |
| GET | `/employees/stats` | Totals and department-wise counts |
| GET | `/employees/export` | Download employees as a CSV file |

**Query options for `GET /employees` and `/employees/export`**

| Option | Example | Notes |
|---|---|---|
| `search` | `search=Finance` | Matches employee name or department |
| `sort_by` | `sort_by=employee_name` | `id`, `employee_name`, `email`, `department`, `designation`, `date_of_joining`, `status` |
| `sort_order` | `sort_order=desc` | `asc` (default) or `desc` |
| `page` | `page=2` | Default 1 (not used by export) |
| `page_size` | `page_size=10` | Default 10, maximum 100 (not used by export) |

`GET /employees` returns `data: { employees: [...], total, page, page_size }`.

**Create / update body**

```json
{
  "employee_name": "Asha Nair",
  "email": "asha.nair@example.com",
  "mobile_number": "9876501234",
  "department": "IT",
  "designation": "Developer",
  "date_of_joining": "2024-03-01",
  "status": "Active"
}
```

Allowed departments: `IT`, `HR`, `Finance`, `Sales`, `Marketing`, `Operations`.

### Validation rules

| Field | Rule |
|---|---|
| Employee name | Required, up to 100 characters |
| Email | Required, valid format, unique |
| Mobile number | Exactly 10 digits |
| Department | Must be one of the dropdown values |
| Designation | Required, up to 100 characters |
| Date of joining | Required, `YYYY-MM-DD`, not in the future |
| Status | `Active` or `Inactive` |

## Testing

### 1. Automated backend tests (20 tests)

The tests use the real database, so run the SQL script first and make sure `backend/.env` is correct. Then, from the `backend` folder with the virtual environment active:

```bash
python -m unittest tests.test_api -v
```

Each test removes any employee it creates.

### 2. Postman collection

1. Start the backend.
2. In Postman: **Import** → `postman/employee-management-api.json`.
3. Right-click the collection → **Run collection**. The first request logs in and stores the token automatically.

Optional, from the command line: `npx newman run postman/employee-management-api.json`.

### Functional test cases

| # | Test case | Expected result | Postman item / unit test |
|---|---|---|---|
| 1 | Create employee successfully | 201, employee returned with an ID | TC01 / `test_01` |
| 2 | Create employee with missing name | 400 | TC02 / `test_02` |
| 3 | Create employee with invalid email | 400 | TC03 / `test_03` |
| 4 | Create employee with duplicate email | 409 "Email already exists" | TC04 / `test_04` |
| 5 | Create employee with invalid mobile number | 400 | TC05 / `test_05` |
| 6 | Create employee with future joining date | 400 | TC06 / `test_06` |
| 7 | Retrieve all employees | 200, list + total | TC07 / `test_07` |
| 8 | Retrieve employee by ID | 200, correct employee | TC08 / `test_08` |
| 9 | Update employee details | 200, new values returned | TC09 / `test_09` |
| 10 | Delete employee successfully | 200, then the employee is gone | TC10 / `test_10` |
| 11 | Retrieve a non-existing employee | 404 "Employee not found" | TC11 / `test_11` |
| 12 | Search by name or department | 200, only matching employees | TC12a, TC12b / `test_12` |
| 13+ | Edit to another employee's email, invalid department/status, pagination and sorting, statistics, CSV export, login and protected routes, SQL-injection text | See the file | `test_13` – `test_20` |

### 3. Manual frontend checks

1. Log in, check the dashboard cards.
2. Employees → search "Finance", sort by clicking headings, move between pages.
3. Add Employee → submit empty form and see the messages under each field.
4. Enter an existing email (for example `arun.kumar@example.com`) → "Email already exists".
5. Create, edit and delete an employee (the delete dialog asks for confirmation).
6. Export CSV, then Logout.
7. Make the browser window narrow to see the mobile layout.

## How the application works (for your demo)

**Create:** the user fills the form in Angular (`employee-form`). Reactive Form validators check the data. `EmployeeService.createEmployee()` sends `POST /employees` with the login token (added by the interceptor). In Flask, `employee_routes.py` checks the token, `validators.py` validates the data, and `employee_service.py` checks that the email is unused and runs a parameterized `INSERT`. MySQL generates the ID. Flask answers with 201 and the new employee, and Angular shows a success message and goes back to the list.

**Read:** `employee-list` calls `GET /employees?search=&sort_by=&page=`. The service builds a `SELECT ... WHERE ... ORDER BY ... LIMIT ... OFFSET` query and returns one page plus the total count. Angular shows the table and the page buttons.

**Update:** the edit page loads the employee with `GET /employees/<id>`, fills the same form, and sends `PUT /employees/<id>`. The backend checks that the employee exists and that the email is not used by *another* employee, then runs an `UPDATE`.

**Delete:** the Delete button opens a confirmation dialog. Only after "Delete" is clicked does Angular send `DELETE /employees/<id>`. The list then reloads.

**Security notes**
- All SQL uses parameters (`%s`), so user input is never joined into SQL text. Sorting uses a fixed list of allowed column names.
- Passwords are stored as hashes (Werkzeug), not as plain text.
- Login tokens are signed with `SECRET_KEY` and expire after 8 hours. Logout deletes the token in the browser (tokens are not stored on the server).
- The database password lives in `.env`, which is listed in `.gitignore`.

## Screenshots

| Login | Dashboard |
|---|---|
| ![Login](screenshots/01-login.png) | ![Dashboard](screenshots/02-dashboard.png) |

**Employee list**

![Employee list](screenshots/03-employee-list.png)

**Form validation**

![Form validation](screenshots/04-form-validation.png)

**Delete confirmation**

![Delete confirmation](screenshots/05-delete-confirmation.png)

**Employee details**

![Employee details](screenshots/06-employee-details.png)

**Mobile layout**

| Menu | List |
|---|---|
| ![Mobile menu](screenshots/07-mobile-menu.png) | ![Mobile list](screenshots/08-mobile-list.png) |

## Putting the project on GitHub

```bash
git init
git add .
git commit -m "Employee Management System"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

`.gitignore` already excludes `.env`, `venv`, `node_modules` and build folders.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Access denied for user` | Check `DB_USER` and `DB_PASSWORD` in `backend/.env` |
| `Unknown database 'employee_management'` | Run the SQL script (step 1) |
| Browser shows "Cannot connect to the server" | Start the backend (`python run.py`) and check `api-url.ts` |
| CORS error in the browser console | `FRONTEND_URL` in `.env` must be exactly the address of the Angular app, e.g. `http://localhost:4200`. Restart Flask after changing it |
| Port 5000 already in use (macOS) | Turn off AirPlay Receiver, or change the port in `run.py` and `api-url.ts` |
| `ng` or `npm start` fails with a Node version error | Install Node.js 22.22 or newer |
| Login always fails | Run the SQL script again; the `users` table holds the `admin` user |

## Tested with

Python 3.13, Node.js 22, Angular 22, Flask 3.1, MariaDB 10.11 (MySQL-compatible). The SQL uses only standard MySQL syntax.
