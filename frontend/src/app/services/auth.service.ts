import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';

import { ApiResponse } from '../models/employee.model';
import { API_BASE_URL } from './api-url';

interface LoginData {
  token: string;
  username: string;
}

const TOKEN_KEY = 'ems_token';
const USERNAME_KEY = 'ems_username';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);

  private readonly token = signal<string | null>(localStorage.getItem(TOKEN_KEY));
  readonly username = signal<string>(localStorage.getItem(USERNAME_KEY) ?? '');
  readonly isLoggedIn = computed(() => this.token() !== null);

  login(username: string, password: string): Observable<ApiResponse<LoginData>> {
    return this.http
      .post<ApiResponse<LoginData>>(`${API_BASE_URL}/auth/login`, { username, password })
      .pipe(tap((response) => this.saveSession(response.data)));
  }

  logout(): void {
    this.http.post(`${API_BASE_URL}/auth/logout`, {}).subscribe({ error: () => undefined });
    this.clearSession();
    this.router.navigate(['/login']);
  }

  getToken(): string | null {
    return this.token();
  }

  clearSession(): void {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USERNAME_KEY);
    this.token.set(null);
    this.username.set('');
  }

  private saveSession(data: LoginData): void {
    localStorage.setItem(TOKEN_KEY, data.token);
    localStorage.setItem(USERNAME_KEY, data.username);
    this.token.set(data.token);
    this.username.set(data.username);
  }
}
