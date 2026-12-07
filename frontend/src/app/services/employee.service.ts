import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import {
  ApiResponse,
  DashboardStats,
  Employee,
  EmployeeFormData,
  EmployeeListData,
  EmployeeQuery,
} from '../models/employee.model';
import { API_BASE_URL } from './api-url';

@Injectable({ providedIn: 'root' })
export class EmployeeService {
  private readonly http = inject(HttpClient);
  private readonly employeesUrl = `${API_BASE_URL}/employees`;

  getEmployees(query: EmployeeQuery): Observable<ApiResponse<EmployeeListData>> {
    return this.http.get<ApiResponse<EmployeeListData>>(this.employeesUrl, {
      params: this.buildParams(query),
    });
  }

  getEmployee(id: number): Observable<ApiResponse<Employee>> {
    return this.http.get<ApiResponse<Employee>>(`${this.employeesUrl}/${id}`);
  }

  createEmployee(employee: EmployeeFormData): Observable<ApiResponse<Employee>> {
    return this.http.post<ApiResponse<Employee>>(this.employeesUrl, employee);
  }

  updateEmployee(id: number, employee: EmployeeFormData): Observable<ApiResponse<Employee>> {
    return this.http.put<ApiResponse<Employee>>(`${this.employeesUrl}/${id}`, employee);
  }

  deleteEmployee(id: number): Observable<ApiResponse<object>> {
    return this.http.delete<ApiResponse<object>>(`${this.employeesUrl}/${id}`);
  }

  getStats(): Observable<ApiResponse<DashboardStats>> {
    return this.http.get<ApiResponse<DashboardStats>>(`${this.employeesUrl}/stats`);
  }

  exportCsv(search: string, sortBy: string, sortOrder: string): Observable<Blob> {
    const params = this.buildParams({ search, sort_by: sortBy, sort_order: sortOrder });
    return this.http.get(`${this.employeesUrl}/export`, { params, responseType: 'blob' });
  }

  // Turns an object into ?key=value&key2=value2 (empty values are skipped)
  private buildParams(values: object): HttpParams {
    let params = new HttpParams();
    for (const [key, value] of Object.entries(values)) {
      if (value !== '') {
        params = params.set(key, String(value));
      }
    }
    return params;
  }
}
