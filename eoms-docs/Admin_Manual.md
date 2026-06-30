# EOMS System Administrator Manual

Welcome to the Engineering Operations Management System (EOMS) Admin Guide. This document provides step-by-step instructions on administrative workflows, auditing, and system setting controls.

## 1. System Settings & Keys Configuration

System settings allow real-time tuning of application logic without code modification.
* Access the settings panel from `/admin/settings`.
* **General Settings**: Update `siteName`, `contactEmail`, and the default table page size limit (`rowsPerPage`).
* **User Settings**: Toggle `allowRegistration` (public sign-ups) and `requireEmailVerification`.
* **Security Settings**: Set the `passwordMinLength` and `sessionTimeoutMinutes`.
* Click **Save Settings** to persist the changes. All adjustments trigger an immediate audit trail entry.

## 2. Audit Trail & Log Verification

Every sensitive action is recorded inside the Audit Log database view (`/admin/audit-logs`).
* **Filtering logs**: Filter by Module (e.g. Auth, Settings, Leaves, Production) and search by specific keywords or emails.
* **Viewing State Diffs**: Click the **Eye icon** on any log row to inspect:
  * User IP address and exact timestamp.
  * Target entity ID.
  * **Previous State** vs **New State** JSON values side-by-side to track what changed.

## 3. Database Maintenance & Backups

Administrators should execute regular database backups on the PostgreSQL container:
```bash
docker exec -t eoms-db pg_dumpall -c -U eoms_user > eoms_backup.sql
```
Restore command:
```bash
cat eoms_backup.sql | docker exec -i eoms-db psql -U eoms_user -d eoms_prod
```
