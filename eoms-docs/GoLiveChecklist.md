# EOMS Go-Live Checklist

This checklist defines the critical steps and verification gates required to deploy the Engineering Operations Management System (EOMS) to the production environment.

## 1. Pre-Deployment Readiness

- [ ] **Infrastructure Provisioning**: Verify production database (PostgreSQL), Redis instance, Nginx, and backend/frontend application servers.
- [ ] **SSL/TLS Certificates**: Confirm valid HTTPS certificates are installed and configured to auto-renew via Let's Encrypt.
- [ ] **Environment Variables**: Populate and audit all production values in `.env` (Disable Django Debug, configure JWT secrets, and DB credentials).
- [ ] **Database Backups**: Schedule daily automated snapshots with transaction logging for point-in-time recovery.

## 2. Codebase & Configuration

- [ ] **Production Build**: Confirm frontend compilation succeeds cleanly (`npm run build`).
- [ ] **Django Static Assets**: Run `python manage.py collectstatic --noinput` to compile and cache static resources.
- [ ] **DB Migrations**: Run dry-run migrations `python manage.py showmigrations` and apply them.
- [ ] **Audit Trail Activation**: Ensure `AuditMiddleware` is in the settings middleware stack.

## 3. Post-Deployment Verification

- [ ] **Smoke Tests**: Verify endpoints return standard responses (Health check, Login).
- [ ] **Role Validation**: Confirm Admin, Manager, and Employee users have appropriate dashboard levels.
- [ ] **Data Consistency**: Verify payroll calculation multipliers and department configurations are populated.
- [ ] **Export Verification**: Trigger CSV reports on production volume to confirm streaming is correct.

## 4. Final Handoff & Rollback Plan

- [ ] **Backup Rollback**: Ensure a validated DB restore script is prepared in case of deployment failure.
- [ ] **Access Handover**: Hand over master admin credentials and monitoring console credentials to designated IT personnel.
