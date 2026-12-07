import { Injectable, signal } from '@angular/core';

export interface Notification {
  type: 'success' | 'error';
  text: string;
}

@Injectable({ providedIn: 'root' })
export class NotificationService {
  readonly notification = signal<Notification | null>(null);
  private timerId: ReturnType<typeof setTimeout> | undefined;

  showSuccess(text: string): void {
    this.show({ type: 'success', text });
  }

  showError(text: string): void {
    this.show({ type: 'error', text });
  }

  clear(): void {
    this.notification.set(null);
  }

  private show(notification: Notification): void {
    clearTimeout(this.timerId);
    this.notification.set(notification);
    this.timerId = setTimeout(() => this.clear(), 4000);
  }
}
