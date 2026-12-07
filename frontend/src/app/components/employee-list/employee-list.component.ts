import { DatePipe } from '@angular/common';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { debounceTime, distinctUntilChanged } from 'rxjs';

import { Employee } from '../../models/employee.model';
import { EmployeeService } from '../../services/employee.service';
import { NotificationService } from '../../services/notification.service';
import { getErrorMessage } from '../../utils/error-message';

@Component({
  selector: 'app-employee-list',
  imports: [ReactiveFormsModule, RouterLink, DatePipe],
  templateUrl: './employee-list.component.html',
})
export class EmployeeListComponent implements OnInit {
  private readonly employeeService = inject(EmployeeService);
  private readonly notificationService = inject(NotificationService);

  protected readonly searchControl = new FormControl('', { nonNullable: true });
  protected readonly employees = signal<Employee[]>([]);
  protected readonly total = signal(0);
  protected readonly loading = signal(true);
  protected readonly errorMessage = signal('');

  protected readonly page = signal(1);
  protected readonly pageSize = 10;
  protected readonly sortBy = signal('id');
  protected readonly sortOrder = signal<'asc' | 'desc'>('asc');

  protected readonly employeeToDelete = signal<Employee | null>(null);
  protected readonly deleting = signal(false);

  protected readonly totalPages = computed(() => Math.max(1, Math.ceil(this.total() / this.pageSize)));
  protected readonly pageNumbers = computed(() =>
    Array.from({ length: this.totalPages() }, (_, index) => index + 1),
  );
  protected readonly firstShown = computed(() => (this.total() === 0 ? 0 : (this.page() - 1) * this.pageSize + 1));
  protected readonly lastShown = computed(() => Math.min(this.page() * this.pageSize, this.total()));

  constructor() {
    this.searchControl.valueChanges
      .pipe(debounceTime(300), distinctUntilChanged(), takeUntilDestroyed())
      .subscribe(() => {
        this.page.set(1);
        this.loadEmployees();
      });
  }

  ngOnInit(): void {
    this.loadEmployees();
  }

  protected loadEmployees(): void {
    this.loading.set(true);
    this.errorMessage.set('');

    this.employeeService
      .getEmployees({
        search: this.searchControl.value.trim(),
        sort_by: this.sortBy(),
        sort_order: this.sortOrder(),
        page: this.page(),
        page_size: this.pageSize,
      })
      .subscribe({
        next: (response) => {
          this.employees.set(response.data.employees);
          this.total.set(response.data.total);
          this.loading.set(false);
        },
        error: (error) => {
          this.errorMessage.set(getErrorMessage(error));
          this.loading.set(false);
        },
      });
  }

  protected changeSort(column: string): void {
    if (this.sortBy() === column) {
      this.sortOrder.update((order) => (order === 'asc' ? 'desc' : 'asc'));
    } else {
      this.sortBy.set(column);
      this.sortOrder.set('asc');
    }
    this.page.set(1);
    this.loadEmployees();
  }

  protected sortArrow(column: string): string {
    if (this.sortBy() !== column) {
      return '';
    }
    return this.sortOrder() === 'asc' ? '▲' : '▼';
  }

  protected goToPage(page: number): void {
    if (page < 1 || page > this.totalPages() || page === this.page()) {
      return;
    }
    this.page.set(page);
    this.loadEmployees();
  }

  protected askToDelete(employee: Employee): void {
    this.employeeToDelete.set(employee);
  }

  protected cancelDelete(): void {
    if (!this.deleting()) {
      this.employeeToDelete.set(null);
    }
  }

  protected confirmDelete(): void {
    const employee = this.employeeToDelete();
    if (!employee) {
      return;
    }

    this.deleting.set(true);
    this.employeeService.deleteEmployee(employee.id).subscribe({
      next: (response) => {
        this.notificationService.showSuccess(response.message);
        this.deleting.set(false);
        this.employeeToDelete.set(null);
        if (this.employees().length === 1 && this.page() > 1) {
          this.page.update((page) => page - 1);
        }
        this.loadEmployees();
      },
      error: (error) => {
        this.notificationService.showError(getErrorMessage(error));
        this.deleting.set(false);
        this.employeeToDelete.set(null);
      },
    });
  }

  protected exportCsv(): void {
    this.employeeService
      .exportCsv(this.searchControl.value.trim(), this.sortBy(), this.sortOrder())
      .subscribe({
        next: (file) => this.downloadFile(file, 'employees.csv'),
        error: (error) => this.notificationService.showError(getErrorMessage(error)),
      });
  }

  private downloadFile(file: Blob, fileName: string): void {
    const url = URL.createObjectURL(file);
    const link = document.createElement('a');
    link.href = url;
    link.download = fileName;
    link.click();
    URL.revokeObjectURL(url);
  }
}
