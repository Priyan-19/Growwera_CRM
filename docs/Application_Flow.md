# Application Flow
## Frontend UI/UX, Backend Architecture, API Specifications and Database Schema

**Version:** 1.0  
**Status:** Draft — Consolidated Application Design

---

## 1. Application Overview

The CRM is a centralized agency management application.

Initial application:
- React web frontend.
- Django backend.
- REST API.
- GraphQL API.
- PostgreSQL database.

Future application:
- Flutter Android app.
- Flutter iOS app.
- Both consuming the same backend APIs.

The backend is a modular monolith.

## 2. Main Application Modules

1. Dashboard.
2. Leads.
3. Customers.
4. Sales.
5. Services.
6. Projects.
7. Tasks.
8. Employees.
9. Finance.
10. Communication and Support.
11. Reports.
12. Settings and Administration.

## 3. Frontend UI/UX Design

### 3.1 Design Direction

The interface should feel like a professionally designed business application rather than a generic dashboard template.

Design principles:
- Clean and practical.
- Human-designed appearance.
- Consistent typography.
- Clear information hierarchy.
- Sharp or low-radius edges.
- Avoid excessive rounded cards and controls.
- Avoid unnecessary decoration.
- Prioritize readable tables and forms.
- Maintain consistent spacing and visual components.

### 3.2 Proposed Application Layout

```text
+---------------------------------------------------------+
| Logo / Company     Search     Notifications   Profile  |
+-------------------+-------------------------------------+
|                   |                                     |
| Dashboard         |                                     |
| Leads             |                                     |
| Customers         |           Main Content              |
| Sales             |                                     |
| Services          |                                     |
| Projects          |                                     |
| Tasks             |                                     |
| Employees         |                                     |
| Finance           |                                     |
| Communication     |                                     |
| Reports           |                                     |
| Settings          |                                     |
|                   |                                     |
+-------------------+-------------------------------------+
```

This is a logical layout proposal. Exact sidebar behavior, navigation density, and wireframes remain to be finalized.

### 3.3 Navigation Rules

- Display only authorized modules.
- Use predictable navigation.
- Use page titles and breadcrumbs.
- Support global search where implemented.
- Provide notifications and account controls.
- Support responsive browser layouts.

### 3.4 Interaction Rules

- Inline form validation.
- Clear error messages.
- Clear success feedback.
- Loading states.
- Empty states.
- Confirmation for destructive actions.
- Pagination for large lists.
- Search and filters.
- Keyboard accessibility.
- Visible focus states.

## 4. Authentication and Initial Navigation Flow

```text
Application Open
       |
       v
Check Authentication
       |
       +------ Not Authenticated ------> Login
       |                                  |
       |                                  v
       |                           Backend Authentication
       |                                  |
       |                                  v
       |                           Load User Profile
       |                                  |
       +----------------------------------+
                                          |
                                          v
                                Load Permissions
                                          |
                                          v
                                Application Dashboard
```

After login:
1. Authenticate user.
2. Load user profile.
3. Load permitted roles and actions.
4. Load company settings.
5. Render authorized navigation.
6. Load dashboard information.

The exact browser token/cookie strategy remains pending.

## 5. Dashboard Flow

Dashboard components:
- Total leads.
- New leads.
- Active customers.
- Active projects.
- Completed projects.
- Revenue.
- Outstanding payments.
- Overdue invoices.
- Pending tasks.
- Overdue tasks.
- Follow-up reminders.
- Sales pipeline.
- Project status.
- Recent activities.

Flow:

```text
Dashboard Open
      |
      v
Request Dashboard Data
      |
      v
Backend Permission Check
      |
      v
Query PostgreSQL
      |
      v
Aggregate Authorized Data
      |
      v
Return Dashboard Response
      |
      v
Render Cards, Charts and Lists
```

Dashboard requirements:
- Real database values.
- Date filters.
- Permission-aware data.
- Navigation to filtered records.
- Separate invoiced amounts from collected payments.

## 6. Lead Management Flow

### Lead List

Display:
- Lead name.
- Company.
- Contact.
- Source.
- Interested service.
- Budget.
- Priority.
- Status.
- Assigned user.
- Follow-up date.

Features:
- Search.
- Filtering.
- Sorting.
- Pagination.
- Create lead.
- Export where supported.

### Lead Detail

Sections:
- Overview.
- Contact details.
- Interested services.
- Notes.
- Activities.
- Follow-ups.
- Deal information.
- Conversion information.

### Lead Lifecycle

```text
New Lead
   |
   v
Contacted
   |
   v
Qualified
   |
   v
Proposal Sent
   |
   v
Negotiation
   |
   +------ Lost
   |
   v
Won
   |
   v
Convert Lead
   |
   v
Create / Link Customer
   |
   v
Preserve Lead History
```

Lead conversion must be executed through a backend service and database transaction.

## 7. Customer Management Flow

```text
Customer List
     |
     v
Select Customer
     |
     v
Customer 360 Profile
     |
     +--> Overview
     |
     +--> Contacts
     |
     +--> Services
     |
     +--> Deals
     |
     +--> Projects
     |
     +--> Invoices
     |
     +--> Payments
     |
     +--> Activities
     |
     +--> Documents
     |
     +--> Support
```

A customer can have multiple contacts, services, projects, invoices, and activities.

## 8. Sales Management Flow

```text
Lead / Customer
       |
       v
Create Deal
       |
       v
Select Services
       |
       v
Configure Pricing
       |
       v
Prepare Quotation / Proposal
       |
       v
Send to Customer
       |
       v
Track Status
       |
       +------ Rejected
       |
       v
Accepted
       |
       v
Mark Deal Won
       |
       v
Create Contract / Customer Service
       |
       v
Create Project if Required
```

Sales requirements:
- Service selection.
- Quantity.
- Pricing.
- Discounts.
- Taxes.
- Proposal version.
- Acceptance status.
- Contract details.
- Historical price snapshots.

## 9. Service Management Flow

### Service Catalog

Admin manages:
- Service name.
- Category.
- Description.
- Default price.
- Billing type.
- Delivery estimate.
- Deliverables.
- Status.

### Purchased Service

```text
Service Catalog
      |
      v
Selected in Deal
      |
      v
Deal Accepted
      |
      v
Customer Service Created
      |
      v
Billing / Subscription Details
      |
      v
Project Creation if Applicable
```

A catalog service is not the same as a purchased customer service.

## 10. Project Management Flow

```text
Customer / Accepted Deal
          |
          v
Create Project
          |
          v
Choose Project Template (Optional)
          |
          v
Review Template Tasks
          |
          v
Create Milestones
          |
          v
Create Tasks
          |
          v
Assign Team
          |
          v
Track Work
          |
          v
Submit Deliverables
          |
          v
Review / Approval
          |
          +------ Changes Requested
          |              |
          |              v
          |          Continue Work
          |
          v
Complete Project
```

Project detail sections:
- Overview.
- Milestones.
- Tasks.
- Team.
- Kanban.
- Calendar.
- Files.
- Time entries.
- Comments.
- Activity.
- Review and approval.

## 11. Task Management Flow

One unified task system must support:
- Project tasks.
- Milestone tasks.
- Lead follow-ups.
- Customer follow-ups.
- Invoice follow-ups.
- Internal tasks.

Task fields:
- Title.
- Description.
- Assignee.
- Creator.
- Priority.
- Status.
- Start date.
- Due date.
- Related entity.

Task views:
- My Tasks.
- All Authorized Tasks.
- List.
- Kanban.
- Calendar.

Tasks can exist without a project.

## 12. Employee Management Flow

```text
Employee List
      |
      v
Create Employee
      |
      v
Assign Department and Designation
      |
      v
Link User Account (Optional)
      |
      v
Manage Assignments
      |
      v
Attendance / Leave / Timesheets
```

Creating an employee must not automatically create a user account.

Salary records and sensitive HR details require restricted access.

## 13. Finance Management Flow

### Invoice

```text
Accepted Deal / Customer Service / Milestone
                     |
                     v
                Create Invoice
                     |
                     v
              Add Invoice Items
                     |
                     v
             Calculate Taxes/Total
                     |
                     v
                Issue Invoice
                     |
                     v
              Record Payment(s)
                     |
                     v
              Allocate Payments
                     |
                     v
             Update Invoice Balance
```

### Payment Requirements

- Multiple partial payments per invoice.
- Payment receipts separate from invoice records.
- Payment allocation records.
- Optional allocation of one payment across multiple invoices.
- Correct outstanding balance.
- Payment history.
- Refund and credit-note support in a later phase.

Money must use PostgreSQL `NUMERIC/DECIMAL`.

## 14. Communication and Support Flow

Activity types:
- Call.
- Email.
- Meeting.
- Note.
- Follow-up.
- Approval.
- Status change.

Support flow:

```text
Create Ticket
     |
     v
Assign Priority
     |
     v
Assign User
     |
     v
Add Messages
     |
     v
Update Status
     |
     v
Resolve / Close
```

Email integration and WhatsApp integration are future enhancements.

## 15. Reports Flow

1. Select report.
2. Select date range.
3. Apply filters.
4. Backend validates permissions.
5. Query authorized data.
6. Generate report.
7. Display results.
8. Export CSV/PDF where supported.

Long-running reports should be processed asynchronously.

## 16. Backend Architecture

```text
React Frontend
      |
      v
API Layer
      |
      +-------------------+
      |                   |
      v                   v
  REST API             GraphQL API
      |                   |
      +---------+---------+
                |
                v
       Authentication
                |
                v
       Authorization
                |
                v
       Validation Layer
                |
                v
       Shared Service Layer
                |
                v
          Django ORM
                |
                v
           PostgreSQL
```

Backend responsibilities:

| Layer | Responsibility |
|---|---|
| API | Request and response handling |
| Authentication | Verify user identity |
| Authorization | Check permissions |
| Serializer/Input | Validate incoming data |
| Service | Execute business workflows |
| Query layer | Retrieve and aggregate data |
| ORM | Database operations |
| Database | Persist and constrain records |
| Audit | Record important actions |
| Celery | Background work |

## 17. REST API Specification

Base path:

`/api/v1/`

### Authentication

```text
POST /auth/login/
POST /auth/logout/
POST /auth/refresh/
GET  /auth/me/
```

### Users

```text
GET    /users/
POST   /users/
GET    /users/{id}/
PATCH  /users/{id}/
```

### Dashboard

```text
GET /dashboard/overview/
GET /dashboard/widgets/
```

### Leads

```text
GET    /leads/
POST   /leads/
GET    /leads/{id}/
PATCH  /leads/{id}/
POST   /leads/{id}/convert/
```

### Customers

```text
GET    /customers/
POST   /customers/
GET    /customers/{id}/
PATCH  /customers/{id}/
```

### Contacts

```text
GET    /contacts/
POST   /contacts/
GET    /contacts/{id}/
PATCH  /contacts/{id}/
```

### Sales

```text
GET  /deals/
POST /deals/

GET  /quotations/
POST /quotations/

GET  /proposals/
POST /proposals/

GET  /contracts/
POST /contracts/
```

### Services

```text
GET    /services/
POST   /services/
PATCH  /services/{id}/

GET    /customer-services/
POST   /customer-services/
```

### Projects

```text
GET    /projects/
POST   /projects/
GET    /projects/{id}/
PATCH  /projects/{id}/

GET    /projects/{id}/milestones/
POST   /projects/{id}/milestones/
```

### Tasks

```text
GET    /tasks/
POST   /tasks/
GET    /tasks/{id}/
PATCH  /tasks/{id}/

GET    /tasks/{id}/comments/
POST   /tasks/{id}/comments/
```

### Employees

```text
GET  /employees/
POST /employees/

GET  /departments/
POST /departments/

GET  /attendance/
POST /attendance/

GET  /leaves/
POST /leaves/
```

### Finance

```text
GET  /invoices/
POST /invoices/

POST /invoices/{id}/issue/

GET  /payments/
POST /payments/

POST /payments/{id}/allocations/

GET  /expenses/
POST /expenses/
```

### Communication and Documents

```text
GET  /activities/
POST /activities/

GET  /tickets/
POST /tickets/

GET  /tickets/{id}/messages/
POST /tickets/{id}/messages/

GET  /documents/
POST /documents/
GET  /documents/{id}/download/
```

### Reports and Notifications

```text
GET  /reports/{report_name}/
POST /reports/exports/

GET  /notifications/
POST /notifications/{id}/read/
```

These routes are proposed API contracts. Exact request/response fields and status codes must be finalized in OpenAPI.

## 18. GraphQL Specification

Proposed endpoint:

`/graphql/`

GraphQL is intended for flexible queries involving related information.

Suggested queries:

```text
dashboardOverview
customer(id)
project(id)
salesPipeline(filters)
reportSummary(filters)
```

Illustrative query:

```graphql
query CustomerOverview($id: ID!) {
  customer(id: $id) {
    id
    name
    contacts {
      id
      name
      email
    }
    services {
      id
      name
      status
    }
    projects {
      id
      name
      status
    }
    invoices {
      id
      invoiceNumber
      status
      outstandingAmount
    }
  }
}
```

GraphQL mutations must use the same backend services and authorization rules as REST.

High-impact financial operations should use explicit controlled commands.

## 19. Database Schema Inventory

### Identity

```text
users
roles
permissions
user_roles
role_permissions
company_settings
audit_logs
```

### CRM

```text
leads
lead_sources
lead_services
lead_conversions
customers
contacts
customer_addresses
activities
activity_links
```

### Sales

```text
deals
quotations
quotation_items
proposals
proposal_items
contracts
```

### Services

```text
service_categories
services
service_prices
customer_services
service_subscriptions
```

### Projects and Tasks

```text
projects
project_members
project_milestones
project_templates
project_template_tasks
tasks
task_assignments
task_comments
time_entries
files
```

### Employees

```text
employees
departments
attendance
leave_requests
employee_documents
salary_records
```

### Finance

```text
invoices
invoice_items
payments
payment_allocations
expenses
expense_categories
credit_notes
refunds
recurring_invoices
```

### Communication

```text
activities
activity_links
notes
tickets
ticket_messages
notifications
notification_preferences
```

### Settings

```text
company_settings
tax_rates
invoice_sequences
integrations
audit_logs
```

## 20. Database Design Rules

1. UUID primary keys are recommended.
2. Use foreign keys.
3. Use unique and check constraints.
4. Use `created_at` and `updated_at`.
5. Use archive/soft-delete where appropriate.
6. Index common filters and relationships.
7. Use decimal values for money.
8. Use Django migrations.
9. Preserve historical invoice and proposal snapshots.
10. Use payment allocation records.
11. Preserve lead conversion history.
12. Use a unified task system.
13. Keep customer services separate from service catalog records.
14. Use audit history for important changes.

## 21. Critical Backend Workflows

### Lead conversion
- Validate lead status.
- Check permissions.
- Prevent duplicate conversion.
- Create/link customer.
- Preserve lead history.
- Record conversion actor and timestamp.
- Execute in a database transaction.

### Proposal acceptance
- Validate proposal state and version.
- Record acceptance.
- Update deal status.
- Create contract/service/project according to configured rules.

### Payment
- Validate invoice and payment.
- Record receipt.
- Create allocations.
- Recalculate balance.
- Prevent invalid duplicate allocation.
- Commit transaction.

### Project templates
- Preview template.
- Confirm application.
- Create milestones and tasks.
- Prevent duplicate creation on retry.

## 22. Background Jobs

Celery + Redis will handle:
- Follow-up reminders.
- Invoice reminders.
- Renewal reminders.
- Email delivery.
- Notification delivery.
- Report exports.
- Recurring invoice preparation.

Jobs must be retry-safe and idempotent.

## 23. Development and Verification Flow

For each module:

1. Confirm requirements.
2. Design database models.
3. Create migrations.
4. Implement service layer.
5. Implement REST/GraphQL interfaces.
6. Implement permissions.
7. Write backend tests.
8. Build React screens.
9. Connect frontend to APIs.
10. Write frontend/integration tests.
11. Verify through the web interface and API documentation.
12. Review database integrity and audit history.

Do not automatically populate production data or create sample business records without explicit approval.

## 24. Future Mobile Flow

After the web application is stable:

```text
Flutter Android App
        |
        v
Shared Backend APIs
        |
        v
Django Application
        |
        v
PostgreSQL

Flutter iOS App
        |
        v
Shared Backend APIs
```

Mobile applications must not introduce a separate business logic implementation.
