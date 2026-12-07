-- Employee Management System - database script
-- Run with:  mysql -u root -p < database/employee_management.sql

CREATE DATABASE IF NOT EXISTS employee_management;
USE employee_management;

-- Start fresh so the script can be re-run safely
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS users;

CREATE TABLE employees (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    employee_name   VARCHAR(100) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    mobile_number   VARCHAR(10)  NOT NULL,
    department      VARCHAR(100) NOT NULL,
    designation     VARCHAR(100) NOT NULL,
    date_of_joining DATE         NOT NULL,
    status          ENUM('Active', 'Inactive') NOT NULL DEFAULT 'Active',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) AUTO_INCREMENT = 101;  -- first employee gets ID 101, as in the assignment's sample UI

-- Used by the optional login feature.
-- Passwords are stored as hashes, never as plain text.
CREATE TABLE users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample login: username = admin, password = admin123 (change it for real use)
INSERT INTO users (username, password_hash) VALUES
('admin', 'pbkdf2:sha256:1000000$8zP5qlg9kufsqnSR$03b189b05850dd1a71f53bc3fc39213ce47ee6cc862950fb827d6821b0fb0a13');

INSERT INTO employees
    (employee_name, email, mobile_number, department, designation, date_of_joining, status)
VALUES
('Arun Kumar',    'arun.kumar@example.com',    '9876543210', 'IT',        'Software Engineer',    '2022-01-10', 'Active'),
('Priya Sharma',  'priya.sharma@example.com',  '9876543211', 'HR',        'HR Manager',           '2021-06-15', 'Active'),
('Kumar Raj',     'kumar.raj@example.com',     '9876543212', 'Finance',   'Accountant',           '2020-03-01', 'Inactive'),
('Divya Menon',   'divya.menon@example.com',   '9876543213', 'IT',        'QA Engineer',          '2023-02-20', 'Active'),
('Rahul Verma',   'rahul.verma@example.com',   '9876543214', 'Sales',     'Sales Executive',      '2022-09-05', 'Active'),
('Sneha Iyer',    'sneha.iyer@example.com',    '9876543215', 'Marketing', 'Marketing Analyst',    '2021-11-18', 'Active'),
('Vikram Singh',  'vikram.singh@example.com',  '9876543216', 'Operations','Operations Lead',      '2019-07-22', 'Active'),
('Anita Das',     'anita.das@example.com',     '9876543217', 'Finance',   'Finance Manager',      '2018-04-12', 'Inactive'),
('Karthik Nair',  'karthik.nair@example.com',  '9876543218', 'IT',        'DevOps Engineer',      '2023-08-01', 'Active'),
('Meena Pillai',  'meena.pillai@example.com',  '9876543219', 'HR',        'Recruiter',            '2024-01-15', 'Active'),
('Suresh Babu',   'suresh.babu@example.com',   '9876543220', 'Sales',     'Sales Manager',        '2017-10-30', 'Active'),
('Lakshmi Rao',   'lakshmi.rao@example.com',   '9876543221', 'Marketing', 'Content Writer',       '2024-05-06', 'Inactive');

-- Quick check
SELECT COUNT(*) AS total_employees FROM employees;
