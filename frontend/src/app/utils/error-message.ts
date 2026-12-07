import { HttpErrorResponse } from '@angular/common/http';

// Picks a readable message out of a failed HTTP request
export function getErrorMessage(error: unknown): string {
  if (error instanceof HttpErrorResponse) {
    if (error.status === 0) {
      return 'Cannot connect to the server. Please check that the backend is running.';
    }
    if (error.error && typeof error.error.message === 'string') {
      return error.error.message;
    }
  }
  return 'Something went wrong. Please try again.';
}
