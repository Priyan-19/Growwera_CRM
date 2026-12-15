# Technical Requirements Document (TRD)
## Unified Agency Management System — Agency CRM

**Version:** 1.0  
**Status:** Draft — Technology decisions consolidated

---

## 1. Technical Overview

The CRM will use a modular monolith architecture with Django as the backend framework.

The application exposes two API interfaces:
- REST API using Django REST Framework.
- GraphQL using Strawberry GraphQL.

Both API interfaces share the same domain services, authorization rules, validation, and PostgreSQL database.

The frontend will initially be a React web application. Flutter applications will be developed later using the same backend APIs.

## 2. Finalized Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python |
| Backend framework | Django |
| REST API | Django REST Framework |
| GraphQL | Strawberry GraphQL |
| Frontend | React |
| Frontend language | TypeScript |
| Frontend build tool | Vite |
| CSS framework | Tailwind CSS |
| UI components | shadcn/ui |
| Database | PostgreSQL |
| ORM | Django ORM |
| Database migrations | Django Migrations |
| Authentication | Django Authentication |
| JWT option | Simple JWT |
| Background processing | Celery |
| Cache / broker | Redis |
| REST API documentation | drf-spectacular / OpenAPI |
| Testing | pytest + pytest-django |
| File storage | S3-compatible object storage |
| Mobile development | Flutter + Dart |
| Containerization | Docker |

Package versions must be selected and pinned after compatibility verification during project initialization.

## 3. Architecture Decision

**Selected architecture: Modular Monolith**

The backend will be one Django application divided into independent domain-oriented apps.

Microservices are not required for the current scale and would introduce unnecessary deployment and operational complexity.

### Architecture Diagram

```text
             React Web Application
                       |
                       |
              API Communication
                       |
             Django Backend
                       |
             +---------+---------+
             |                   |
          REST API            GraphQL API
             |                   |
             +---------+---------+
                       |
               Shared Service Layer
                       |
              Domain Django Apps
                       |
                   Django ORM
                       |
                  PostgreSQL

             Celery Background Workers
                       |
                     Redis
                       |
            Email / Notifications /
              Scheduled Operations

             Object Storage
                       |
                 File Service
```

## 4. API Architecture

### 4.1 REST API

Use REST for:
- Authentication.
- User management.
- CRUD operations.
- Lead conversion.
- Sales actions.
- Proposal acceptance.
- Invoice issue.
- Payment recording.
- Payment allocation.
- File upload and download.
- Webhooks and integrations.
- Operations requiring explicit transaction handling.

Base path:

`/api/v1/`

### 4.2 GraphQL

Use GraphQL for flexible data retrieval and related-data queries.

Suitable use cases:
- Dashboard aggregation.
- Customer 360-degree view.
- Project details.
- Sales pipeline summaries.
- Related customer services.
- Reports with flexible field selection.

Proposed library: Strawberry GraphQL.

Proposed endpoint:

`/graphql/`

GraphQL must implement:
- Query depth limits.
- Query complexity limits.
- Pagination.
- Authorization.
- Efficient ORM fetching.
- N+1 prevention.
- Rate limiting.

### 4.3 Shared Business Logic

REST views and GraphQL resolvers must call the same backend service functions.

Example:

```text
REST endpoint
     |
     v
LeadConversionService
     |
     v
PostgreSQL transaction

GraphQL mutation (if provided)
     |
     v
LeadConversionService
     |
     v
PostgreSQL transaction
```

Do not implement business rules independently in REST and GraphQL.

Financial commands should preferably use explicit REST endpoints.

## 5. Django Backend Structure

```text
backend/
│
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── apps/
│   ├── accounts/
│   ├── users/
│   ├── company/
│   ├── dashboard/
│   ├── leads/
│   ├── customers/
│   ├── contacts/
│   ├── sales/
│   ├── services/
│   ├── projects/
│   ├── tasks/
│   ├── employees/
│   ├── finance/
│   ├── communication/
│   ├── documents/
│   ├── notifications/
│   ├── reports/
│   └── audit/
│
├── graphql_api/
│   ├── schema.py
│   ├── queries/
│   ├── mutations/
│   └── types/
│
├── common/
│   ├── permissions/
│   ├── exceptions/
│   ├── pagination/
│   └── utilities/
│
├── tests/
│
├── manage.py
└── pyproject.toml
```

### Django app responsibilities

| App | Responsibility |
|---|---|
| accounts | Login, logout, token/session management |
| users | User model, roles, permissions |
| company | Company profile and settings |
| dashboard | Dashboard data aggregation |
| leads | Lead management and conversion |
| customers | Customer management |
| contacts | Contact management |
| sales | Deals, quotations, proposals, contracts |
| services | Service catalog and customer services |
| projects | Projects, milestones, templates |
| tasks | Unified tasks, assignments, comments |
| employees | Employee records and HR operations |
| finance | Invoices, payments, expenses |
| communication | Activities, notes, tickets |
| documents | File metadata and attachment relationships |
| notifications | In-app and email notifications |
| reports | Reporting and exports |
| audit | Audit events and history |

## 6. Backend Coding Responsibilities

A typical Django feature app:

```text
leads/
├── models.py
├── serializers.py
├── views.py
├── urls.py
├── services.py
├── permissions.py
├── filters.py
├── tests/
└── admin.py
```

Responsibilities:

| File | Responsibility |
|---|---|
| models.py | Database models and relationships |
| serializers.py | REST validation and serialization |
| views.py | HTTP request handling |
| services.py | Business logic and transactions |
| permissions.py | Authorization |
| filters.py | Search and filtering |
| tests/ | Automated tests |
| admin.py | Internal Django Admin configuration |

Complex business logic must not be placed entirely inside views or serializers.

## 7. Frontend Structure

```text
frontend/
│
├── src/
│   ├── app/
│   ├── routes/
│   ├── layouts/
│   ├── components/
│   ├── features/
│   │   ├── dashboard/
│   │   ├── leads/
│   │   ├── customers/
│   │   ├── sales/
│   │   ├── services/
│   │   ├── projects/
│   │   ├── tasks/
│   │   ├── employees/
│   │   ├── finance/
│   │   └── settings/
│   ├── api/
│   ├── graphql/
│   ├── hooks/
│   ├── types/
│   └── utils/
│
└── package.json
```

Requirements:
- Feature-based organization.
- TypeScript types for API data.
- Centralized REST client.
- Centralized GraphQL client.
- Common error handling.
- Reusable form and table components.
- Route-level permission-aware navigation.
- No hardcoded business metrics.
- Backend remains the authority for permissions and validation.

## 8. Database Technology and Standards

Database: PostgreSQL.

ORM: Django ORM.

Migration system: Django Migrations.

Flyway is not part of the selected stack.

### Database standards

- UUID primary keys recommended.
- Foreign keys.
- Appropriate unique constraints.
- Check constraints for business rules.
- `created_at` and `updated_at`.
- Soft deletion/archive where appropriate.
- Index frequently queried fields.
- Decimal types for monetary values.
- Timezone-aware date/time handling.
- Audit history for sensitive changes.
- Avoid using JSON fields as a replacement for relational tables.

## 9. Logical Database Tables

### 9.1 Identity and company

- users
- roles
- permissions
- user_roles
- role_permissions
- company_settings
- audit_logs
- notification_preferences
- invoice_sequences
- tax_rates
- integrations

Django's built-in Groups and Permissions may cover part of RBAC. The final choice between built-in permissions, custom tables, or a hybrid approach remains to be finalized.

### 9.2 CRM

- leads
- lead_sources
- lead_services
- lead_conversions
- customers
- contacts
- customer_addresses
- activities
- activity_links

### 9.3 Sales

- deals
- quotations
- quotation_items
- proposals
- proposal_items
- contracts

### 9.4 Services

- service_categories
- services
- service_prices
- customer_services
- service_subscriptions
- billing schedules

`service_prices` may be unnecessary in the first release if simple default pricing is sufficient.

### 9.5 Projects and tasks

- projects
- project_members
- project_milestones
- project_templates
- project_template_tasks
- tasks
- task_assignments
- task_comments
- time_entries
- files
- attachment relationships

### 9.6 Employees

- employees
- departments
- attendance
- leave_requests
- employee_documents
- salary_records

Salary records are a later-stage, restricted capability.

### 9.7 Finance

- invoices
- invoice_items
- payments
- payment_allocations
- expenses
- expense_categories
- credit_notes
- refunds
- recurring_invoices

### 9.8 Communication and support

- activities
- activity_links
- notes
- tickets
- ticket_messages
- notifications
- notification_preferences

## 10. Important Database Relationships

```text
User 1 ---- 0..1 Employee

User * ---- * Role
Role * ---- * Permission

Lead 1 ---- * Activities
Lead * ---- * Services

Lead 1 ---- 0..1 LeadConversion

Customer 1 ---- * Contacts
Customer 1 ---- * Deals
Customer 1 ---- * CustomerServices
Customer 1 ---- * Projects
Customer 1 ---- * Invoices
Customer 1 ---- * Activities
Customer 1 ---- * Tickets

Deal 1 ---- * Quotations
Deal 1 ---- * Proposals
Deal 0..1 ---- 1 Contract

CustomerService * ---- 1 Service
CustomerService * ---- 1 Customer

Project 1 ---- * Milestones
Project 1 ---- * Tasks
Project * ---- * ProjectMembers

Task 1 ---- * TaskComments
Task 1 ---- * TaskAssignments
Task 1 ---- * TimeEntries

Invoice 1 ---- * InvoiceItems
Payment * ---- * Invoice through PaymentAllocations

Ticket 1 ---- * TicketMessages
```

This is a logical relationship diagram. Field types, exact cardinalities, and deletion behavior require a detailed ERD before migrations.

## 11. Critical Data Model Decisions

### Customer and Contact

- Customer represents the organization or individual.
- Contact represents a person associated with a customer.
- A customer can have multiple contacts.

### Service and Customer Service

- Service is a reusable catalog entry.
- Customer service represents a purchased service.
- Subscription information is separate from the catalog.

### Deal and Lead Conversion

- A deal can begin against a lead.
- After conversion, the deal can be associated with the customer.
- Conversion history must be preserved.
- Conversion must be transactional and idempotent.

### Task Relationships

- A task may belong to a project.
- A task may belong to a milestone.
- A task may be related to another permitted business record.
- A task may also exist independently.

Use explicit relationships or a carefully designed generic relationship approach. Do not store arbitrary entity IDs without validating the referenced entity.

### Invoice and Payment

- Invoice contains invoice items.
- Payment records received money.
- Payment allocation links payments to invoices.
- Multiple payments can be applied to one invoice.
- One payment may be allocated across multiple invoices if supported.
- Invoice items preserve historical commercial details.

### Activities and Attachments

A canonical activity table is preferred over creating separate activity tables for every module.

Django ContentTypes can support generic relationships, but generic relations do not provide ordinary database foreign-key integrity to every target. Explicit relationship tables may be preferable for important links.

## 12. Background Processing

Selected technology:
- Celery.
- Redis.

Potential background tasks:
- Email sending.
- Follow-up reminders.
- Invoice reminders.
- Renewal reminders.
- Notification delivery.
- Report exports.
- Scheduled recurring invoice preparation.
- File processing.

Requirements:
- Idempotent jobs.
- Retry handling.
- Failure logging.
- Notifications dispatched after database commit.
- Redis must not become the source of truth for business records.

## 13. File Storage

Use S3-compatible object storage or an equivalent managed file-storage service.

PostgreSQL stores:
- File name.
- MIME type.
- File size.
- Storage key.
- Related entity.
- Uploader.
- Upload timestamp.

File bytes are stored outside the relational database.

Exact storage provider remains TBD.

## 14. API Documentation

Use drf-spectacular to generate OpenAPI documentation for REST endpoints.

GraphQL schema must be maintained and documented.

API requirements:
- Versioning.
- Pagination.
- Filtering.
- Search.
- Sorting.
- Validation.
- Standard error handling.
- Consistent response structures.
- Correct HTTP status codes.
- Authorization.
- No sensitive information in API responses.

## 15. Testing Strategy

Use pytest and pytest-django.

Backend tests:
- Model tests.
- Constraint tests.
- Service tests.
- REST API tests.
- GraphQL tests.
- Authorization tests.
- Transaction tests.
- Payment and invoice tests.
- Lead conversion tests.
- File access tests.

Frontend tests:
- Component tests.
- Form validation tests.
- Route tests.
- API integration tests.
- User workflow tests.

System tests:
- End-to-end tests.
- Backup and restoration.
- Deployment smoke tests.
- Performance tests.

Tests must be developed alongside each module.

## 16. Deployment Requirements

- Docker-based environment.
- Separate development and production settings.
- Environment-based configuration.
- Secret management.
- PostgreSQL backups.
- HTTPS.
- Secure object storage.
- Application logging.
- Health checks.
- Worker monitoring.
- Tested database restoration.

Cloud provider and production topology remain TBD.

## 17. Development Phases

1. Project foundation.
2. Authentication and users.
3. Roles and permissions.
4. Company settings.
5. REST and GraphQL foundation.
6. Leads and activities.
7. Customers and contacts.
8. Sales and services.
9. Projects and tasks.
10. Finance.
11. Employees and HR.
12. Communication and documents.
13. Dashboard and reports.
14. Security and production hardening.
15. Flutter mobile applications after web stabilization.

## 18. Pending Technical Decisions

- Exact dependency versions.
- Final GraphQL configuration.
- Browser authentication transport.
- RBAC implementation strategy.
- File storage provider.
- Hosting provider.
- Monitoring provider.
- Email provider.
- WhatsApp provider.
- Payment gateway.
- Final ERD and field-level schema.
- Performance targets.
- Backup RPO and RTO.
