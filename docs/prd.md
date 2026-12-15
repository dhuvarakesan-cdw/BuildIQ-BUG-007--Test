# Product Requirements Document (PRD)

## Document Metadata

- **Product/Application:** Clinic Online Scheduling
- **Version:** 1.0

---

## 1. Executive Summary

Give new and established patients a way to book selected routine visits outside office hours, reschedule eligible appointments online, and receive a reminder by text or email. Confirm bookings as soon as the clinic’s existing scheduling system accepts them, without waiting for staff approval.

Staff continue to use the existing electronic health record (EHR) or practice management schedule as their single view of the day’s phone and online appointments.

## 2. Problem Statement

Patients can only book by phone during office hours. The clinic reports losing bookings as a result and tracks missed calls or after-hours voicemails, but does not track whether those patients eventually book. The current data shows unmet demand for access to scheduling, but does not quantify lost bookings.

## 3. Product Vision

Patients can secure an eligible appointment when it’s convenient for them and change it without calling when clinic rules allow. Staff see the same confirmed schedule regardless of how each appointment was booked.

## 4. Goals and Success Measures

### 4.1 Goals

- Make routine visits bookable online outside office hours for new and established patients.
- Let patients reschedule eligible visits after verifying their identity and receive reminders through their preferred channel.
- Keep phone and online appointments together in the schedule staff already use.

### 4.2 Success Measures

| ID | Measure | Baseline | Target | Measurement Method |
|---|---|---:|---:|---|
| KPI-001 | Monthly confirmed after-hours online bookings | First full month after launch | Set after the baseline month (OQ-006) | Count distinct original online bookings in appointment records whose confirmation falls outside the clinic’s office hours. Exclude reschedules and duplicate records. Confirm reporting rules in OQ-006. |

This measures use of after-hours booking, not how many appointments would otherwise have been lost.

## 5. Scope

### 5.1 In Scope

- Online booking against live availability for selected routine visit types for both patient groups, with immediate confirmation after scheduling-system acceptance.
- Online rescheduling for eligible phone and online bookings under existing clinic rules, using a one-time code sent to the contact already on file for the appointment.
- One reminder separate from booking confirmation, sent by text or email according to patient preference at a clinic-configured lead time.
- A combined daily schedule in the existing EHR or practice management system, and appointment-record reporting for KPI-001.

### 5.2 Out of Scope

- Online booking for visit types not selected for launch.
- A separate staff scheduling dashboard or replacement for the existing scheduling system.
- Online cancellation as a standalone action and patient-selected reminder timing (assumption; see OQ-008).

## 6. Personas and Users

### PERSONA-001 — New Patient

- **Description:** A patient seeking a first appointment with the clinic.
- **Primary Need:** Find and confirm an eligible routine visit online.
- **Key Pain Point:** Must currently reach the clinic by phone during office hours to book.

### PERSONA-002 — Established Patient

- **Description:** A patient who already receives care from the clinic.
- **Primary Need:** Book a routine visit, change an eligible appointment, and receive a reminder.
- **Key Pain Point:** Must currently rely on office-hours phone access to book.

### PERSONA-003 — Clinic Scheduling Staff

- **Description:** Staff who book visits by phone and use the clinic’s existing schedule.
- **Primary Need:** See the day’s phone and online appointments in one place.
- **Key Pain Point:** Online booking would create a second schedule to check if it did not update the existing system.

## 7. Assumptions and Dependencies

### Assumptions

- ASM-001 — The first release adds online scheduling without removing phone booking (assumption).
- ASM-002 — Standalone online cancellation is not part of the first release (assumption; see OQ-008).

### Dependencies

- DEP-001 — The existing EHR or practice management system supports live availability and accepts bookings and reschedules. Integration testing must verify how it handles competing requests and uncertain write outcomes (OQ-005).
- DEP-002 — The clinic must supply the eligible visit types, existing rescheduling rules, and reminder lead time (OQ-001, OQ-003).
- DEP-003 — Text and email delivery depend on approved services, usable contact details, and the clinic’s communication and privacy rules (OQ-003, OQ-004).
- DEP-004 — Appointment records must support identifying original online bookings and their confirmation times for reporting (OQ-006).

## 8. Functional Requirements

### PRD-FR-001 — Book and Confirm a Visit

- **Priority:** Must
- **Feature:** FEAT-001
- **Persona:** PERSONA-001, PERSONA-002

**Requirement**

The system shall let new and established patients book enabled routine visits online using live availability and confirm immediately when the existing scheduling system accepts the booking.

**Business Rationale**

Patients can secure a visit without waiting for the clinic to open or for staff to approve the booking.

**Acceptance Criteria**

1. Outside office hours, a new patient and an established patient can each select an enabled visit type and book an available slot. A type not enabled for that patient group cannot be booked online.
2. After the scheduling system accepts a booking, the patient sees a confirmation in the same flow without staff approval, and the existing schedule contains the confirmed appointment.
3. If a phone or online booking takes the displayed slot before submission, the later request creates no second appointment and the patient is told to choose another slot.
4. If live availability is unavailable or the booking outcome cannot be verified, the application does not show a confirmation. In an integration timeout test, repeating the same submission does not create a duplicate appointment.

---

### PRD-FR-002 — Verify and Reschedule a Visit

- **Priority:** Must
- **Feature:** FEAT-002
- **Persona:** PERSONA-001, PERSONA-002

**Requirement**

The system shall verify patients with a one-time code sent to the contact already on file for the appointment before revealing appointment details or allowing an eligible reschedule. It shall apply the clinic’s existing rescheduling rules to bookings made by phone or online.

**Acceptance Criteria**

1. A patient who enters a valid code can view the associated eligible appointment and move it to a live available slot, whether the original appointment was booked by phone or online. The existing schedule reflects the new time without a second active appointment.
2. When the patient cannot receive the code or does not provide a valid code, the flow reveals no appointment details, makes no change, and offers the clinic phone number for help. Entering a different contact does not redirect the code from the contact on file.
3. A verified user whose appointment falls outside the clinic’s rules cannot complete the change online; the original appointment remains in place.
4. If the replacement slot is no longer available, the original appointment stays in place. If the outcome is uncertain, the application does not report success until the scheduling system confirms the change.

---

### PRD-FR-003 — Send an Appointment Reminder

- **Priority:** Must
- **Feature:** FEAT-003
- **Persona:** PERSONA-001, PERSONA-002

**Requirement**

The system shall send one reminder, separate from booking confirmation, by the patient’s preferred text or email channel at the clinic-configured lead time, subject to the clinic’s communication rules.

**Acceptance Criteria**

1. For test appointments scheduled before the reminder cutoff, a text preference produces a single reminder send through the text service and an email preference produces a single reminder send through the email service at the configured lead time. Neither sends through the unselected channel.
2. If an appointment is rescheduled before its pending reminder is sent, no reminder goes out for the superseded time. When the new time is still beyond the reminder cutoff, the pending reminder reflects the new time.
3. A rejected send is not recorded as successful and does not change the appointment. Handling for appointments inside the cutoff, unavailable contact details, and delivery failures remains open (OQ-003).

---

### PRD-FR-004 — Show One Daily Schedule

- **Priority:** Must
- **Feature:** FEAT-004
- **Persona:** PERSONA-003

**Requirement**

The system shall make confirmed online bookings and accepted online reschedules visible alongside phone bookings in the existing EHR or practice management daily schedule.

**Acceptance Criteria**

1. Staff open the existing schedule for a day with one phone booking and one confirmed online booking. Both appear without staff re-entering the online booking or opening a second dashboard.
2. After an accepted online reschedule, the appointment appears at the new time and not at the old time. Other phone bookings remain unaffected.

---

### PRD-FR-005 — Measure After-Hours Bookings

- **Priority:** Must
- **Feature:** FEAT-004
- **Persona:** PERSONA-003

**Requirement**

The system shall enable the clinic to calculate KPI-001 from appointment records using booking channel, confirmation time, and clinic office hours.

**Acceptance Criteria**

1. Given records for an after-hours online booking, an office-hours online booking, a phone booking, and an online reschedule, only the after-hours original online booking counts.
2. An unconfirmed attempt does not count, and duplicate records for the same confirmed booking do not increase the count.

## 9. Non-Functional Requirements

### PRD-NFR-001 — HIPAA Safeguards

- **Category:** Compliance
- **Priority:** Must

**Requirement**

The system shall protect electronic protected health information (ePHI) in scheduling, identity verification, messaging, and reporting under HIPAA and the clinic’s approved safeguards.

**Acceptance Criteria**

1. Unverified patient sessions cannot retrieve protected appointment details, including through direct access to an appointment link. After verification, a patient session cannot access appointments not bound to that verification. Unauthorized staff accounts cannot access protected scheduling data.
2. Security validation verifies encryption in transit and at rest wherever the scheduling solution transmits or stores ePHI. Sample messages and operational logs contain no patient information beyond the clinic’s approved content and access rules.
3. Before launch, the clinic documents its HIPAA risk review for the scheduling and messaging flows, verifies that required business associate agreements are in place, and approves any remaining risks and controls (OQ-004).

### PRD-NFR-002 — One-Time Code Protection

- **Category:** Security
- **Priority:** Must

**Requirement**

The system shall bind one-time codes to the applicable verification request and enforce expiration, single use, and retry limits under the clinic’s approved policy (OQ-004).

**Acceptance Criteria**

1. A used code, expired code, or code issued for a different verification request cannot unlock the appointment or authorize a change.
2. Test attempts beyond the configured retry limit are blocked without revealing whether an appointment exists.

## 10. User Journeys

### JOURNEY-001 — Book After Hours

1. A patient selects whether they are new or established and chooses an enabled routine visit type.
2. They select a live available slot and submit the booking.
3. The scheduling system accepts it, the patient sees confirmation, and the visit appears in the staff schedule. The appointment record supports after-hours reporting.

**Related Requirements:** PRD-FR-001, PRD-FR-004, PRD-FR-005, PRD-NFR-001

### JOURNEY-002 — Reschedule a Phone Booking

1. A patient requests access to an existing appointment and receives a one-time code at the contact already on file.
2. After verification, the patient selects a replacement slot allowed by the clinic’s rules.
3. Once accepted, the new time appears in the existing schedule and any pending reminder for the old time is suppressed. If the patient cannot receive the code, they are directed to call the clinic without seeing appointment details.

**Related Requirements:** PRD-FR-002, PRD-FR-003, PRD-FR-004, PRD-NFR-001, PRD-NFR-002

### JOURNEY-003 — Receive a Reminder

1. The patient’s text or email preference is available for an eligible appointment.
2. At the clinic-configured lead time, the service sends the reminder once through the selected channel, separate from the booking confirmation.
3. The appointment stays booked regardless of the messaging outcome.

**Related Requirements:** PRD-FR-003, PRD-NFR-001

## 11. Feature Breakdown

### FEAT-001 — Online Booking

- **Summary:** Live routine-visit availability and immediate confirmation upon acceptance.
- **Priority:** Must
- **Related Requirements:** PRD-FR-001, PRD-NFR-001

### FEAT-002 — Verified Rescheduling

- **Summary:** One-time-code verification and policy-based rescheduling for phone and online appointments.
- **Priority:** Must
- **Related Requirements:** PRD-FR-002, PRD-NFR-001, PRD-NFR-002

### FEAT-003 — Appointment Reminders

- **Summary:** One clinic-timed reminder by preferred text or email.
- **Priority:** Must
- **Related Requirements:** PRD-FR-003, PRD-NFR-001

### FEAT-004 — Schedule and Reporting

- **Summary:** One daily staff schedule in the existing system, with appointment records supporting after-hours reporting.
- **Priority:** Must
- **Related Requirements:** PRD-FR-004, PRD-FR-005, PRD-NFR-001

## 12. Constraints

- CON-001 — The clinic is a small healthcare business and the solution must meet applicable HIPAA requirements.
- CON-002 — The existing EHR or practice management system is the authoritative schedule. Online booking and rescheduling depend on its availability and acceptance of writes.
- CON-003 — No fixed budget cap or launch deadline has been set.

## 13. Risks

Impact and likelihood are planning estimates (assumption).

| ID | Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| RISK-001 | Competing phone and online requests or retries create duplicate bookings. | High | Medium | Test concurrent requests and uncertain write outcomes; never confirm a booking without acceptance. |
| RISK-002 | Patients with outdated contacts cannot verify, or a message reaches the wrong recipient. | High | Medium | Use the on-file contact for verification, offer phone fallback, and review messaging content and contact-handling rules before launch. |
| RISK-003 | The integration cannot reliably identify original booking channel and confirmation time. | Medium | Medium | Validate reporting against known phone, online, and rescheduled test appointments before launch. |
| RISK-004 | After-hours bookings are mistaken for bookings the clinic would otherwise have lost. | Medium | Medium | Report after-hours bookings as an adoption measure, not incremental bookings recovered. |

## 14. Open Questions

Owners are proposed roles (assumption).

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| OQ-001 | Which visit types and booking rules apply to each patient group, and what existing rescheduling cutoffs or exceptions must be configured? | Clinic operations | Open | TBD |
| OQ-002 | What patient details are required at booking, and how will the system match established patients and create or link records for new patients without duplicates? Who may book or manage visits on a patient’s behalf? | Clinic operations and integration lead | Open | TBD |
| OQ-003 | What reminder lead time, preference and consent workflow, and rules for phone-booked appointments, late bookings, opt-outs, missing contacts, failed sends, and reschedules after a reminder has already gone out apply? | Clinic operations and privacy lead | Open | TBD |
| OQ-004 | Which vendors, agreements, message contents, data retention rules, audit controls, and one-time-code expiration and retry settings will the clinic approve? | Clinic privacy and security lead | Open | TBD |
| OQ-005 | How does the integration handle simultaneous bookings, failed reschedules, outages, and uncertain writes, and who resolves any discrepancies? What availability, responsiveness, and accessibility acceptance targets should apply? | Integration lead | Open | TBD |
| OQ-006 | What office-hours calendar and time zone define after-hours, which appointment-record fields support the report, and what monthly target will the clinic adopt after the baseline month? | Clinic operations | Open | After the first full month for the target; reporting rules needed before launch. |
| OQ-007 | What launch date, rollout approach, release owner, and staff training and support plan will the clinic adopt? | Clinic leadership | Open | TBD |
| OQ-008 | Is standalone online cancellation explicitly excluded from launch, and how should patients be directed to cancel if it is? | Clinic operations | Open | TBD |

## 15. Release and Rollout Considerations

- **Target Release:** Initial online scheduling release; no fixed launch date (OQ-007).
- **Rollout Approach:** TBD (OQ-007). Before rollout, verify the patient flows, combined staff schedule, reporting, and HIPAA safeguards against the Must-priority acceptance criteria.
- **Migration Considerations:** No replacement schedule is in scope. Confirm that eligible existing phone bookings can be rescheduled without re-entry or patient-record duplication (OQ-002, OQ-005).
- **Training/Support Considerations:** Prepare staff to use the existing daily schedule, assist patients who cannot receive a code, and handle unresolved booking or reminder issues. Ownership and training details are open (OQ-005, OQ-007).

## 16. Definition of Product Success

The product is successful when:

- New and established patients can confirm eligible visits after hours, verify and reschedule eligible appointments, and receive reminders through their preferred channel while staff continue to use one schedule.
- The clinic establishes the first full month’s KPI-001 baseline and subsequently meets the monthly target it sets from that baseline.
- All Must-priority requirements are accepted.
- Required quality, security, and compliance outcomes are evidenced.