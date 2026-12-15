export type UserRole = "OWNER" | "ADMIN" | "EMPLOYEE" | "CLIENT";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  totp_enabled?: boolean;
  totp_required?: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  access: string;
  refresh: string;
  user: User;
}
