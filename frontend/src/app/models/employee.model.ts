export type EmployeeStatus = 'Active' | 'Inactive';

export interface Employee {
  id: number;
  employee_name: string;
  email: string;
  mobile_number: string;
  department: string;
  designation: string;
  date_of_joining: string;
  status: EmployeeStatus;
}

export type EmployeeFormData = Omit<Employee, 'id'>;

export interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
}

export interface EmployeeListData {
  employees: Employee[];
  total: number;
  page: number;
  page_size: number;
}

export interface EmployeeQuery {
  search: string;
  sort_by: string;
  sort_order: 'asc' | 'desc';
  page: number;
  page_size: number;
}

export interface DepartmentCount {
  department: string;
  count: number;
}

export interface DashboardStats {
  total: number;
  active: number;
  inactive: number;
  departments: DepartmentCount[];
}

export const DEPARTMENTS = ['IT', 'HR', 'Finance', 'Sales', 'Marketing', 'Operations'];
