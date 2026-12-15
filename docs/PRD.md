# Product Requirements Document (PRD)
## Unified Agency Management System — Agency CRM

**Version:** 1.0  
**Status:** Draft — Consolidated Requirements  
**Product:** Agency Management and CRM Platform  
**Initial Platform:** Web  
**Future Platforms:** Android and iOS

---

## 1. Product Overview

The Unified Agency Management System is a centralized business management platform for an IT and digital marketing agency.

It combines CRM, sales, service management, project management, employee operations, finance, communication, support, reporting, and administration into one connected application.

The system must manage the complete agency business lifecycle:

**Lead Generation → Lead Qualification → Follow-ups → Deal Management → Quotation / Proposal → Customer Conversion → Service Purchase → Project Planning → Task Assignment → Project Delivery → Client Approval → Invoicing → Payment Collection → Support → Renewal.**

The objective is to manage the agency's complete operational and commercial activities from one application rather than depending on disconnected tools.

## 2. Product Goals

1. Centralize all agency business operations.
2. Manage leads, customers, sales opportunities, and follow-ups.
3. Connect sales commitments with actual project delivery.
4. Track employee responsibilities and internal operations.
5. Manage invoices, payments, expenses, and outstanding balances.
6. Reduce missed follow-ups, deadlines, renewals, and collections.
7. Provide a real-time overview of business performance.
8. Support future employees and clients without overengineering the initial system.
9. Deliver a stable web application before developing mobile applications.
10. Maintain a scalable and maintainable architecture.

## 3. Confirmed Product Decisions

| Area | Decision |
|---|---|
| Product | Unified Agency Management System |
| Business type | IT and digital marketing agency |
| Initial business structure | Single company |
| Initial users | One primary operator; one or two accounts |
| Architecture | Modular Monolith |
| API approach | REST API + GraphQL |
| Backend | Django + Python |
| Frontend | React + TypeScript |
| Database | PostgreSQL |
| Initial platform | Web |
| Future mobile | Flutter |
| Development priority | Web first, mobile later |

### Important product constraints

- This is not initially a multi-tenant SaaS platform.
- Customers are the agency's clients, not tenant organizations.
- The system must not be designed as a basic CRUD dashboard.
- Dashboard values must come from actual database records.
- Business workflows must be handled by the backend.
- REST and GraphQL must share the same business logic.
- Microservices are not required.
- Sample or production business data must not be automatically populated without explicit approval.
- Advanced features should be introduced in stages.

## 4. Target Users and Roles

### 4.1 OWNER

Primary agency owner.

Responsibilities:
- Full business visibility.
- Manage leads and customers.
- Manage sales and proposals.
- Manage services and projects.
- Manage employees and tasks.
- Manage invoices, payments, and expenses.
- View reports and business analytics.
- Manage company settings and user access.

### 4.2 ADMIN

Optional second account.

Responsibilities depend on permissions granted by the owner.

### 4.3 EMPLOYEE — Future

- View assigned projects and tasks.
- Update task progress.
- Add comments and work updates.
- Access permitted customer information.
- Submit timesheets or attendance information where enabled.

### 4.4 CLIENT — Future

- View their own projects.
- Review deliverables.
- Approve or request changes.
- View their invoices and payment information.
- Submit support requests.

Employee and client access are future capabilities. They do not need to be fully implemented in the first release.

An employee record must not automatically create a login account.

## 5. Functional Requirements and Modules

### 5.1 Dashboard and Business Overview

The dashboard must provide an overview of the agency's business.

Required metrics:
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
- Upcoming follow-ups.
- Upcoming meetings.
- Lead conversion summary.
- Project status summary.
- Recent activities.

Dashboard components:
- KPI cards.
- Revenue charts.
- Lead conversion charts.
- Sales pipeline overview.
- Project status overview.
- Upcoming tasks.
- Follow-up reminders.
- Recent activity timeline.
- Invoice due-date information.

Requirements:
- Date filters.
- Permission-aware information.
- Actual database values.
- Navigation from dashboard metrics to corresponding records.
- Clear distinction between invoiced revenue and received payments.

### 5.2 Lead Management

Purpose: Manage prospective customers from initial contact through conversion.

Lead information:
- Name.
- Company name.
- Email.
- Phone.
- Website.
- Industry.
- Location.
- Lead source.
- Interested services.
- Expected budget.
- Priority.
- Lead status.
- Assigned employee.
- Follow-up date.
- Notes.

Suggested pipeline:

`NEW → CONTACTED → QUALIFIED → PROPOSAL_SENT → NEGOTIATION → WON / LOST`

Features:
- Create, view, update, archive.
- Search and filter.
- Sort and paginate.
- Lead assignment.
- Follow-up scheduling.
- Activity timeline.
- Call, email, meeting, and note records.
- Duplicate detection.
- Lead source tracking.
- Lead conversion.
- Import/export where supported.

Lead conversion must preserve the original lead history.

### 5.3 Customer Management

A customer represents an organization or individual purchasing agency services.

Customer information:
- Customer name.
- Customer type.
- Industry.
- Website.
- Email.
- Phone.
- Address.
- GSTIN where applicable.
- Status.
- Notes.

A customer may have multiple contacts.

Customer profile sections:
1. Overview.
2. Contacts.
3. Services.
4. Sales and deals.
5. Projects.
6. Invoices.
7. Payments.
8. Activities.
9. Documents.
10. Support tickets.

### 5.4 Sales Management

Features:
- Sales pipeline.
- Deal management.
- Opportunity tracking.
- Service selection.
- Pricing.
- Discounts.
- Tax calculation.
- Quotations.
- Proposals.
- Proposal status tracking.
- PDF generation.
- Acceptance and rejection tracking.
- Contract management.
- Conversion into purchased services and projects.

Historical quotation and proposal values must remain unchanged when service catalog pricing changes.

### 5.5 Service Management

Maintain a reusable agency service catalog.

Possible service categories:
- Website Development.
- SEO.
- Social Media Management.
- Paid Advertising.
- Graphic Design.
- Branding.
- Video Editing.
- Mobile Application Development.
- Software Development.
- Maintenance.
- Hosting and Domain.
- Content Writing.

Service fields:
- Name.
- Category.
- Description.
- Default price.
- Currency.
- Billing type.
- Estimated delivery period.
- Deliverables.
- Active status.

Billing types:
- One-time.
- Monthly.
- Quarterly.
- Annual.
- Custom.

The service catalog must be separate from customer services.

A customer service represents a service actually purchased by a customer.

Recurring services may require:
- Subscription information.
- Start date.
- End date.
- Billing cycle.
- Renewal date.
- Contract information.

### 5.6 Project Management

Project information:
- Project name.
- Description.
- Customer.
- Project type.
- Start date.
- Due date.
- Budget.
- Project manager.
- Team members.
- Priority.
- Status.

Suggested statuses:

`PLANNING → NOT_STARTED → IN_PROGRESS → ON_HOLD → REVIEW → COMPLETED`

Additional status: `CANCELLED`.

Features:
- Project creation.
- Project assignment.
- Milestones.
- Deliverables.
- Tasks and subtasks.
- Kanban board.
- List view.
- Calendar view.
- Time tracking.
- Comments.
- Attachments.
- Project activity history.
- Client approval.
- Project templates.

Initial template examples:
- Website Development.
- SEO Project.

Templates must be reviewed before being applied to actual projects.

### 5.7 Task and Internal Operations

Use one unified task management system.

Tasks may be connected to:
- Projects.
- Milestones.
- Leads.
- Customers.
- Invoices.
- Internal operations.

Task information:
- Title.
- Description.
- Assignee.
- Creator.
- Priority.
- Status.
- Start date.
- Due date.
- Related record.

Features:
- Subtasks.
- Comments.
- Attachments.
- Reminders.
- Recurring tasks.
- Calendar.
- List view.
- Kanban view.
- Overdue tracking.

Tasks must be allowed to exist independently of projects.

### 5.8 Employee and HR Management

Employee information:
- Employee identifier.
- Name.
- Contact information.
- Department.
- Designation.
- Employment status.
- Joining date.
- Documents.
- Optional linked user account.

Potential features:
- Employee profiles.
- Departments.
- Attendance.
- Leave management.
- Work schedules.
- Task assignments.
- Timesheets.
- Performance records.
- Salary records.

Complex payroll processing is not an initial priority.

Salary and sensitive HR records must have restricted access.

### 5.9 Finance Management

Core capabilities:
- Invoices.
- Invoice items.
- Payment receipts.
- Partial payments.
- Payment allocations.
- Outstanding balances.
- Expenses.
- Expense categories.
- Receivables.
- Overdue invoices.
- Revenue reports.
- Expense reports.

Future capabilities:
- Recurring invoices.
- Credit notes.
- Refunds.
- Advanced financial reporting.

Financial rules:
- One invoice may receive multiple partial payments.
- One payment may be allocated across multiple invoices if that workflow is supported.
- Invoice and payment records must be separate.
- Money must use decimal precision, never floating-point values.
- Issued invoice information must preserve historical line-item details.

This is initially operational finance management, not a complete statutory accounting system.

GST filing, bank reconciliation, and complex accounting integrations are deferred.

### 5.10 Communication and Support

Activity types:
- Calls.
- Emails.
- Meetings.
- Notes.
- Follow-ups.
- Status changes.
- Approvals.
- System events.

Support features:
- Support tickets.
- Ticket assignment.
- Priority.
- Status.
- Ticket messages.
- Ticket history.

Future integrations:
- Email.
- WhatsApp.
- Calendar and meeting tools.

### 5.11 Documents and Files

- Upload documents.
- Attach files to business records.
- Preview and download authorized documents.
- Maintain document metadata.
- Record uploader and upload date.
- Restrict file access by permissions.

File content should be stored in object storage or an approved file-storage system. PostgreSQL stores metadata and storage references.

### 5.12 Reports and Analytics

Reports:
- Lead generation.
- Lead conversion.
- Lead sources.
- Sales pipeline.
- Won/lost deals.
- Monthly revenue.
- Revenue by service.
- Revenue by customer.
- Customer acquisition.
- Project completion.
- Project profitability where data is available.
- Employee productivity where appropriate.
- Outstanding payments.
- Overdue invoices.
- Expenses.
- Recurring revenue and renewals.

Requirements:
- Date filters.
- Relevant grouping and filtering.
- CSV export.
- PDF export where appropriate.
- Permission-aware report access.

### 5.13 Administration and Settings

- Company profile.
- Company branding.
- User accounts.
- Roles.
- Permissions.
- Currency.
- Timezone.
- Tax settings.
- Invoice numbering.
- Notification preferences.
- Email configuration.
- Integrations.
- Audit logs.
- Backup and export operations.

## 6. Core Business Workflows

### 6.1 Lead to Customer

1. Create lead.
2. Record source and contact information.
3. Assign follow-up.
4. Qualify lead.
5. Create deal.
6. Prepare quotation or proposal.
7. Track negotiation.
8. Mark accepted/won.
9. Convert lead.
10. Create or link customer.
11. Preserve lead history.
12. Create purchased service, contract, or project according to the configured workflow.

### 6.2 Sale to Project

1. Deal is accepted.
2. Customer service is created.
3. Project is created manually or from a template.
4. Milestones are added.
5. Tasks are generated or assigned.
6. Employees are assigned.
7. Work is tracked.
8. Deliverables are submitted.
9. Approval or revision is recorded.
10. Project is completed.

### 6.3 Invoice and Payment

1. Create invoice.
2. Add line items.
3. Apply discounts and taxes.
4. Issue invoice.
5. Record payment.
6. Allocate payment.
7. Update invoice balance.
8. Show partial, paid, or overdue status.
9. Record refunds or credit notes through controlled workflows when available.

### 6.4 Automated Workflows

- Lead created → activity record.
- Follow-up due → reminder.
- Lead converted → customer and conversion record.
- Proposal accepted → deal won.
- Project template applied → milestones and tasks.
- Milestone approved → invoice suggestion or configured invoice action.
- Payment recorded → invoice balance updated.
- Renewal approaching → reminder.
- Task assigned → notification.
- Invoice approaching due date → payment reminder.

Critical workflows must execute in the backend.

## 7. UI/UX Requirements

Design direction:
- Professional.
- Clean.
- Human-designed.
- Practical.
- Consistent.
- Business-focused.

Visual requirements:
- Avoid excessive rounded corners.
- Prefer sharp or low-radius edges.
- Use clear typography.
- Maintain consistent spacing.
- Avoid decorative clutter.
- Use readable tables and forms.
- Use consistent colors and component styles.

Functional requirements:
- Role-aware navigation.
- Responsive web layout.
- Search, filtering, sorting, and pagination.
- Clear loading and empty states.
- Inline form validation.
- Clear error and success messages.
- Confirmation for destructive actions.
- Accessible keyboard navigation and focus states.

Exact wireframes and design tokens remain to be finalized.

## 8. Non-Functional Requirements

### Performance
- Pagination for large lists.
- Database indexes for frequently queried fields.
- Avoid N+1 queries.
- Background processing for slow operations.
- Selective caching.
- Performance targets to be finalized.

### Reliability
- Database transactions for critical workflows.
- Foreign keys and database constraints.
- Retry-safe background jobs.
- Tested backup and restoration.
- Audit history for important actions.

### Maintainability
- Modular monolith.
- Clear Django app boundaries.
- Shared business service layer.
- Automated tests alongside implementation.
- Documented API contracts.

### Scalability
- Future employees and clients.
- Future Flutter applications.
- Same backend APIs across platforms.
- No premature microservices.

## 9. Deferred Features

- Microservices.
- Multi-tenant SaaS.
- Complex payroll.
- Full statutory accounting.
- GST filing.
- Bank reconciliation.
- Advanced WhatsApp integration.
- Advanced marketing automation.
- Client portal in the initial release.
- Flutter applications before web stabilization.
- AI automation unless separately approved.

## 10. Recommended MVP

1. Company settings.
2. Secure OWNER and optional ADMIN accounts.
3. Leads and follow-ups.
4. Activities and lead conversion.
5. Customers and contacts.
6. Service catalog.
7. Deals and quotations.
8. Projects and milestones.
9. Unified tasks.
10. Invoices and partial payments.
11. Expenses.
12. Owner dashboard.
13. Essential reports.
14. Audit trail and backup.

## 11. Acceptance Criteria

The initial product must demonstrate that:
- Users can securely authenticate.
- Users see only permitted records.
- Leads can be tracked and converted.
- Customers can have multiple contacts and related business records.
- Sales documents preserve historical commercial values.
- Projects can be planned and tracked.
- Tasks work independently or within projects.
- Invoices support partial payments.
- Payment balances are calculated correctly.
- Dashboard metrics use real database records.
- REST and GraphQL enforce consistent security.
- Critical workflows have automated tests.
- Backup restoration is verified.
- Production does not contain automatically inserted demo records.

## 12. Open Decisions

- Product branding and final visual identity.
- Exact UI wireframes.
- Hosting provider.
- Exact package versions.
- Browser authentication strategy.
- Final role/permission matrix.
- Default currency and timezone.
- Tax and invoice legal requirements.
- File storage provider and upload limits.
- Email and WhatsApp providers.
- Performance and availability targets.
- Backup retention, RPO, and RTO.
- Final field-level database schema.
