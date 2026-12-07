import { Routes } from '@angular/router';

import { DashboardComponent } from './components/dashboard/dashboard.component';
import { EmployeeDetailsComponent } from './components/employee-details/employee-details.component';
import { EmployeeFormComponent } from './components/employee-form/employee-form.component';
import { EmployeeListComponent } from './components/employee-list/employee-list.component';
import { LayoutComponent } from './components/layout/layout.component';
import { LoginComponent } from './components/login/login.component';
import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: 'login', component: LoginComponent, title: 'Login' },
  {
    // Every page inside the sidebar layout needs a login
    path: '',
    component: LayoutComponent,
    canActivate: [authGuard],
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'dashboard' },
      { path: 'dashboard', component: DashboardComponent, title: 'Dashboard' },
      { path: 'employees', component: EmployeeListComponent, title: 'Employees' },
      { path: 'employees/add', component: EmployeeFormComponent, title: 'Add Employee' },
      { path: 'employees/edit/:id', component: EmployeeFormComponent, title: 'Edit Employee' },
      { path: 'employees/:id', component: EmployeeDetailsComponent, title: 'Employee Details' },
    ],
  },
  { path: '**', redirectTo: '' },
];
