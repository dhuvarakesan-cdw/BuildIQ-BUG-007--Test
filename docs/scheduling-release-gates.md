# Scheduling production release checklist

Preview success is not production approval. Before enabling patient traffic or
outbound effects, record the release ID, evidence links, named approvers, and
approval dates. Block release on missing or failing evidence; do not fill gaps
with preview results or assumed vendor behavior.

## Deployment, privacy, and security evidence

- [ ] **Isolated environments:** Provision development, test, staging, and
  production with reviewed, versioned infrastructure as code. Separate
  network boundaries, access, identities, secrets, storage, and IaC state.
  Use synthetic data outside production, fixtures only in isolated preview
  and test, and approved vendor test interfaces for staging contract proof.
  Verify that production requires explicit live configuration and managed
  PostgreSQL, with no silent fixture or SQLite fallback.
- [ ] **Access and encryption:** Approve least-privilege roles and scoped,
  rotated secrets for deployment, API, worker, database, vendor, and support
  access. Keep vendor and database access server-side. Verify approved
  encryption in transit and at rest, including backups, and approve key
  ownership, access, and rotation.
- [ ] **Privacy, telemetry, and audit:** Document the clinic's HIPAA risk
  review and verify required BAAs and approved services before handling
  production ePHI. Minimize linkable operational data; capture only allowlisted
  telemetry fields. Check representative URLs, logs, traces, and analytics
  for absence of patient data, credentials, codes, and contacts. Restrict
  audit access and approve the event catalog and retention/deletion policy
  for database records, audit events, telemetry, and backups. Verify deletion
  enforcement, including how restored backups honor deletion policy.
- [ ] **Build and security:** Record passing builds, lint, and tests for the
  frontend and backend. Verify coverage of critical workflows and failure
  paths. Run approved code and dependency scans and applicable artifact and
  infrastructure scans; unresolved high or critical findings block release.
  Publish an SBOM for each release tied to the deployed artifacts.

## Staging and recovery evidence

- [ ] **Vendor contract:** Verify approved API versions, schemas,
  authentication, and policies against vendor test interfaces. Prove
  availability, conflict, timeout, safe replay/lookup, and reconciliation
  behavior, including staff changes, ordering, and notification gaps. Verify
  patient matching and native established-patient verification, plus messaging
  permissions, deduplication, dispatch races, and send/delivery failures.
  EXT-001 is authoritative for patients, slots, and appointments; EXT-002 is
  the native messaging service. App URLs and fixtures do not prove vendor
  endpoints or guarantees.
- [ ] **Operating targets:** Have the named owners approve measurable staging
  targets for response time and load, reminder timing, accessibility,
  recovery time and recovery point, backlog, reconciliation, and alerts.
  Record load profiles, test methods, measured results against each target,
  and remediation with retest evidence. Do not assume thresholds.
- [ ] **Rollback and restore:** Rehearse application rollback and database
  restore in staging. Pause outbound vendor writes and sends before recovery
  and keep them paused until restored and in-flight work has been reconciled
  against authoritative vendor state and messaging outcomes. Preserve durable
  request IDs and deduplication state; escalate uncertain operations rather
  than issuing new writes. Rollback does not undo accepted appointments or
  messages. Record recovery measurements and obtain named owner approval
  before resuming outbound effects.
- [ ] **Rollout and support:** Name the rollout decision maker, support and
  on-call leads, vendor escalation contact, and owners for configuration,
  exceptions, and recovery. Approve rollout phases, stop/rollback criteria,
  staff training, and patient phone fallback and cancellation guidance.

## Open architecture decisions

Use the [open architecture questions](ard.md#17-open-architecture-questions)
to track owners and evidence. Resolve decisions before enabling the affected
capability; keep explicitly post-launch measures on their agreed timeline.

| Decision | Evidence to record |
| --- | --- |
| ARC-OQ-001 | Approved platform, runtime and PostgreSQL versions, IaC, secrets and keys, scanners, and SBOM tooling. |
| ARC-OQ-002 | Approved API contracts and staging results for conflicts, replay, notifications, and reconciliation. |
| ARC-OQ-003 | Approved visit, rescheduling, proxy and matching rules, and proof of native verification and session binding. |
| ARC-OQ-004 | Privacy/security approval for BAAs, services, risk review, access, audit, encryption, content, and deletion. |
| ARC-OQ-005 | Approved reminder eligibility, timing, contact and opt-out policies, and staging evidence for delivery and deduplication. |
| ARC-OQ-006 | Approved reporting inputs, office calendar/time zone and access before launch; KPI target after the first full-month baseline. |
| ARC-OQ-007 | Approved response, load, accessibility, recovery, reminder and alert targets with staging measurements. |
| ARC-OQ-008 | Named owners, escalation and recovery procedures, rollout plan, training, and phone fallback guidance. |
