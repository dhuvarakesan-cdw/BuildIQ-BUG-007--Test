# Architecture Requirements Document (ARD)

## Document Metadata

- **Product/Application:** Personal Task Management Application
- **Document ID:** ARD-PTM
- **Version:** TBD (ARC-OQ-001)
- **Status:** Draft
- **Architecture Owner:** TBD (ARC-OQ-001)
- **Contributors:** TBD (ARC-OQ-001)
- **Last Updated:** TBD (ARC-OQ-001)
- **Reference PRD:** `PRD.md`

---

## 1. Architecture Summary

Build a React and TypeScript single-page application with webpack. Serve the static production build from an existing company-managed HTTPS site restricted to the company network or VPN. There is no application backend, app sign-in, server-side task store, or app telemetry.

A single versioned `localStorage` record is the source of truth for each browser profile and origin. Tabs refresh their views when the record changes. Web Locks serialize saves so each tab can check for stale data before writing. If a save fails, the app does not present the attempted change as saved and keeps entered text available for retry. If the saved record cannot be read, the app blocks changes rather than treating it as an empty list.

## 2. Architecture Drivers

- PRD-FR-001 and PRD-FR-003 — Create and edit title-only tasks; reject empty or whitespace-only titles.
- PRD-FR-002 and PRD-FR-004 — Show Open and Completed sections on one page and move tasks between them without duplication.
- PRD-FR-005 — Restore saved titles and statuses in the same browser profile without app sign-in.
- PRD-FR-006 — Preserve saved state and entered text when a save fails, with a path to retry.
- PRD-NFR-001 — Keep task data in the browser and do not emit task-action telemetry.
- CON-001 through CON-004 — Use React and browser storage, reuse existing staff and tools, verify the pilot browser before launch, and permit only non-sensitive work details in task titles.

## 3. Architecture Principles

1. Keep task data and task processing in the browser; serve static assets only.
2. Treat a change as saved only after the browser confirms the write. Resolve stale edits explicitly rather than silently overwriting another tab’s work.
3. Reuse established repository and platform patterns where appropriate.
4. Keep presentation, orchestration, domain, integration, and persistence concerns separated.

## 4. System Context

### 4.1 Actors

- **Pilot employee** — Creates, views, edits, completes, and reopens personal tasks from a company-managed desktop browser. Gives pilot feedback separately from the app.
- **Release operator** — Promotes a verified static artifact to the internal host and republishes the prior artifact if rollback is needed. Named operator: TBD (ARC-OQ-004).
- **Pilot coordinator/support contact** — Manages the enrollment roster, onboarding, survey, and employee support; receives uptime alerts. Named owner: TBD (ARC-OQ-005).

### 4.2 External Systems

| ID | System | Purpose | Interface | Owner |
|---|---|---|---|---|
| EXT-001 | Company-managed desktop browser | Runs the app, stores tasks, and coordinates same-origin tabs | Web Storage API, `storage` events, Web Locks API | Company browser administration; named owner TBD (ARC-OQ-002) |
| EXT-002 | Internal HTTPS host and company network/VPN | Serves static assets and restricts network access | HTTPS static file delivery | Company hosting and network teams; named owners TBD (ARC-OQ-004) |
| EXT-003 | Existing company CI and dependency security tooling | Builds and checks the release, generates the SBOM, scans dependencies, and retains verified artifacts | CI jobs, scan reports, and artifact files | Engineering and security tooling owners; named owners TBD (ARC-OQ-003) |
| EXT-004 | Existing internal uptime checks | Monitor static site availability and alert the support contact | HTTPS probes and existing alert routing | Monitoring operations; named owner TBD (ARC-OQ-004) |
| EXT-005 | Pilot roster and survey process | Measures KPI-001 without collecting task titles | At most one survey response per enrolled employee; no app integration | Pilot coordinator; named owner TBD (ARC-OQ-005) |

## 5. Technology Stack

| Layer | Technology | Version/Constraint | Rationale |
|---|---|---|---|
| Frontend | React, TypeScript, webpack | Package and build runtime versions TBD (ARC-OQ-003); webpack, not Vite | Provides a typed client and a static production build. |
| Backend | None | No task API, application identity service, or server-side processing | Browser-only task operations meet the pilot scope. |
| Data | `localStorage`, `storage` events, Web Locks | One versioned record; read/write and locking verified on the confirmed managed browser (ARC-OQ-002) | Supports same-profile restoration and coordinated saves without a server. |
| Hosting | Existing company-managed internal HTTPS site | Company network/VPN only; deployment origin TBD (ARC-OQ-004) | Reuses company infrastructure and provides the secure context required by Web Locks. |

## 6. Logical Architecture

### 6.1 Components

#### COMP-001 — Task List UI

- **Responsibility:** Render the create/edit forms, Open and Completed sections, and validation, save, conflict, and storage states.
- **Inputs:** Employee actions, drafts, saved tasks, and operation results.
- **Outputs:** Create, edit, complete, reopen, and retry intents; feedback to the employee.
- **Dependencies:** COMP-002.
- **Repository Area:** TBD (ARC-OQ-003).

#### COMP-002 — Task Controller and Domain Rules

- **Responsibility:** Validate titles, preserve task identity and status as appropriate, track drafts and their base revisions, and update the view only with confirmed saved state.
- **Inputs:** UI intents, current saved snapshot, and persistence outcomes.
- **Outputs:** Validated mutations, saved view state, and actionable errors.
- **Dependencies:** COMP-003.
- **Repository Area:** TBD (ARC-OQ-003).

#### COMP-003 — Browser Persistence and Tab Coordination

- **Responsibility:** Read and validate the versioned record, serialize saves with Web Locks, detect stale mutations, and refresh on storage changes.
- **Inputs:** Validated mutation, expected base revision, startup or retry request, and browser storage events.
- **Outputs:** Saved snapshots and explicit read, write, conflict, or locking outcomes.
- **Dependencies:** EXT-001.
- **Repository Area:** TBD (ARC-OQ-003).

### 6.2 Data Flow

1. EXT-002 delivers the static build over HTTPS. At startup, COMP-003 reads and validates DATA-001. A successful read with no record means a new, empty list. An unreadable, malformed, or unsupported record is not an empty list: COMP-001 shows an error and Retry, and changes stay blocked until a successful read.
2. COMP-001 sends the employee’s intent to COMP-002. The controller rejects blank titles before requesting a save. Create and edit forms capture the list revision when the draft begins; immediate complete and reopen actions use the revision currently displayed.
3. COMP-003 acquires an exclusive lock shared by tabs of this app on the origin. Inside the lock it re-reads and validates the record, compares the saved revision against the expected revision, and only on a match writes the complete next record with a new revision. The version identifies the schema; the revision identifies the saved state.
4. The saving tab updates its view after the write succeeds. Peer tabs re-read the current record on relevant `storage` events rather than treating the event payload as authoritative. An open draft keeps its original base revision until the employee reviews a conflict and explicitly submits against the refreshed list.
5. On a write failure, the attempted change is not committed or shown as saved; entered text remains available and status actions can be retried. On a conflict, refresh the saved view, preserve the draft, and require explicit resubmission after review. If locking is unavailable, a readable list remains viewable, but writes are blocked.

## 7. Architecture Decisions

### ARD-DEC-001 — Static React Application

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-003, PRD-FR-004, PRD-NFR-001

**Decision**

Build the React and TypeScript application with webpack and serve it as static assets. Separate the UI, task rules, and persistence responsibilities as specified in Section 6. Do not introduce a task backend.

**Rationale**

The pilot needs one personal task list, no synchronization across devices, and no server-side task handling.

**Consequences**

- The artifact is deployable on the existing static host. Tasks are not portable between browsers, profiles, or origins.

**Alternatives Considered**

- React with Vite was not selected; the interview answer explicitly specified webpack. A backend task service adds infrastructure outside the pilot scope.

### ARD-DEC-002 — Single Versioned Browser Record

- **Status:** Accepted
- **Related Requirements:** PRD-FR-005, PRD-FR-006, PRD-NFR-001

**Decision**

Store the whole list as one versioned `localStorage` record. Block mutations on read failure, show Retry, and never reset an unreadable record automatically. If a write fails, retain the current saved state and any entered title. Keep the record after the pilot unless the employee or browser clears site data.

**Rationale**

One record keeps restoration and commit behavior simple for a small list without requiring server storage.

**Consequences**

- Every save serializes the full list and is subject to browser storage limits. Local data has no server backup or recovery path.

**Alternatives Considered**

- IndexedDB provides per-task transactions but was not selected. A reset action was not selected because it could erase data the app cannot currently read.

### ARD-DEC-003 — Serialized Saves and Stale-Edit Rejection

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-FR-004, PRD-FR-005, PRD-FR-006

**Decision**

Refresh other tabs through storage events. Use Web Locks to serialize the revision check and write. Reject stale saves rather than automatically merging or rebasing them. Block changes if locking is unavailable, while allowing reads of a valid record.

**Rationale**

Storage events alone do not make a read-check-write sequence atomic across app tabs. All app writers must use the same lock to prevent lost updates.

**Consequences**

- An unrelated change to the list can cause a conflict because the revision applies to the whole list. Editing requires Web Locks on the managed browser.

**Alternatives Considered**

- Last-write-wins can lose changes. Single-editor tabs restrict usage. A SharedWorker introduces a separate coordinator that the Web Locks API avoids.

### ARD-DEC-004 — Internal Network Access Without App Identity

- **Status:** Accepted
- **Related Requirements:** PRD-FR-005, PRD-NFR-001

**Decision**

Serve the app on the existing internal HTTPS site and restrict access to the company network or VPN. Add no app sign-in or user-level authorization layer.

**Rationale**

The network boundary supports internal distribution without introducing app accounts or an employee identity integration.

**Consequences**

- Network controls restrict who can load the site; they do not isolate tasks between people sharing a browser profile.

**Alternatives Considered**

- Host-layer employee sign-in and public hosting were not selected.

### ARD-DEC-005 — Verification Before Manual Promotion

- **Status:** Accepted
- **Related Requirements:** PRD-FR-005, PRD-FR-006, PRD-NFR-001

**Decision**

Use existing CI to run the required build, code quality, behavior, and dependency checks and verify the build on a CI test origin. Manually promote the verified artifact, retain the prior verified artifact for manual rollback, and monitor the site with existing internal uptime checks.

**Rationale**

Verification, manual promotion, and rollback reuse existing tools without adding paid services or app instrumentation.

**Consequences**

- Release and rollback require an operator. Rolling back assets does not roll back locally saved tasks.

**Alternatives Considered**

- Automatic deployment and a separate staging origin were not selected. App telemetry was not selected and task-action telemetry is prohibited.

## 8. API and Integration Architecture

There is no application API for task data. The following are delivery and browser-local integration contracts.

### ARD-API-001 — Static Asset Delivery

- **Type:** File
- **Operation/Topic:** HTTPS `GET` for the app entry document and webpack assets; exact origin and paths TBD (ARC-OQ-004).
- **Provider:** EXT-002.
- **Consumers:** EXT-001 and EXT-004.
- **Authentication:** No app authentication; site access is restricted to the company network or VPN.
- **Versioning:** Promote and roll back the verified build as a complete artifact.

**Request/Input Contract**

Request only the entry document or static assets. Do not put task data or task-action events in paths, query strings, headers, or bodies.

**Response/Output Contract**

Return the entry HTML and matching production assets. Responses contain no employee task data.

**Error Handling**

Failed requests follow normal browser and host behavior; reads are safe to retry. Uptime checks report site availability failures through existing alert routing. There are no server-side task operations to replay.

### ARD-API-002 — Local Task Record and Save Coordination

- **Type:** Event for tab notifications; browser-local API for record reads, locks, and writes.
- **Operation/Topic:** `localStorage.getItem`, `localStorage.setItem`, `storage`, and exclusive `navigator.locks.request`.
- **Provider:** EXT-001, accessed through COMP-003.
- **Consumers:** COMP-002 and peer app tabs through COMP-003.
- **Authentication:** No app credentials; browser origin isolation and profile scope apply.
- **Versioning:** Explicit schema version and a distinct revision for each successful write. Exact storage key, lock name, and initial schema identifier TBD (ARC-OQ-006).

**Request/Input Contract**

A save carries a validated mutation and its expected list revision, including an absent-record state for the first save. Edits and status changes refer to the existing task identifier. App tabs use the same storage key and lock name for the same list.

**Response/Output Contract**

Return the confirmed saved snapshot on success or an explicit read failure, write failure, conflict, or locking-unavailable outcome. Relevant storage events prompt peer tabs to read the latest snapshot. A first save produces the initial persisted record.

**Error Handling**

Do not retry or replay a mutation automatically. After a failed write, the employee can retry with the retained input; the revision check still applies. After a conflict, the employee reviews refreshed state before resubmitting. Repeating a committed request with its original base revision is rejected, so replay does not create a duplicate. Unsupported schema versions are treated as read failures, not overwritten.

## 9. Data Architecture

### DATA-001 — Personal Task List Record

- **Purpose:** Persist the list with its schema version and revision, plus one stable identifier, title, and open/completed status per task. The title is the only employee-entered field.
- **System of Record:** The app’s versioned `localStorage` record on the internal HTTPS origin in the employee’s browser profile.
- **Classification:** Internal, non-sensitive work information only (assumption: `Internal` is the appropriate formal classification; ARC-OQ-007).
- **Retention:** No app expiry. Keep tasks until the employee or browser clears site data. At pilot close, explain how to clear it and that clearing removes the local list.
- **Key Relationships:** One record holds the profile’s task list for this origin. A stable task identifier remains unchanged across title and status edits and has no account relationship. Drafts are not part of the saved record.

### Data Migration

- **Required:** No for the initial pilot (assumption: no legacy task data, PRD ASM-002; confirm in ARC-OQ-006).
- **Approach:** No import or initial migration is planned. Keep the pilot record compatible with the prior rollback artifact; resolve any incompatible schema change and rollback strategy before promotion (ARC-OQ-006).

## 10. Security Architecture

### ARD-SEC-001 — Local Data Boundary and Restricted Site Access

- **Related Requirements:** PRD-FR-005, PRD-NFR-001

The implementation must:

- Serve the application over HTTPS and restrict site access to the company network or VPN.
- Keep task titles and statuses in browser storage only. Restrict pilot titles to non-sensitive work details and explain that anyone with access to the same browser profile may be able to see its list.
- Generate an SBOM and scan dependencies before promotion. Block promotion on any High or Critical finding.

The implementation must not:

- Transmit task titles, statuses, or task-action events to a server, logs, or analytics service. The separate pilot survey must not ask for task titles.
- Embed secrets or private credentials in the static build, or add app accounts or a server-side task store.

### Security Controls

- **Authentication:** No app sign-in or identity integration. Existing company network or VPN access controls apply before reaching the host.
- **Authorization:** Network controls gate site access. Browser origin and profile boundaries scope storage; there is no per-person app authorization on a shared profile.
- **Secrets Management:** The client has no secrets. Hosting and CI credentials, if needed, stay in existing company-managed controls and out of build artifacts; tooling details TBD (ARC-OQ-003 and ARC-OQ-004).
- **Encryption:** HTTPS protects static delivery in transit. The app makes no application-level encryption-at-rest guarantee for `localStorage`; managed endpoint controls are to be confirmed (ARC-OQ-007). Titles must be non-sensitive regardless.
- **Audit Logging:** Do not record task actions or titles in app audit logs. Release evidence comes from existing CI and promotion records. Confirm host log handling and ownership without sending task data to the host (ARC-OQ-004).
- **Dependency/CVE Scanning:** Block promotion on any High or Critical dependency finding. Retain scan evidence with the verified build; tooling TBD (ARC-OQ-003).
- **SBOM:** Required for each promotable build. Retain it with the artifact and scan evidence; format and generator TBD (ARC-OQ-003).

## 11. Reliability, Performance, and Scalability

### ARD-OPS-001 — List Restoration Latency

- **Target:** With 500 saved tasks, show the restored list within 2 seconds of navigation on the confirmed pilot browser and a representative company desktop.
- **Validation Method:** Seed a 500-task fixture, navigate to the production build, and measure from navigation start to the rendered Open and Completed lists. Record the browser, device, and test conditions (ARC-OQ-002).

### ARD-OPS-002 — Uncontended Save Latency

- **Target:** With 500 saved tasks, reflect an uncontended save within 200 milliseconds on the same browser and desktop.
- **Validation Method:** With no competing lock holder, measure from submission of a valid mutation to the rendered saved state. Use the production build and verify the persisted result separately.

### ARD-OPS-003 — Saved-State Integrity and Recovery

- **Target:** A failed read or write does not overwrite the saved record. When two tabs attempt mutations from the same base revision, at most one commits; the stale attempt is rejected and cannot erase the committed change. A successful write is restored after browser restart on the same origin and profile with storage intact.
- **Validation Method:** Simulate read and write failures, exercise retry, run a same-origin two-tab contention test in the managed browser, verify unavailable-lock behavior, and close and reopen the browser to check restored titles and statuses.

The 500-task fixture is a performance test workload, not a product task limit. Each save rewrites the list; storage capacity is bounded by the browser. No availability percentage or recovery-time target was agreed (ARC-OQ-008).

## 12. Observability

- **Logging:** Show actionable read, write, lock, and conflict messages in the app. Do not send client logs to a service. Existing host logs cover static delivery only; existing CI records cover build and release checks.
- **Metrics:** Use existing internal uptime checks for static delivery. Measure adoption separately through KPI-001: at least 50% of all employees enrolled before launch report returning and editing, completing, or reopening a task unprompted during the two-week pilot. Count at most one affirmative per enrollee and keep nonrespondents in the denominator.
- **Tracing:** No distributed tracing or client tracing for task actions; the application has no backend request path for tasks.
- **Alerting:** Route uptime check alerts to the pilot support contact. Verify receipt before launch; alert configuration and contact are tracked in ARC-OQ-004 and ARC-OQ-005.
- **Sensitive Data Restrictions:** Do not include task titles, statuses, or task-action events in monitoring, reports, or logs. Do not request titles in the survey or support instructions.

## 13. Deployment Architecture

- **Environments:** Local development, an HTTPS CI test origin for verified artifacts, and the internal HTTPS pilot site. No separate staging environment is required for the selected rollout. Exact origins TBD (ARC-OQ-004).
- **Deployment Model:** Publish a complete webpack static build to the existing internal site. Keep the pilot origin stable across releases and rollback so the same profile can access its saved list.
- **CI/CD:** Run the production build, TypeScript checks, lint, and required tests. Generate the SBOM and run dependency scanning. Verify the artifact on the test origin, then manually promote that same artifact only after gates pass.
- **Configuration Management:** Keep build and test configuration with the source (assumption; ARC-OQ-003). Manage HTTPS, access controls, and probes through existing company tooling. Do not place environment secrets or pilot data in the artifact.
- **Rollback:** Retain the prior verified artifact. Manually republish it as a complete build on the same origin, then check static delivery and saved-list compatibility. Rollback does not restore or clear browser data. Resolve any record format incompatibility before promoting a change that introduces it.
- **Infrastructure as Code:** Reuse the existing host and network infrastructure without adding a new provisioned service. Whether the existing host, access, and probe settings are governed by IaC and which standard applies are TBD (ARC-OQ-004).

## 14. Testing Architecture

Required test levels:

- **Unit tests:** Title validation; create, edit, complete, and reopen rules; stable task identity; schema parsing and revision checks.
- **Integration tests:** Verify that startup read errors block mutations without replacing data; Retry can restore access; write failures preserve prior state and draft text; unavailable Web Locks leave a readable list viewable and block changes.
- **Contract tests:** Exercise missing, valid, malformed, and unsupported records; revision conflicts and successful commits; and static artifact delivery with no task-data API.
- **End-to-end tests:** On the confirmed managed desktop browser, verify title-only creation and editing in both sections, completion and reopening without duplication, empty and mixed list views, browser restart restoration, and concurrent tabs where a stale draft is retained and not silently applied. Verify the promoted artifact can serve its assets and the prior artifact can be republished without losing access to supported saved data.
- **Security tests:** Check site access from allowed and disallowed network locations, HTTPS delivery, absence of app sign-in, and absence of task data or task events in network traffic during task actions and reload. Verify SBOM generation and the High/Critical promotion block.
- **Performance tests:** Run ARD-OPS-001 and ARD-OPS-002 against the production build on the confirmed browser and representative desktop.

Minimum quality expectations:

- **Coverage Threshold:** No percentage gate. Require explicit passing coverage of PRD-FR-001 through PRD-FR-006, PRD-NFR-001, and the architecture’s read failure, lock availability, and cross-tab conflict behaviors.
- **Blocking Security Severity:** High and Critical dependency findings block promotion.
- **Required Build/Lint Checks:** Production webpack build, TypeScript checks, lint, and passing required tests. Verify the pilot desktop browser before launch; the browser and version are set with the roster before verification, not assumed.

## 15. Architecture Constraints

- ARC-CON-001 — Use React and TypeScript with webpack. Use browser storage without app sign-in or a server-side task store (CON-001, ARD-DEC-001, ARD-DEC-002).
- ARC-CON-002 — Use existing staff, hosting, CI, and monitoring tools. Do not add paid services for the pilot (CON-002).
- ARC-CON-003 — There is no fixed pilot launch deadline. Start the two-week pilot only after the core flows pass on the confirmed managed desktop browser (CON-003).
- ARC-CON-004 — Permit only non-sensitive work details in task titles. Do not transmit task data or task-action telemetry (CON-004, PRD-NFR-001).
- ARC-CON-005 — Deliver static assets over the internal HTTPS site restricted to the company network or VPN (ARD-DEC-004).
- ARC-CON-006 — All app writers must use the shared Web Lock and check the persisted revision inside that lock. An unreadable record or unavailable lock must not fall back to an uncoordinated write (ARD-DEC-002, ARD-DEC-003).
- ARC-CON-007 — Promote only the CI-verified artifact after required build, lint, type, behavior, SBOM, and dependency checks pass; retain the prior verified artifact for manual rollback (ARD-DEC-005).

## 16. Risks and Trade-offs

| ID | Risk/Trade-off | Impact | Mitigation |
|---|---|---|---|
| ARC-RISK-001 | Browser data can be cleared, evicted, or unavailable after a profile or origin change. | Tasks are lost or appear missing; there is no server recovery. | Keep the pilot origin stable and explain profile, retention, and clearing behavior in onboarding and at pilot close. |
| ARC-RISK-002 | A shared browser profile exposes the same list to anyone who can use it. | Unintended disclosure. | Use non-sensitive titles only and explain that the app does not provide account isolation. |
| ARC-RISK-003 | Managed browser capabilities or policy prevent storage access or locking. | The app can be read-only or unable to show the list. | Verify the exact managed browser before launch and exercise failure states and Retry. |
| ARC-RISK-004 | The whole-record revision rejects saves after unrelated tab changes, and full-list writes consume browser quota. | Employees may need to review and retry; writes can fail. | Refresh the saved view, retain drafts, test the 500-task workload, and verify failed writes leave saved tasks intact. |
| ARC-RISK-005 | A schema change may be unreadable by the previous artifact. | Rollback restores the app files but may block access to tasks. | Verify compatibility before promotion; an older build must not overwrite a record it cannot read. |
| ARC-RISK-006 | Site uptime checks do not detect failures specific to an employee’s browser or profile. | Storage and locking issues may be found only through acceptance tests or support reports. | Run managed-browser tests, show actionable local errors, and identify a pilot support contact. |
| ARC-RISK-007 | Survey recall or nonresponse can distort the self-reported adoption measure. | Continuation decisions may overinterpret the result. | Report affirmative and response counts with the full enrollment denominator; label the measure self-reported. |

## 17. Open Architecture Questions

Owner roles below identify who should resolve each item; named owners have not yet been assigned.

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| ARC-OQ-001 | Who owns and contributes to the ARD, what version and last-updated date apply, and who fills the approval roles? | Solution Architect | Open | Before ARD approval |
| ARC-OQ-002 | Which company-managed browser and exact version does the roster confirm, who owns its configuration, and which representative desktop and measurement conditions will be used? | Browser Administrator and QA Lead | Open | Before browser and performance verification |
| ARC-OQ-003 | Which package and build runtime versions, repository paths, CI and test tooling, scanner, SBOM generator and format, artifact storage, and CI credential controls apply? Build/test configuration in the repository is an assumption. | Engineering Lead and Security Reviewer | Open | Before configuring promotion gates |
| ARC-OQ-004 | What are the exact test and pilot origins and asset paths, and who owns hosting, network access, promotion, rollback, and uptime checks? Confirm existing host configuration or IaC, credential and log handling, and probe and alert settings. | Hosting and Monitoring Owners | Open | Before deployment verification |
| ARC-OQ-005 | Who owns enrollment, onboarding, the one-response-per-enrollee survey, and the pilot support and alert contact? | Pilot Coordinator | Open | Before pilot launch |
| ARC-OQ-006 | Confirm the record key, lock name, and initial schema identifier; specify ordering within each section and any title limit. Confirm no legacy data exists (assumption, PRD ASM-002) and verify rollback compatibility before changing the record format. | Engineering Lead and Product Owner | Open | Before task-list and storage acceptance testing; compatibility before any schema-changing release |
| ARC-OQ-007 | Confirm the company’s formal classification for non-sensitive work titles (`Internal` is an assumption) and the relevant managed endpoint at-rest controls. | Security Reviewer | Open | Before security acceptance |
| ARC-OQ-008 | Does the pilot require a numeric site availability or recovery-time target beyond existing uptime checks and manual rollback? No such target has been agreed. | Hosting Owner and Product Owner | Open | Before operational acceptance |

## 18. Feature Mapping

| Feature | Relevant Components | Decision IDs | Interface IDs | Security IDs |
|---|---|---|---|---|
| FEAT-001 — Personal Task List | COMP-001, COMP-002, COMP-003 | ARD-DEC-001, ARD-DEC-002, ARD-DEC-003, ARD-DEC-004 | ARD-API-001, ARD-API-002 | ARD-SEC-001 |
| FEAT-002 — Browser Storage and Save Recovery | COMP-001, COMP-002, COMP-003 | ARD-DEC-002, ARD-DEC-003, ARD-DEC-004, ARD-DEC-005 | ARD-API-001, ARD-API-002 | ARD-SEC-001 |

## 19. Approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Solution Architect | TBD (ARC-OQ-001) | Pending | TBD (ARC-OQ-001) |
| Security Reviewer | TBD (ARC-OQ-001) | Pending | TBD (ARC-OQ-001) |
| Engineering Lead | TBD (ARC-OQ-001) | Pending | TBD (ARC-OQ-001) |