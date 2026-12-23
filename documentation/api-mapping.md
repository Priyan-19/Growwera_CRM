# Growwera Agency CRM — API Mapping

Base URL (configurable per environment):
- **Android Emulator:** `http://10.0.2.2:8000/api/v1` (GraphQL: `http://10.0.2.2:8000/graphql/`)
- **Local / Physical Device / Production:** Configured via `--dart-define=API_BASE_URL=...` & `--dart-define=GRAPHQL_URL=...`

## Authentication & Session
| Feature | Method | Endpoint |
|---|---|---|
| CSRF Cookie | `GET` | `/auth/csrf/` |
| Login | `POST` | `/auth/login/` |
| TOTP Setup | `POST` | `/auth/totp/setup/` |
| TOTP Confirm | `POST` | `/auth/totp/confirm/` |
| TOTP Verify Login | `POST` | `/auth/totp/verify-login/` |
| TOTP Disable | `POST` | `/auth/totp/disable/` |
| Refresh Access Token | `POST` | `/auth/refresh/` |
| Current User | `GET` | `/auth/me/` |
| Logout | `POST` | `/auth/logout/` |

## Core Modules
| Module | Method | Endpoint |
|---|---|---|
| Dashboard | `GET` | `/dashboard/overview/` |
| Leads | `GET`, `POST` | `/leads/` |
| Lead Detail / Update | `GET`, `PATCH` | `/leads/{id}/` |
| Lead Convert | `POST` | `/leads/{id}/convert/` |
| Customers | `GET`, `POST` | `/customers/` |
| Customer 360 | `POST` | `/graphql/` (`customer(id: ID!)`) |
| Sales Deals | `GET`, `POST` | `/sales/deals/` |
| Sales Proposals | `GET`, `POST` | `/sales/proposals/` |
| Accept Proposal | `POST` | `/sales/proposals/{id}/accept/` |
| Services Catalog | `GET`, `POST` | `/services/` |
| Customer Services | `GET` | `/services/customer-services/` |
| Projects | `GET`, `POST` | `/projects/` |
| Tasks | `GET`, `POST` | `/tasks/` |
| Task Update | `PATCH` | `/tasks/{id}/` |
| Employees | `GET`, `POST` | `/employees/` |
| Invoices | `GET`, `POST` | `/finance/invoices/` |
| Issue Invoice | `POST` | `/finance/invoices/{id}/issue/` |
| Payments | `GET` | `/finance/payments/` |
| Activities | `GET`, `POST` | `/communication/activities/` |
| Documents | `GET`, `POST` | `/documents/` |
| Document Download | `GET` | `/documents/{id}/download/` |
| Reports | `GET` | `/reports/{reportName}/` |
| Users | `GET`, `POST` | `/users/` |
| User Update / Delete | `PATCH`, `DELETE` | `/users/{id}/` |
| Company Settings | `GET`, `PATCH` | `/company/settings/` |
| Notifications | `GET` | `/notifications/` |
| Mark Notification Read | `POST` | `/notifications/{id}/read/` |
