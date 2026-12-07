import { AbstractControl, ValidationErrors } from '@angular/forms';

// Today's date as YYYY-MM-DD in the user's own time zone
export function getTodayAsText(): string {
  const today = new Date();
  const month = String(today.getMonth() + 1).padStart(2, '0');
  const day = String(today.getDate()).padStart(2, '0');
  return `${today.getFullYear()}-${month}-${day}`;
}

// Form validator: the date must not be later than today.
// Dates in YYYY-MM-DD format can be compared as plain text.
export function notFutureDateValidator(control: AbstractControl): ValidationErrors | null {
  const value = control.value as string;
  return value && value > getTodayAsText() ? { futureDate: true } : null;
}
