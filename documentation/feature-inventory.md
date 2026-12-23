# Growwera Agency CRM — Feature Inventory

This inventory maps every feature in the existing web application (`frontend/` + `backend/`) to its mobile equivalent in `mobile/`.

## 1. Authentication & Security
- **Email + Password Sign In** (`/api/v1/auth/login/`)
- **Mandatory TOTP 2FA Enrollment** for `OWNER` and `ADMIN` roles (`/api/v1/auth/totp/setup/`, `/api/v1/auth/totp/confirm/`) with QR code + copyable manual secret
- **TOTP 2FA Login Verification** (`/api/v1/auth/totp/verify-login/`)
- **Optional TOTP 2FA Enable/Disable** in Settings for `EMPLOYEE` and `CLIENT` (`/api/v1/auth/totp/disable/`)
- **Session Persistence & Silent Refresh** (`/api/v1/auth/refresh/`, `/api/v1/auth/me/`, `/api/v1/auth/csrf/`)
- **Sign Out** (`/api/v1/auth/logout/`)
- **Role-Based Access Control (RBAC)** (`OWNER`, `ADMIN`, `EMPLOYEE`, `CLIENT` + granular `permissions` array)

## 2. Overview & Analytics
- **Dashboard** (`/api/v1/dashboard/overview/`, `/api/v1/reports/monthly-revenue/`):
  - Date-range filter (`date_from`, `date_to`)
  - 4 Primary KPI cards (Invoiced Revenue, Received Payments, Leads/Customers, Projects/Tasks)
  - Lead Pipeline by Stage bar chart
  - Project Status donut/breakdown chart
  - Monthly Revenue vs Collections chart
  - Financial Breakdown chart
  - Recent Activities feed
- **Reports & Analytics** (`/api/v1/reports/<report_name>/`):
  - 8 reports: `lead-sources`, `sales-pipeline`, `monthly-revenue`, `revenue-by-customer`, `expenses`, `outstanding-payments`, `project-completion`, `renewals`
  - Date filters + visual chart + tabular rows + CSV export download

## 3. CRM & Revenue
- **Leads** (`/api/v1/leads/`): Search, status filter, create lead, inline status update, detail inspector, convert lead to customer (`/convert/`)
- **Customers** (`/api/v1/customers/` + GraphQL Customer 360): Search, create customer, Customer 360 tabbed view (Overview, Contacts, Services, Projects, Invoices)
- **Sales** (`/api/v1/sales/deals/`, `/api/v1/sales/proposals/`): Deals pipeline list + create deal, Proposals list + accept proposal (`/accept/`)
- **Services** (`/api/v1/services/`, `/api/v1/services/customer-services/`): Service catalog + create service, Active customer services list

## 4. Delivery & Team
- **Projects** (`/api/v1/projects/`): Project list, create project, milestone & deliverable inspector
- **Tasks** (`/api/v1/tasks/`): List & Board (Kanban) views, create task with priority & due date, update task status
- **Employees** (`/api/v1/employees/`): Directory list + add employee record

## 5. Operations
- **Finance** (`/api/v1/finance/invoices/`, `/api/v1/finance/payments/`): Invoices list, create invoice, issue draft invoice (`/issue/`), payments list
- **Communication & Documents** (`/api/v1/communication/activities/`, `/api/v1/documents/`): Log activity (`CALL`, `EMAIL`, `MEETING`, `NOTE`, `FOLLOW_UP`), upload/download documents
- **Users & Access** (`/api/v1/users/`): Search, role filter, create user (`EMPLOYEE`, `ADMIN`, `CLIENT` for `OWNER`; `EMPLOYEE` for `ADMIN`), activate/deactivate, delete inactive user
- **Settings** (`/api/v1/company/settings/`): Company profile, currency, timezone, GSTIN, invoice prefix + Two-Factor Authentication (TOTP) management
- **Notifications** (`/api/v1/notifications/`): Unread badge, list, mark as read (`/read/`)
