# Architecture Requirements Document (ARD)

## Document Metadata

- **Product/Application:** Clinic Online Scheduling
- **Version:** 1.0

---

## 1. Architecture Summary

A React patient application and FastAPI backend let new and established patients book selected routine visits against live availability and reschedule eligible appointments after verification. The existing EHR or practice management system remains authoritative for patients, appointments, and staff schedules. Patients see immediate confirmation when that system accepts a write; an unresolved timeout is not a confirmation.

The application runs in a clinic-approved managed cloud. A separate worker from the same application codebase uses managed PostgreSQL for durable operational work, including reminder scheduling and write reconciliation. The scheduling system’s native messaging service sends verification codes and reminders by text or email. The clinic’s HIPAA risk review, required business associate agreements, and staging validation are production release gates.

## 2. Architecture Drivers

- PRD-FR-001 — Book eligible routine visits against live availability and confirm only after the scheduling system accepts the write. Prevent duplicate bookings across phone and web requests.
- PRD-FR-002 — Verify against the contact already on file before revealing or changing an eligible phone or online appointment. Preserve the original appointment on a rejected move.
- PRD-FR-003 — Send one clinic-timed reminder separate from booking confirmation through the preferred and permitted channel; suppress pending reminders for superseded appointment times.
- PRD-FR-004 — Keep phone and online appointments together in the existing staff schedule without re-entry or a second dashboard.
- PRD-FR-005 — Derive monthly confirmed after-hours online bookings from appointment records without counting reschedules or duplicates.
- PRD-NFR-001 — Protect ePHI throughout scheduling, verification, messaging, and reporting under HIPAA and clinic-approved safeguards.
- PRD-NFR-002 — Enforce one-time code binding, expiration, single use, and retry limits without disclosing appointment existence.
- CON-001 — The clinic is a small healthcare business subject to applicable HIPAA requirements.
- CON-002 — The existing scheduling system is authoritative; self-service depends on its live availability and accepted writes.
- CON-003 — No fixed budget cap or launch deadline has been set.

## 3. Architecture Principles

1. Keep the scheduling system authoritative. Treat local records as operational state, not a second schedule.
2. Minimize ePHI outside the scheduling system. When identity, appointment state, or a write outcome cannot be verified, do not disclose details or claim success.
3. Reuse established repository and platform patterns where appropriate.
4. Keep presentation, orchestration, domain, integration, and persistence concerns separated.

## 4. System Context

### 4.1 Actors

- **New patient** — Books an enabled initial visit using native registration; can later verify and reschedule an eligible appointment.
- **Established patient** — Books an enabled visit using native matching and verification; can verify and reschedule eligible visits booked by phone or online.
- **Clinic scheduling staff** — Continue using the existing schedule for phone booking and daily operations; handle phone fallback.
- **Authorized clinic operations and support staff** — Run the aggregate booking report and review operational exceptions within approved permissions. Role assignments are TBD (ARC-OQ-008).
- **Clinic privacy and security staff** — Approve safeguards, messaging content, agreements, and retention before production.

### 4.2 External Systems

| ID | System | Purpose | Interface | Owner |
|---|---|---|---|---|
| EXT-001 | Existing EHR or practice management scheduling system | Authoritative schedule, patient registration and matching, native verification, appointment reads and writes, and change notifications | Vendor API and event notifications; exact contracts TBD (ARC-OQ-002, ARC-OQ-003) | Clinic owns scheduling workflows and access; existing vendor owns product and interface. Named contacts TBD (ARC-OQ-008). |
| EXT-002 | Existing scheduling system’s native messaging service | Send verification codes and reminders by text or email; expose delivery outcomes | Native lookup-and-send, messaging API, and delivery status interface; exact contracts TBD (ARC-OQ-003, ARC-OQ-005) | Existing vendor operates the service; clinic owns communication policy. |
| EXT-003 | Clinic-approved managed cloud | Host web and worker workloads, database, secrets, backups, and operational telemetry | Managed infrastructure and service interfaces; provider and service choices TBD (ARC-OQ-001) | Clinic approves services and owns tenant governance; provider operates managed services. |

## 5. Technology Stack

| Layer | Technology | Version/Constraint | Rationale |
|---|---|---|---|
| Frontend | React | Use the repository-supported React stack; exact versions TBD (ARC-OQ-001) | Standard frontend technology stack for generated applications. |
| Backend | FastAPI | Use the repository-supported FastAPI stack; exact versions TBD (ARC-OQ-001) | Standard backend API technology stack for generated applications. |
| Data | Clinic-approved managed PostgreSQL | Managed encrypted database; supported major version TBD (ARC-OQ-001) | Persists scoped verification state, write requests, and durable background work without replacing the schedule. |
| Hosting | Clinic-approved managed cloud | Separate web/API and worker processes; use services covered by a BAA where required. Provider and runtime TBD (ARC-OQ-001). | Keeps deployment and recovery manageable for a small clinic while allowing work to continue independently of browser requests. |

## 6. Logical Architecture

### 6.1 Components

#### COMP-001 — Patient Web Application

- **Responsibility:** Present eligible booking, verification, rescheduling, preference capture where approved, and phone fallback. Distinguish accepted, rejected, and unresolved writes.
- **Inputs:** Patient selections, minimum approved identity inputs, one-time codes, and scoped API results.
- **Outputs:** Booking and rescheduling requests, verification requests, and patient-facing status.
- **Dependencies:** COMP-002; no direct vendor or database access.
- **Repository Area:** TBD (ARC-OQ-001).

#### COMP-002 — Scheduling and Verification API

- **Responsibility:** Enforce server-side eligibility and authorization; coordinate native patient registration, matching, and verification; submit live scheduling writes and persist their request identities before calling the vendor.
- **Inputs:** Patient requests, approved clinic rules, and authoritative vendor results.
- **Outputs:** Live slot choices, appointment-scoped verification state, confirmed or unresolved write outcomes, and durable work records.
- **Dependencies:** COMP-003, COMP-005, EXT-001, EXT-002.
- **Repository Area:** TBD (ARC-OQ-001).

#### COMP-003 — Vendor Integration Adapter

- **Responsibility:** Isolate vendor contracts for live availability, patient records, appointment writes, native verification, changes, and messaging. Authenticate inbound notifications and treat them as signals to reread authoritative state.
- **Inputs:** API and worker commands, scheduling notifications, and messaging outcomes.
- **Outputs:** Normalized vendor results and durable work triggers without exposing vendor credentials or internal identifiers to the browser.
- **Dependencies:** EXT-001, EXT-002, COMP-005.
- **Repository Area:** TBD (ARC-OQ-001).

#### COMP-004 — Background Worker

- **Responsibility:** Process reminders and reconcile uncertain writes. Claim durable jobs transactionally, recover abandoned claims, and preserve request identities across retries.
- **Inputs:** Due work, authenticated change triggers, vendor status and appointment reads, and current clinic policy.
- **Outputs:** Reconciled request states, reminder submissions or suppression, delivery state, and operational exceptions.
- **Dependencies:** COMP-003, COMP-005, EXT-001, EXT-002.
- **Repository Area:** TBD (ARC-OQ-001).

#### COMP-005 — Operational Persistence

- **Responsibility:** Store minimal request, verification, and job state in PostgreSQL. Enforce uniqueness for operation and reminder identities and apply approved deletion rules.
- **Inputs:** References, statuses, timestamps, scoped verification state, job claims, and approved audit events.
- **Outputs:** Durable state, due work, and reconciliation links; no authoritative availability or appointment calendar.
- **Dependencies:** EXT-003.
- **Repository Area:** TBD (ARC-OQ-001).

#### COMP-006 — After-Hours Reporting

- **Responsibility:** Count distinct original online bookings from confirmed appointment records using the clinic’s office-hours calendar and time zone. Produce aggregate results, not a staff scheduling interface.
- **Inputs:** Authoritative appointment records, original channel and confirmation timestamp, and approved reporting calendar.
- **Outputs:** Monthly KPI-001 counts and discrepancy indicators.
- **Dependencies:** EXT-001, COMP-003, approved reporting access and record fields (ARC-OQ-006).
- **Repository Area:** TBD (ARC-OQ-001).

### 6.2 Data Flow

1. **Book:** COMP-001 requests eligible slots from COMP-002, which checks clinic rules and queries EXT-001 through COMP-003. The vendor registers or links new patients using its native process. For established patients, native matching must be followed by supported native verification before linking to the record. Ambiguous matches or unsupported verification go to phone fallback without disclosing record details.
2. **Confirm or reconcile:** COMP-002 stores a stable request identity and submits the booking. A verified acceptance returns confirmation in the same flow and updates the existing staff schedule. A conflict returns a request to select another slot. An ambiguous result stays unresolved; COMP-004 uses supported vendor lookup or replay of the same request identity, never a fresh write for that unresolved submission.
3. **Reschedule:** The native lookup-and-send flow uses the existing contact on file and returns no details before verification. Successful code verification establishes an expiring grant scoped to the matched appointment. COMP-002 checks the grant and existing clinic rules before submitting the move. A conflict preserves the original appointment; an uncertain move follows the same reconciliation rules as booking.
4. **Remind:** Authenticated notifications or confirmed application writes trigger the worker to refresh reminder work from the authoritative appointment. Immediately before send, it rechecks current time, status, preference, and permission. It suppresses work for an old time and, when policy allows, schedules the new time. It submits a stable messaging request ID and records submission and delivery outcomes separately. If current state cannot be verified, it does not send based on stale data.
5. **Report:** COMP-006 counts each confirmed original online booking once, using its original confirmation time and the approved local office-hours calendar. Reschedules do not create new booking counts. The first full month establishes the baseline; the clinic sets the target afterward.

## 7. Architecture Decisions

### ARD-DEC-001 — Keep Scheduling and Patient Identity Authoritative in the Existing System

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-004, PRD-NFR-001

**Decision**

Use the existing system for live slots, authoritative writes, staff scheduling, native registration and matching, and supported native established-patient verification. For rescheduling, use its native lookup-and-send flow and return only appointment-scoped access after successful verification. Direct ambiguous identity cases and unavailable verification to the clinic by phone.

**Rationale**

The existing system already owns phone bookings, authoritative patient records, and the staff schedule. Reusing its identity and scheduling functions avoids creating a parallel patient directory or calendar.

**Consequences**

- A vendor outage can temporarily prevent online booking or rescheduling; phone fallback remains available subject to clinic operations.
- Native verification must be proven in staging to support established-patient booking at launch; phone fallback alone does not satisfy that launch requirement.

**Alternatives Considered**

- An application-owned schedule or patient registry would create synchronization, access-control, and duplicate-record risks.
- Matching an established patient without verification was not selected because a match does not establish authority to use the record.

### ARD-DEC-002 — Use Managed Cloud and PostgreSQL With a Separate Worker

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-003, PRD-NFR-001, PRD-NFR-002

**Decision**

Deploy React and FastAPI in the clinic-approved managed cloud, with a separate worker from the same backend codebase. Use managed PostgreSQL for minimal, time-limited verification, reconciliation, and job state. Maintain isolated development, test, staging, and production environments through infrastructure as code. Rehearse rollback and database recovery in staging.

**Rationale**

Durable state and independent work execution support reconciliation and reminders without a separate managed queue or a second scheduling system.

**Consequences**

- Worker claims, backlogs, abandoned claims, and database recovery require operational monitoring and runbooks.
- Restored jobs must be reconciled against authoritative appointment and vendor send state before resuming external effects.

**Alternatives Considered**

- A managed queue with separate consumers was not selected; PostgreSQL can hold both transactional request state and due work for the initial release.
- A stateless application would depend on the vendor to own all reconciliation and reminder state and was not selected.

### ARD-DEC-003 — Confirm Authoritative Writes and Reconcile Unknown Outcomes

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-004

**Decision**

Persist a stable request identity bound to each logical write. Use the vendor’s conflict protection and supported safe replay or request lookup. Return confirmation only on verified acceptance. On rejection, do not retry as though the write succeeded; on uncertainty, reconcile using the original identity. Escalate unresolved outcomes rather than submitting a fresh vendor write.

**Rationale**

Only the scheduling system can resolve conflicts with bookings made by staff. Local controls alone cannot protect against a vendor commit followed by a network timeout.

**Consequences**

- Users can see an unresolved outcome if acknowledgment is unavailable, but the application must not encourage duplicate submission.
- The precise vendor guarantee, request lifetime, and escalation window must be verified (ARC-OQ-002, ARC-OQ-007).

**Alternatives Considered**

- Confirming once a local request is queued would misrepresent the appointment state.
- Automatically creating a new request after a timeout could duplicate a committed write.

### ARD-DEC-004 — Use Native Messaging and Revalidate Before Reminder Send

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-NFR-001, PRD-NFR-002

**Decision**

Use EXT-002 for verification codes and reminders and consume delivery outcomes. Treat appointment events as change signals, not truth. Revalidate the authoritative appointment before sending, retry an ambiguous send only with the same unique request ID, and do not switch channels without approved policy.

**Rationale**

The native service supports both message types and channels, reports outcomes, and supports safe retry of the same send. Reusing it limits the number of systems handling contact information.

**Consequences**

- The worker can suppress a pending old-time reminder but cannot recall a message already accepted by the provider. The event-to-send race and policy for already-sent reminders require staging evidence and clinic approval (ARC-OQ-005).
- Rejected delivery is not successful delivery and never changes the appointment.

**Alternatives Considered**

- External messaging providers were not selected because native capabilities meet the confirmed channel and retry requirements and avoid additional data transfers.
- Sending from notification payloads alone would make duplicate or stale events affect patient communications.

### ARD-DEC-005 — Report Adoption From Authoritative Booking Records

- **Status:** Accepted
- **Related Requirements:** PRD-FR-004, PRD-FR-005, PRD-NFR-001

**Decision**

Use original booking channel, original confirmation time, and stable booking identity from appointment records to compute KPI-001 with the approved local calendar. Keep the report separate from the existing daily schedule; report the result as adoption, not recovered bookings.

**Rationale**

The current missed-call and voicemail data does not show whether those patients eventually booked. Counting confirmed after-hours activity measures use without making that causal claim.

**Consequences**

- The integration must preserve or recover original booking facts even if the appointment is later rescheduled. The field mapping and calendar are launch gates.
- The clinic sets the monthly target after the first full month.

**Alternatives Considered**

- Browser events and booking attempts were not selected as the source because they include nonconfirmed or duplicate activity.

## 8. API and Integration Architecture

### ARD-API-001 — Patient Availability and Booking

- **Type:** REST
- **Operation/Topic:** Availability lookup, booking submission, and scoped outcome lookup; exact methods and paths TBD (ARC-OQ-002).
- **Provider:** COMP-002
- **Consumers:** COMP-001
- **Authentication:** Public eligible-slot discovery; session-bound booking submissions and outcome access. Native verification before linking an established patient record. Session contract TBD (ARC-OQ-003).
- **Versioning:** Application-owned contract; versioning convention TBD (ARC-OQ-002).

**Request/Input Contract**

Patient group, eligible visit type, slot reference, minimum approved booking inputs, and a stable submission identity. Required registration and preference inputs are TBD (ARC-OQ-003, ARC-OQ-005).

**Response/Output Contract**

Eligible live slots and a scoped booking outcome: accepted with permitted confirmation details, rejected with a safe next action, or unresolved without confirmation.

**Error Handling**

Recheck eligibility on submission. Advise a fresh slot selection after an authoritative conflict. Do not confirm while availability or write status is unavailable. A repeated submission with the same identity must not create another booking or permit a change to the original request.

### ARD-API-002 — Appointment Verification and Rescheduling

- **Type:** REST
- **Operation/Topic:** Start challenge, verify code, retrieve scoped appointment, and submit a move; exact methods and paths TBD (ARC-OQ-002).
- **Provider:** COMP-002, backed by the native vendor flow
- **Consumers:** COMP-001
- **Authentication:** Unverified intake receives no appointment details. A valid one-time code establishes a short-lived grant limited to the verified appointment. Exact limits TBD (ARC-OQ-003).
- **Versioning:** Application-owned contract; versioning convention TBD (ARC-OQ-002).

**Request/Input Contract**

Approved lookup inputs, opaque challenge reference, code, and then a grant-bound replacement slot and stable submission identity. The client cannot supply the code recipient.

**Response/Output Contract**

A nondisclosing initiation response, scoped access after verification, and an authoritative or unresolved move outcome. Clinic phone fallback is available without revealing appointment existence.

**Error Handling**

Use nondisclosing errors and enforce expiration, single use, and retry limits. Reject changes outside clinic rules. A rejected replacement preserves the original appointment; reconcile an uncertain result using the original request identity.

### ARD-API-003 — Authoritative Scheduling and Patient Integration

- **Type:** REST (assumption; vendor protocol TBD in ARC-OQ-002).
- **Operation/Topic:** Live availability, patient match and registration, native booking verification, appointment read and conditional write, request reconciliation, and appointment-record reporting. Vendor methods and paths TBD (ARC-OQ-002, ARC-OQ-003, ARC-OQ-006).
- **Provider:** EXT-001
- **Consumers:** COMP-003 on behalf of COMP-002, COMP-004, and COMP-006
- **Authentication:** Scoped vendor service identity; mechanism TBD (ARC-OQ-002).
- **Versioning:** Pin a supported vendor contract and test changes before adoption; exact version TBD (ARC-OQ-002).

**Request/Input Contract**

Required clinic routing and patient inputs, opaque patient and appointment references, slot identity, and stable operation ID on writes. Send only fields needed for the specific operation.

**Response/Output Contract**

Authoritative slot, registration, verification, appointment, and write results. Reporting requires canonical original booking identity, source, and confirmation timestamp; field mapping is TBD.

**Error Handling**

Treat conflicts as definitive rejections and timeouts without evidence as unknown. Reconcile with the supported vendor mechanism under the same request identity. Do not replay outside protection guarantees or perform a cancel-then-create sequence to move an appointment.

### ARD-API-004 — Appointment Change Notifications

- **Type:** Event
- **Operation/Topic:** Appointment change notification; transport, topic or callback path TBD (ARC-OQ-002).
- **Provider:** EXT-001
- **Consumers:** COMP-003 and COMP-004
- **Authentication:** Verify vendor provenance before processing; exact mechanism TBD (ARC-OQ-002).
- **Versioning:** Vendor event contract; supported version TBD (ARC-OQ-002).

**Request/Input Contract**

Appointment reference and available event identity or revision information. Consume only fields needed to trigger an authoritative refresh.

**Response/Output Contract**

Persist a durable refresh trigger before acknowledging processing where the transport supports acknowledgment. The worker reads current appointment state and updates or suppresses pending reminder work.

**Error Handling**

Do not apply appointment fields directly from events. Make duplicate and out-of-order notifications harmless through idempotent refresh and job state. Gap detection and backfill depend on vendor delivery and query guarantees (ARC-OQ-002).

### ARD-API-005 — Native Verification Messaging and Reminder Delivery

- **Type:** REST (assumption; vendor protocol and delivery-status transport TBD in ARC-OQ-005).
- **Operation/Topic:** Native lookup-and-send and code validation, reminder send, and delivery status; vendor operations TBD (ARC-OQ-003, ARC-OQ-005).
- **Provider:** EXT-002 and its associated EXT-001 verification interface
- **Consumers:** COMP-003 on behalf of COMP-002 and COMP-004
- **Authentication:** Scoped service identity; authenticate delivery notifications if used. Mechanisms TBD (ARC-OQ-005).
- **Versioning:** Supported vendor contract; exact version TBD (ARC-OQ-005).

**Request/Input Contract**

Verification uses the native on-file contact and scoped challenge. A reminder send carries the approved template and channel, authorized recipient reference or minimum required contact fields, and the stable send ID. No patient-facing operation can redirect a verification code.

**Response/Output Contract**

Challenge result without pre-verification appointment details, reminder submission acknowledgment, and distinct delivery outcomes. Provider acceptance is not proof of delivery.

**Error Handling**

Retry ambiguous reminder sends only with the original request ID and within the provider’s guarantee. Keep failures and unresolved outcomes distinct; never change the appointment, send over another channel automatically, or treat a rejection as a successful send. Retry windows and follow-up policy are TBD (ARC-OQ-005).

## 9. Data Architecture

### DATA-001 — Patient and Appointment Records

- **Purpose:** Authoritative patient identity, on-file contact, schedule, booking provenance, and current appointment state.
- **System of Record:** EXT-001.
- **Classification:** Restricted; patient-linked scheduling and contact data are handled as ePHI.
- **Retention:** Existing clinic and vendor policy; confirm applicability to the integration (ARC-OQ-004).
- **Key Relationships:** Patient to appointments; authoritative appointment and original booking references link operational records without duplicating full patient charts.

### DATA-002 — Verification Challenge and Scoped Grant

- **Purpose:** Bind native verification to the initiating flow and authorize access only to the verified appointment.
- **System of Record:** Native vendor flow for code validation; COMP-005 for application-side challenge reference and grant state.
- **Classification:** Restricted; security-sensitive and patient-linkable.
- **Retention:** Keep only required state; expiry, deletion, and backup retention TBD (ARC-OQ-003, ARC-OQ-004). Do not persist plaintext codes in PostgreSQL.
- **Key Relationships:** Challenge to session and native attempt; successful grant to the single vendor appointment and permitted operation scope.

### DATA-003 — Scheduling Operation Record

- **Purpose:** Reconcile a booking or move and deduplicate repeated submissions.
- **System of Record:** COMP-005 for application request status; EXT-001 for appointment outcome.
- **Classification:** Restricted; identifiers can be linked to an appointment.
- **Retention:** Clinic-approved operational and reconciliation window, including backups, TBD (ARC-OQ-004, ARC-OQ-007).
- **Key Relationships:** Unique operation ID to request scope, vendor reconciliation reference, status, and authoritative appointment reference if accepted.

### DATA-004 — Reminder Work and Delivery State

- **Purpose:** Track due reminder work, claimed work, superseded times, and send or delivery outcomes.
- **System of Record:** COMP-005 for job state; EXT-001 for appointment state; EXT-002 for provider outcomes. Authority for the communicated preference and permission is TBD (ARC-OQ-005).
- **Classification:** Restricted; appointment-linked work and delivery metadata may be ePHI.
- **Retention:** Keep only information necessary to schedule, deduplicate, and reconcile. Deletion and backup periods TBD (ARC-OQ-004, ARC-OQ-005).
- **Key Relationships:** Job to appointment reference and scheduled occurrence; send identity to provider result. Do not retain full message bodies in the work record.

### DATA-005 — Audit and Reporting Outputs

- **Purpose:** Evidence for access and operational review, plus monthly aggregate KPI reporting. Audit records and aggregates use separate access and retention rules.
- **System of Record:** Clinic-approved audit sink and report store TBD (ARC-OQ-004, ARC-OQ-006); appointment records in EXT-001 remain the source for KPI calculation.
- **Classification:** Restricted for linkable audit records; Internal for clinic-approved aggregate counts without patient identifiers.
- **Retention:** Audit and aggregate retention schedules TBD (ARC-OQ-004, ARC-OQ-006).
- **Key Relationships:** Audit entries use approved actor, action, timestamp, and outcome references. KPI results group distinct original online bookings by confirmation month under the approved calendar.

### Data Migration

- **Required:** No.
- **Approach:** Keep existing patient and appointment records in EXT-001. Validate access to eligible phone bookings in place. If reminder policy includes pre-existing future appointments, initialize eligible reminder jobs from authoritative reads; this is operational initialization, not schedule migration (ARC-OQ-005).

## 10. Security Architecture

### ARD-SEC-001 — HIPAA Boundary and ePHI Minimization

- **Related Requirements:** PRD-NFR-001

The implementation must:

- Protect ePHI in transit and at rest across approved application, vendor, storage, telemetry, and backup boundaries. Limit collection, access, retention, and disclosure to approved purposes.
- Complete the clinic’s documented HIPAA risk review and verify that required BAAs cover the participating vendors and services before production.

The implementation must not:

- Put patient data, contacts, credentials, message bodies, or codes in URLs, general telemetry, or analytics. Do not use production ePHI in lower environments or route it through unapproved services.

### ARD-SEC-002 — Appointment-Scoped Patient Verification

- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-NFR-001, PRD-NFR-002

The implementation must:

- Enforce server-side authorization on every protected read and mutation. Require native established-patient verification before record linking and use the vendor’s on-file contact flow for rescheduling.
- Bind code validation to the challenge, enforce expiry, single use and retry limits, and issue an expiring authorization grant scoped to the verified appointment. Validate these properties across both the vendor and application boundary.

The implementation must not:

- Reveal appointment existence or details before verification, accept a patient-supplied code destination, or let an appointment reference by itself authorize access. If verification is unavailable, direct the patient to call without showing protected details.

### ARD-SEC-003 — Operational Access and Release Assurance

- **Related Requirements:** PRD-NFR-001

The implementation must:

- Separate service and staff privileges, protect secrets and audit records, and review access to sensitive operations. Scan release dependencies, block unresolved high or critical security findings, and produce an SBOM for each release artifact set.

The implementation must not:

- Share production credentials across environments, include secrets in source or browser bundles, or grant patient-facing services unrestricted staff access.

### Security Controls

- **Authentication:** Native patient verification and scoped sessions; least-privilege vendor and cloud workload identities. Staff retain existing scheduling access; authentication for operational and report access is TBD (ARC-OQ-004, ARC-OQ-008).
- **Authorization:** Enforce patient session and appointment scope in FastAPI; restrict reports, audit data, and operational actions to approved clinic roles. Access matrix TBD (ARC-OQ-004).
- **Secrets Management:** Use approved managed secret storage and workload identity where supported. Environment-specific credentials and rotation ownership are TBD (ARC-OQ-001, ARC-OQ-004).
- **Encryption:** Encrypt ePHI in transit and at rest, including applicable database backups and audit storage. Verify vendor messaging boundaries and approved patient-visible content in the risk review; key controls and configuration TBD (ARC-OQ-004).
- **Audit Logging:** Record approved verification, appointment access and change, privileged action, and report access events with minimal necessary metadata. Restrict and protect audit records against unauthorized alteration; event catalog and retention TBD (ARC-OQ-004).
- **Dependency/CVE Scanning:** Scan frontend and backend dependencies and deployable artifacts as applicable; unresolved high or critical security findings block production release. Tooling TBD (ARC-OQ-001).
- **SBOM:** Required for each release artifact set, covering frontend and backend dependencies; format and storage TBD (ARC-OQ-001).

## 11. Reliability, Performance, and Scalability

### ARD-OPS-001 — Scheduling Write Integrity

- **Target:** At most one confirmed appointment per submitted booking for a single competing slot, no duplicate from replay of the same request, no confirmation without verified acceptance, and no loss of the original appointment on a rejected move.
- **Validation Method:** Test concurrent phone and online bookings for the same slot, move conflicts, a timeout after vendor commit, a timeout with no commit, repeated submissions, and worker restart during reconciliation. Compare the staff schedule and request outcomes with authoritative vendor records.

### ARD-OPS-002 — Reminder Integrity and Timing

- **Target:** One reminder send for an eligible occurrence under approved policy; no duplicate due to job or send retries; no pending reminder sent for a superseded time observed before provider submission. Allowed timing deviation is TBD (ARC-OQ-007).
- **Validation Method:** Exercise text and email, duplicate and out-of-order events, staff cancellation or moves, delays, worker restart, and ambiguous send results. Compare due and submission timestamps and provider outcomes. Test concurrent appointment changes around dispatch to establish what the vendor can prevent before acceptance (ARC-OQ-005).

### ARD-OPS-003 — Booking Response and Capacity

- **Target:** Numeric response-time and supported load targets for live availability, booking, and rescheduling are TBD (ARC-OQ-007). An accepted synchronous write must return confirmation in the same flow without staff approval.
- **Validation Method:** Measure realistic staging traffic, concurrent writes, worker backlog, and vendor latency. Record throughput and response-time distributions, obtain clinic sign-off on numeric thresholds, and rerun the scenarios against those thresholds before launch.

### ARD-OPS-004 — Outage and Restore Recovery

- **Target:** Recovery-time, recovery-point, and backlog-clearance targets are TBD (ARC-OQ-007). While the system cannot verify current state, it must not claim unverified success or send reminders based on stale data.
- **Validation Method:** Interrupt vendor calls and notifications, restart the worker mid-job, and rehearse a database restore in staging. Measure restoration and backlog clearance and check for unresolved writes, duplicate sends, or inconsistent appointments before reopening outbound work.

## 12. Observability

- **Logging:** Use structured operation outcomes and opaque correlation IDs across API, worker, and adapter. Keep routine logs separate from restricted audit and reconciliation records.
- **Metrics:** Record vendor latency and error rates, booking outcomes, age of unresolved writes, event and reminder lag, worker backlog, and provider acceptance, rejection, and delivery outcomes. Count KPI-001 from appointment records, not telemetry.
- **Tracing:** Correlate web requests and background jobs through opaque identifiers. Exclude request bodies, contact details, and patient or appointment identifiers from trace attributes.
- **Alerting:** Alert on sustained vendor failures, reconciliation buildup, stalled workers, delayed reminders, and messaging failures. Thresholds, recipients, and escalation paths are TBD (ARC-OQ-007, ARC-OQ-008).
- **Sensitive Data Restrictions:** Apply allowlisted telemetry fields and verify with sample outputs that logs and traces contain no unapproved patient data, codes, message text, or secrets. Use synthetic test data outside production.

## 13. Deployment Architecture

- **Environments:** Isolated development, test, staging, and production environments with separate access, credentials, and storage. Use the vendor’s test interfaces or approved substitutes without production ePHI; staging must prove the actual vendor contract before launch.
- **Deployment Model:** React frontend and FastAPI API on approved managed cloud services, plus a separate worker process from the same backend codebase and managed PostgreSQL. Concrete network layout and runtime choices are TBD (ARC-OQ-001).
- **Configuration Management:** Separate environment configuration, secrets, and clinic policy. Version and control changes to visit rules, office hours, reminder policies, and verification settings; approval and ownership TBD (ARC-OQ-003, ARC-OQ-005, ARC-OQ-006, ARC-OQ-008).
- **Rollback:** Rehearse rollback and database recovery in staging. Preserve durable request identities across compatible releases; after restore, pause outbound writes and sends until in-flight or restored work is reconciled. Application rollback does not undo accepted vendor appointments or messages. Cutover and runbook ownership TBD (ARC-OQ-008).
- **Infrastructure as Code:** Define environment resources and access policies as code. Tooling, state protection, and ownership are TBD (ARC-OQ-001, ARC-OQ-008).

## 14. Testing Architecture

Required test levels:

- Unit tests — Validate clinic rules, code and grant lifecycle, request state transitions, reminder eligibility, and report time classification.
- Integration tests — Verify PostgreSQL claims, replay and deduplication, operation reconciliation, job recovery, and retention enforcement.
- Contract tests — Verify vendor availability, conflicts and uncertain writes, native identity flows, notifications, delivery results, and original booking fields.
- End-to-end tests — Cover first and established patient after-hours bookings, a phone booking rescheduled after verification, code failure and phone fallback, combined staff schedule, each reminder channel, and KPI counting against known appointments.
- Security tests — Verify scoped access for patients and staff, non-disclosure before verification, code limits, secrets and encryption configuration, approved message content, and telemetry redaction.
- Performance tests, where applicable — Exercise agreed staging load, response-time and reminder timing targets, and recovery scenarios under ARC-OQ-007.

Minimum quality expectations:

- **Coverage Threshold:** Every critical booking, verification, rescheduling, and reminder path must have passing coverage, including relevant conflict, timeout, and authorization failures. No line-coverage percentage was agreed; the threshold is workflow coverage.
- **Blocking Security Severity:** Unresolved high and critical security findings block a production release.
- **Required Build/Lint Checks:** Frontend and backend builds, lint checks, and tests must pass. Produce an SBOM for the release.

## 15. Architecture Constraints

- ARC-CON-001 — The implementation must follow the mandated technology stack in Section 5: React for the frontend and FastAPI for the backend.
- ARC-CON-002 — Meet the clinic’s applicable HIPAA obligations. Use clinic-approved managed cloud and messaging services, verify required BAAs, and document the clinic’s risk review before handling production ePHI.
- ARC-CON-003 — EXT-001 is the only authoritative appointment schedule. No separate staff scheduling dashboard or replacement calendar is in scope.
- ARC-CON-004 — Managed PostgreSQL holds only necessary application state under clinic-approved deletion schedules. No patient chart or schedule migration is in scope.
- ARC-CON-005 — Keep four isolated environments, use infrastructure as code, and rehearse rollback and database recovery in staging before production.
- ARC-CON-006 — No fixed budget cap or launch deadline has been set. Production readiness depends on satisfying the agreed release gates.

## 16. Risks and Trade-offs

| ID | Risk/Trade-off | Impact | Mitigation |
|---|---|---|---|
| ARC-RISK-001 | Vendor timeout or replay window is misunderstood. | Duplicate appointments, lost reschedule intent, or misleading confirmation. | Verify conflict and recovery semantics in staging; persist stable request IDs, escalate uncertainty, and avoid a fresh write for the same intent. |
| ARC-RISK-002 | Native verification for established booking is unavailable, matching is ambiguous, or an on-file contact is outdated. | Loss of self-service coverage or misdirected communication. | Make native verification a launch gate for established booking, use generic phone fallback, and review approved messaging content and contact policies. |
| ARC-RISK-003 | Change notifications are late or missed, or the appointment changes after the final read but before provider acceptance. | A reminder may be delayed or refer to a superseded time. | Revalidate before sending, assess recovery for notification gaps, test the dispatch race, and document the residual limit and clinic policy for messages already accepted. |
| ARC-RISK-004 | PostgreSQL outage or restore interrupts jobs or revives older work. | Reminder delays or unknown scheduling outcomes. | Use recoverable claims, verify stable vendor identities, rehearse restore, and reconcile before resuming external actions. |
| ARC-RISK-005 | The appointment system overwrites original booking facts or the calendar is misconfigured. | Incorrect after-hours counts. | Verify field preservation across changes and run fixtures for channel, duplicates, local boundaries, and reschedules. Treat the resulting count as adoption only. |
| ARC-RISK-006 | Default logs, integrations, or backups retain more ePHI than approved. | Unauthorized exposure or retention beyond policy. | Use minimal payloads, allowlisted telemetry, approved services, retention verification, and documented privacy review. |

## 17. Open Architecture Questions

Owners below are proposed roles (assumption). Exact implementation choices and target values remain TBD until decided or validated.

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| ARC-OQ-001 | Which cloud services, runtime and PostgreSQL versions, repository areas, secret and key services, scanning tools, SBOM format, and infrastructure-as-code tools will be used? | Platform and application leads | Open | TBD; resolve before implementation or provisioning as applicable. |
| ARC-OQ-002 | What are the application and vendor API routes, schemas, versions, and authentication mechanisms? Which conflict, safe replay or lookup, retry-window, event-order, and event-gap guarantees apply, including to staff-made changes? | Integration lead and scheduling vendor | Open | TBD; contract and staging evidence required before launch. |
| ARC-OQ-003 | Which routine visit types, reschedule rules, inputs, proxy-booking rules, and patient-match behaviors apply? Confirm native established-patient verification, on-file challenge semantics, retries, expiry, single use, and session binding. | Clinic operations, privacy lead, and integration lead | Open | TBD; required before production patient flows are enabled. |
| ARC-OQ-004 | Which BAAs, approved services, audit store and event catalog, access roles, key controls, message contents, and deletion schedules apply to operational records, telemetry, and backups? | Clinic privacy and security lead | Open | TBD; production approval gate. |
| ARC-OQ-005 | What are the reminder lead time, preferred-channel and permission authority, rules for existing phone appointments, late bookings, opt-outs, missing contacts, failed or uncertain sends, and moves after a reminder goes out? Confirm vendor send and delivery contracts, the deduplication window, and whether vendor-side checks can close the read-to-send race. | Clinic operations, privacy lead, and integration lead | Open | TBD; required before reminder activation. |
| ARC-OQ-006 | Which appointment fields preserve original confirmation and channel, and what time zone, holidays, office hours, and reporting access govern KPI-001? What monthly target follows the baseline? | Clinic operations and integration lead | Open | Reporting rules before launch; target after the first full month. |
| ARC-OQ-007 | What numeric response-time, load, reminder timing, recovery-time, recovery-point, backlog, reconciliation, and alert thresholds will the clinic approve after realistic staging measurement? What accessibility acceptance targets apply? | Integration lead, operations lead, and clinic owner | Open | TBD; verify approved targets and acceptance evidence before launch. |
| ARC-OQ-008 | Who owns release, support, vendor escalation, configuration, exception handling, and recovery? What rollout, staff training, and phone fallback guidance apply, including cancellation guidance if standalone online cancellation remains excluded (assumption)? | Clinic leadership and operations | Open | TBD; approve the operating plan before launch. |

## 18. Feature Mapping

| Feature | Relevant Components | Decision IDs | Interface IDs | Security IDs |
|---|---|---|---|---|
| FEAT-001 | COMP-001, COMP-002, COMP-003, COMP-004, COMP-005 | ARD-DEC-001, ARD-DEC-002, ARD-DEC-003 | ARD-API-001, ARD-API-003 | ARD-SEC-001, ARD-SEC-002, ARD-SEC-003 |
| FEAT-002 | COMP-001, COMP-002, COMP-003, COMP-004, COMP-005 | ARD-DEC-001, ARD-DEC-002, ARD-DEC-003, ARD-DEC-004 | ARD-API-002, ARD-API-003, ARD-API-005 | ARD-SEC-001, ARD-SEC-002, ARD-SEC-003 |
| FEAT-003 | COMP-003, COMP-004, COMP-005 | ARD-DEC-002, ARD-DEC-004 | ARD-API-003, ARD-API-004, ARD-API-005 | ARD-SEC-001, ARD-SEC-003 |
| FEAT-004 | COMP-002, COMP-003, COMP-005, COMP-006 | ARD-DEC-001, ARD-DEC-003, ARD-DEC-005 | ARD-API-003 | ARD-SEC-001, ARD-SEC-003 |