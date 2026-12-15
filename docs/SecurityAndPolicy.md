# Security and Application Policy
## Unified Agency Management System — Agency CRM

**Version:** 1.0  
**Status:** Draft — Security baseline

---

## 1. Security Objectives

The application must protect:
- User accounts.
- Customer information.
- Lead information.
- Sales records.
- Contracts and proposals.
- Project data.
- Employee records.
- Financial records.
- Uploaded documents.
- Integration credentials.
- Company configuration.

The system must ensure that each user can access only the data and actions permitted to them.

Security must be implemented in the backend, not only in the frontend.

## 2. Security Principles

- Least privilege.
- Deny by default.
- Backend authorization.
- Secure password hashing.
- Secure session/token handling.
- HTTPS.
- Input validation.
- Database integrity.
- Audit logging.
- Data minimization.
- Secure file access.
- Secret management.
- Controlled financial operations.

REST and GraphQL must enforce identical security rules.

## 3. Authentication

### 3.1 User Model

Use a custom Django user model from the beginning, before the first migration.

Requirements:
- Secure password hashing.
- Unique login identity.
- Account status.
- Login validation.
- Password change and recovery workflows.
- Account activation and deactivation.

Never store plaintext passwords.

### 3.2 Authentication Technology

Selected framework:
- Django Authentication.

JWT option:
- Simple JWT.

JWT is a selected implementation option, but the exact browser authentication transport is not finalized.

### 3.3 Token Requirements

If JWT is used:
- Short-lived access tokens.
- Refresh token rotation.
- Refresh token revocation.
- Logout invalidation.
- Expiration enforcement.
- Token reuse detection where supported.
- Account deactivation must revoke or invalidate access.
- Password reset should invalidate existing sessions/tokens as appropriate.

Never expose tokens in:
- URLs.
- Logs.
- Analytics.
- Error messages.
- Public frontend code.

### 3.4 Browser Authentication Strategy

Recommended strategy to evaluate:

- Secure HttpOnly cookies for refresh/session credentials.
- Secure cookies in production.
- SameSite policy.
- CSRF protection.
- Controlled CORS origins.
- Access token held in memory or another deliberately selected protected session design.

The final design must explicitly address:
- CSRF.
- CORS.
- Cookie domain.
- Cookie path.
- SameSite.
- Refresh rotation.
- Logout.
- Multi-tab behavior.

Long-lived credentials should not be stored in browser localStorage by default.

### 3.5 Mobile Authentication

Future Flutter applications should use platform-appropriate secure storage for refresh credentials.

The backend must enforce the same expiry, validation, rotation, and revocation policies.

## 4. Authorization and RBAC

Initial roles:
- OWNER.
- ADMIN.

Future roles:
- EMPLOYEE.
- CLIENT.

### OWNER
- Full company access.
- User and role management.
- Business configuration.
- Finance.
- Reports.
- Administration.

### ADMIN
- Access determined by owner-granted permissions.

### EMPLOYEE — Future
- Assigned tasks.
- Assigned projects.
- Permitted customer information.
- Relevant operational records.

### CLIENT — Future
- Their own customer account.
- Published project information.
- Approved deliverables.
- Their invoices.
- Their support tickets.

### Authorization Rules

- Deny by default.
- Check permissions on every protected backend operation.
- Enforce object-level access.
- Filter list queries by permitted records.
- Protect file downloads.
- Protect GraphQL fields and resolvers.
- Protect background jobs and exports.
- Revalidate permissions after role changes where appropriate.

Frontend route guards and hidden buttons are not security controls.

An unpredictable UUID does not replace authorization.

## 5. REST API Security

Every protected endpoint must:
- Authenticate the request.
- Validate the user.
- Check action permission.
- Check record-level permission.
- Validate input.
- Return only authorized data.
- Avoid leaking internal errors.

Additional requirements:
- Rate limiting.
- Login throttling.
- Pagination.
- Request size limits.
- Safe error responses.
- Correct HTTP status codes.
- No secret information in responses.

## 6. GraphQL Security

GraphQL must not bypass REST authorization.

Required controls:
- Authentication.
- Query-level permissions.
- Object-level permissions.
- Field-level restrictions.
- Query depth limits.
- Query complexity limits.
- Pagination.
- Maximum result sizes.
- Rate limiting.
- N+1 query prevention.
- Input validation.
- Mutation authorization.
- Transaction handling.
- Production introspection policy.

GraphQL mutations must call the same business service layer as REST.

Financial operations should use explicit, controlled workflows.

## 7. Data Protection

### 7.1 Data Classification

| Classification | Examples |
|---|---|
| Public | Approved public company information |
| Internal | Internal tasks and operational notes |
| Confidential | Customer contacts, proposals, contracts, project files |
| Restricted | Passwords, tokens, integration secrets, salary records, sensitive finance data |

### 7.2 Data Handling

- Collect only necessary business information.
- Use HTTPS.
- Protect backups.
- Restrict database access.
- Protect object storage.
- Avoid unnecessary personal information in logs.
- Use anonymized or synthetic test data where practical.
- Avoid copying production data into development environments without approval.
- Encrypt stored backups.
- Use encryption at rest where supported by the deployment environment.

### 7.3 Retention and Deletion

Retention periods must be defined for:
- Customer records.
- Employee records.
- Financial records.
- Audit records.
- Documents.
- Authentication records.

Operational records should use archive/soft-delete where history matters.

Financial and audit records must not be silently deleted through ordinary application actions.

Exact retention periods and applicable legal requirements remain to be finalized.

## 8. Financial Security and Integrity

Financial data requires stricter handling.

Requirements:
- Use `DECIMAL/NUMERIC`.
- Never use floating-point currency storage.
- Use transaction-safe invoice issue.
- Use concurrency-safe invoice numbering.
- Preserve issued invoice snapshots.
- Record payment receipts separately.
- Use payment allocation records.
- Support partial payments.
- Prevent invalid or duplicate allocations.
- Record refunds and credit notes separately.
- Maintain audit history.
- Restrict financial access.

Corrections should use controlled adjustment workflows rather than silently overwriting historical records.

The system is initially an operational finance tool and must not be represented as a fully compliant accounting or tax-filing platform unless those capabilities are separately implemented and validated.

## 9. Business Workflow Security

Critical workflows must be validated by the backend.

### Lead conversion
- Verify permission.
- Validate lead state.
- Prevent duplicate conversion.
- Preserve history.
- Use a database transaction.

### Proposal acceptance
- Verify proposal status.
- Verify version.
- Record acceptance event.
- Prevent invalid repeated acceptance.

### Project template application
- Require explicit confirmation.
- Prevent duplicate task/milestone generation.

### Invoice and payment
- Validate amount and invoice state.
- Use transaction boundaries.
- Validate payment allocations.
- Preserve audit history.

### Background processing
- Jobs must be idempotent.
- Jobs must be retry-safe.
- Notifications should be dispatched after the relevant transaction commits.
- Job failures must be recorded.

## 10. File and Document Security

Requirements:
- Store private files in protected storage.
- Keep metadata and storage keys in PostgreSQL.
- Authorize upload.
- Authorize preview.
- Authorize download.
- Authorize deletion.
- Validate file size.
- Validate MIME type and extension.
- Generate safe storage names.
- Prevent path traversal.
- Scan files for malware where supported.
- Avoid exposing permanent public URLs for private files.
- Use short-lived signed URLs only after authorization where applicable.
- Record uploader and upload timestamp.

Exact file type restrictions, size limits, and scanning provider remain TBD.

## 11. Backend Security

Django configuration:
- Production debug mode disabled.
- Restricted allowed hosts.
- Approved CORS origins only.
- CSRF protection where required.
- Secure cookie configuration.
- HTTPS.
- Secure headers.
- Dependency updates.
- Safe ORM queries.
- No unsafe raw SQL without review.
- No stack traces exposed to users.
- Separate development and production settings.

Secrets:
- Never commit credentials.
- Use environment variables or a secret manager.
- Do not hardcode API keys.
- Do not store integration secrets in ordinary configuration tables as plaintext.

## 12. Frontend Security

- Do not store secrets in frontend bundles.
- Avoid unsafe HTML rendering.
- Sanitize user-generated HTML where rendering is required.
- Avoid logging tokens.
- Avoid logging sensitive form values.
- Use secure authentication handling.
- Treat frontend permissions as display logic only.
- Protect against XSS.
- Use the selected CSRF strategy for cookie-based authentication.

## 13. Infrastructure Security

- PostgreSQL must not be publicly exposed without a specific secured requirement.
- Redis must not be publicly exposed.
- Restrict administrative access.
- Use least-privilege service credentials.
- Protect object storage.
- Use HTTPS.
- Keep dependencies updated.
- Maintain backups.
- Monitor application and worker health.
- Keep production secrets outside Git.
- Separate development, staging, and production environments.

## 14. Audit Logging

Audit important actions, including:
- Login success and failure.
- User creation.
- Account deactivation.
- Role changes.
- Permission changes.
- Lead conversion.
- Proposal acceptance.
- Contract changes.
- Invoice issue.
- Invoice adjustments.
- Payment receipt.
- Payment allocation.
- Refunds.
- Expense changes.
- Sensitive employee changes.
- Document upload and deletion.
- Company settings changes.
- Integration settings changes.
- Sensitive data exports.

Audit fields should include:
- Actor.
- Action.
- Entity type.
- Entity ID.
- Timestamp.
- Relevant change summary.
- Request/correlation ID where available.

Never log:
- Passwords.
- Raw access tokens.
- Raw refresh tokens.
- API keys.
- Payment credentials.

Audit logs must be protected from ordinary user modification and deletion.

## 15. Notification Security

- Verify recipient authorization.
- Do not disclose confidential information to unauthorized recipients.
- Avoid putting sensitive data in email subjects or notification previews.
- Prevent duplicate reminders.
- Retry transient failures safely.
- Record delivery status.
- Do not expose secrets in notification logs.

## 16. Backup and Recovery Policy

- Automated PostgreSQL backups.
- File storage backups.
- Backup encryption.
- Restricted backup access.
- Defined retention.
- Tested restore procedures.
- Documented recovery steps.
- Monitoring of backup success and failures.

RPO and RTO targets must be decided before production.

A backup is not considered reliable until restoration has been tested.

## 17. Application Usage Policies

### Account Policy
- Each person should use an individual account.
- Credentials must not be shared.
- Deactivated accounts must not access the system.
- Owner is responsible for granting and revoking access.

### Data Entry Policy
- Enter accurate business information.
- Avoid duplicate leads and customers.
- Do not falsify historical financial records.
- Use correction or adjustment workflows.
- Upload only authorized business documents.

### Customer Confidentiality
- Customer records are confidential.
- Access is restricted to authorized users.
- Future client access must be limited to that client's own information.
- Internal agency notes must not be visible to clients.

### Operational Policy
- Do not assume a background operation has succeeded until its result is confirmed.
- Do not use the CRM as a replacement for statutory accounting compliance unless those capabilities are implemented and validated.
- Review tax and invoice configuration before issuing legally relevant invoices.

## 18. Security Testing Checklist

Before production:

- [ ] Password hashing verified.
- [ ] Login throttling enabled.
- [ ] Access token expiry tested.
- [ ] Refresh rotation tested.
- [ ] Token revocation tested.
- [ ] Logout tested.
- [ ] Account deactivation tested.
- [ ] CSRF configuration tested.
- [ ] CORS configuration tested.
- [ ] Every REST endpoint tested for authorization.
- [ ] Every GraphQL query tested for authorization.
- [ ] Object-level access tested.
- [ ] Unauthorized list records cannot be retrieved.
- [ ] Employee/client access boundaries tested before enabling those roles.
- [ ] File upload authorization tested.
- [ ] File download authorization tested.
- [ ] File validation tested.
- [ ] Financial transactions tested.
- [ ] Payment allocation tested.
- [ ] Lead conversion idempotency tested.
- [ ] Proposal acceptance tested.
- [ ] Audit logging tested.
- [ ] Logs contain no secrets.
- [ ] Production debug mode disabled.
- [ ] HTTPS configured.
- [ ] Database and Redis access restricted.
- [ ] Backup restoration tested.

## 19. Pending Security Decisions

- Browser authentication and CSRF design.
- Token expiry and rotation values.
- Exact RBAC matrix.
- MFA requirement.
- Password policy.
- Login rate limits.
- Account recovery policy.
- Data retention periods.
- Applicable privacy/legal obligations.
- File size and type restrictions.
- Malware scanning.
- Encryption-at-rest configuration.
- Backup frequency and retention.
- RPO and RTO.
- Audit retention.
- Incident response process.
