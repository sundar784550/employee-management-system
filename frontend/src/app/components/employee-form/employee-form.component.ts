import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';

import { DEPARTMENTS, EmployeeFormData } from '../../models/employee.model';
import { EmployeeService } from '../../services/employee.service';
import { NotificationService } from '../../services/notification.service';
import { getErrorMessage } from '../../utils/error-message';
import { getTodayAsText, notFutureDateValidator } from '../../utils/date.validator';

const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

// One form used for both "Add Employee" (/employees/add)
// and "Edit Employee" (/employees/edit/:id)
@Component({
  selector: 'app-employee-form',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './employee-form.component.html',
})
export class EmployeeFormComponent implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly employeeService = inject(EmployeeService);
  private readonly notificationService = inject(NotificationService);

  protected readonly departments = DEPARTMENTS;
  protected readonly today = getTodayAsText();

  protected readonly employeeForm = inject(FormBuilder).nonNullable.group({
    employee_name: ['', [Validators.required, Validators.maxLength(100)]],
    email: ['', [Validators.required, Validators.pattern(EMAIL_PATTERN), Validators.maxLength(150)]],
    mobile_number: ['', [Validators.required, Validators.pattern(/^\d{10}$/)]],
    department: ['', Validators.required],
    designation: ['', [Validators.required, Validators.maxLength(100)]],
    date_of_joining: ['', [Validators.required, notFutureDateValidator]],
    status: ['Active', [Validators.required, Validators.pattern(/^(Active|Inactive)$/)]],
  });

  protected employeeId: number | null = null;
  protected readonly loading = signal(false); // loading the employee we are editing
  protected readonly saving = signal(false);

  protected get isEditMode(): boolean {
    return this.employeeId !== null;
  }

  ngOnInit(): void {
    const idFromUrl = this.route.snapshot.paramMap.get('id');
    if (idFromUrl !== null) {
      this.employeeId = Number(idFromUrl);
      this.loadEmployee(this.employeeId);
    }
  }

  private loadEmployee(id: number): void {
    this.loading.set(true);
    this.employeeService.getEmployee(id).subscribe({
      next: (response) => {
        const { id: _id, ...formValues } = response.data;
        this.employeeForm.patchValue(formValues);
        this.loading.set(false);
      },
      error: (error) => {
        this.notificationService.showError(getErrorMessage(error));
        this.router.navigate(['/employees']);
      },
    });
  }

  // True when the field was touched and has the given validation error
  protected hasError(fieldName: string, errorName: string): boolean {
    const field = this.employeeForm.get(fieldName);
    return !!field && field.touched && field.hasError(errorName);
  }

  protected isInvalid(fieldName: string): boolean {
    const field = this.employeeForm.get(fieldName);
    return !!field && field.touched && field.invalid;
  }

  protected submit(): void {
    if (this.employeeForm.invalid) {
      this.employeeForm.markAllAsTouched();
      return;
    }

    const employee: EmployeeFormData = this.employeeForm.getRawValue() as EmployeeFormData;
    employee.email = employee.email.trim().toLowerCase();

    this.saving.set(true);
    const request =
      this.employeeId === null
        ? this.employeeService.createEmployee(employee)
        : this.employeeService.updateEmployee(this.employeeId, employee);

    request.subscribe({
      next: (response) => {
        this.notificationService.showSuccess(response.message);
        this.router.navigate(['/employees']);
      },
      error: (error: HttpErrorResponse) => {
        this.saving.set(false);
        if (error.status === 409) {
          // Email already used by someone else: show the message under the email field
          this.employeeForm.controls.email.setErrors({ duplicate: true });
          this.employeeForm.controls.email.markAsTouched();
        } else {
          this.notificationService.showError(getErrorMessage(error));
        }
      },
    });
  }
}
