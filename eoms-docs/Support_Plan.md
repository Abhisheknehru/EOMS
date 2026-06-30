# EOMS Support & Maintenance Handbook

This plan outlines support procedures, issue escalation matrices, and maintenance windows for the Engineering Operations Management System (EOMS).

## 1. Issue Escalation Matrix

When operational errors are encountered, users can raise support issues based on severity levels:

| Level | Severity | Target Resolution Time | Action |
|---|---|---|---|
| **L1** | Critical (System down, security breach) | < 2 Hours | Contact DevOps lead immediately; roll back database or scale up services. |
| **L2** | High (Calculations wrong, CSV download failure) | < 12 Hours | Assign to Backend Lead to audit model parameters and run DB queries. |
| **L3** | Medium (UI visual misalignment, styling adjustments) | Next Sprint Cycle | File feature ticket in issue tracker. |

## 2. Maintenance Windows & Logging

* **Scheduled Backups**: Backups run daily at 01:00 UTC.
* **Routine Maintenance**: Done weekly on Sundays 00:00 - 02:00 UTC.
* **Service Logs**: Log statements are captured in Docker containers. Run `docker compose logs -f backend` to inspect.
* **Audit Trail Reviews**: Admins should review settings edits and login logs monthly to identify anomalies.
