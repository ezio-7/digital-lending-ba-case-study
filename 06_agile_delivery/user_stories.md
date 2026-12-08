# Product Backlog: User Stories & Acceptance Criteria

Format: *As a <persona>, I want <goal>, so that <benefit>.* Acceptance criteria use Given/When/Then. Estimates are in story points (Fibonacci). Every story traces to a functional requirement (FR) and business requirement (BR); see the RTM in `UAT_Test_Cases_and_RTM.xlsx`.

## Definition of Ready
- Story traces to an FR/BR, AC agreed with PO, dependencies identified, test data known, estimated.

## Definition of Done
- AC met, UAT cases passed, no open P1/P2 defects, events instrumented (FR-18), PO accepted.


## E1 Smart KYC  ·  BR-01: Raise first-attempt KYC success via smart method routing

### US-01 (FR-01) · Must · 5 pts
**As a** loan applicant, **I want** to be offered the most reliable KYC method first (DigiLocker), **so that** I can verify my identity in one attempt.

**Acceptance criteria**
1. Given I have completed my profile, When I reach the KYC step, Then DigiLocker is shown as the recommended option above Aadhaar OTP
2. Given I am on the KYC step, Then Manual Document Upload is not shown until two digital methods have failed or are unavailable

*UAT coverage:* TC-001, TC-002

### US-02 (FR-02) · Must · 5 pts
**As a** loan applicant whose Aadhaar is not linked to my current mobile, **I want** to be switched to DigiLocker automatically when Aadhaar OTP fails, **so that** I don't get stuck or have to restart.

**Acceptance criteria**
1. Given Aadhaar OTP returns 'mobile not linked' or times out, When the error is received, Then I see a one-tap 'Verify with DigiLocker' option on the same screen
2. Given I switch to DigiLocker, Then my already-entered PAN and profile data are retained
3. Given 3 KYC attempts have failed, Then the application moves to 'KYC Rejected' and an assisted-KYC callback is offered (BRL-01)

*UAT coverage:* TC-003, TC-004, TC-005

### US-03 (FR-03) · Should · 8 pts
**As a** loan applicant uploading ID documents, **I want** instant feedback if my photo is blurry or cropped, **so that** my document isn't rejected later.

**Acceptance criteria**
1. Given I capture a document image, When blur/glare/crop score fails threshold, Then submission is blocked and guidance text is shown
2. Given the image passes quality check, Then upload proceeds without additional prompts

*UAT coverage:* TC-006, TC-007

### US-04 (FR-04) · Must · 5 pts
**As a** loan applicant applying at night, **I want** to see whether Video KYC agents are available, and book a slot if not, **so that** I don't wait for an agent who isn't there.

**Acceptance criteria**
1. Given no Video KYC agent is online, When I view KYC options, Then Video KYC shows 'Book a slot' instead of 'Start now'
2. Given I book a slot, Then I receive SMS/WhatsApp confirmation and a reminder 15 minutes before
3. Given agents are online, Then estimated wait time is displayed and refreshed every 30 seconds

*UAT coverage:* TC-008, TC-009, TC-010


## E2 Frictionless Income Check  ·  BR-02: Simplify income verification

### US-06 (FR-06) · Must · 8 pts
**As a** salaried or self-employed applicant, **I want** to verify income through Account Aggregator by default, **so that** I don't hunt for and upload bank statements.

**Acceptance criteria**
1. Given my bank is on the AA network, When I reach income verification, Then AA is the default option
2. Given my bank is not on the AA network, Then PDF upload is shown as the default with a note explaining why
3. Given AA consent fails or times out, Then I can switch to PDF upload without losing progress

*UAT coverage:* TC-013, TC-014, TC-015, TC-016

### US-07 (FR-07) · Must · 5 pts
**As a** applicant uploading a PDF statement, **I want** to upload password-protected statements and know immediately if the period is short, **so that** my upload isn't rejected after I submit.

**Acceptance criteria**
1. Given I upload a password-protected PDF, Then I am prompted for the password and the file is parsed successfully
2. Given my statements cover fewer than 6 months, Then I see which months are missing before submission (BRL-02)
3. Given an incorrect PDF password is entered 3 times, Then I am offered AA or Net Banking as alternatives

*UAT coverage:* TC-017, TC-018, TC-019


## E3 Faster Decisioning  ·  BR-03: Reduce underwriting TAT and walk-aways

### US-08 (FR-08) · Must · 13 pts
**As a** credit risk manager, **I want** auto-decision rules for the 650-699 band and self-employed applicants with AA cash-flow data, **so that** low-risk applications don't wait in the manual queue.

**Acceptance criteria**
1. Given a 650-699 applicant passes AA cash-flow rules, Then the decision is automated within 5 minutes
2. Given the rule set is in shadow mode, Then the auto-decision is logged but the case still routes to manual review
3. Given the kill-switch is enabled, Then all affected segments revert to manual review immediately

*UAT coverage:* TC-020, TC-021, TC-022

### US-09 (FR-09) · Must · 8 pts
**As a** underwriting operations lead, **I want** an SLA timer, age-based sorting and auto-escalation in the manual queue, **so that** no case waits more than 24 hours.

**Acceptance criteria**
1. Given a case is in the queue, Then the remaining SLA time is shown and the queue is sorted oldest-first
2. Given a case reaches 18 hours, Then it is auto-escalated to the Underwriting Lead with an alert
3. Given it is a weekend, Then cases are assigned to the weekend roster

*UAT coverage:* TC-023, TC-024

### US-10 (FR-10) · Should · 5 pts
**As a** applicant awaiting a decision, **I want** to see live status and receive updates, **so that** I know my application is progressing and don't apply elsewhere.

**Acceptance criteria**
1. Given my application is submitted, Then I receive a confirmation with expected decision time
2. Given my case is in review for 12 hours, Then I receive a progress notification
3. Given a decision is made, Then I am notified within 5 minutes via push and SMS

*UAT coverage:* TC-025, TC-026


## E4 Transparent Offers  ·  BR-04: Set expectations early; lift offer acceptance

### US-11 (FR-11) · Should · 8 pts
**As a** loan applicant, **I want** to see an indicative eligible amount before I complete KYC, **so that** I know what to expect before investing time.

**Acceptance criteria**
1. Given I consent to a soft bureau check, When I complete my profile, Then an indicative range (min-max) is displayed
2. Given I decline consent, Then the journey continues without the indicative range
3. Given a soft pull is performed, Then no hard enquiry is recorded on the bureau (BRL-04)

*UAT coverage:* TC-027, TC-028

### US-12 (FR-12) · Should · 8 pts
**As a** approved applicant, **I want** to adjust amount and tenure and understand why my limit is lower, **so that** I can choose an offer that works for me.

**Acceptance criteria**
1. Given I am approved for less than requested, Then the reason category is displayed
2. Given I move the amount/tenure slider, Then EMI, APR and total cost update instantly and never exceed the approved limit (BRL-07)
3. Given I request a re-review, Then a ticket is created and I receive acknowledgement

*UAT coverage:* TC-029, TC-030


## E5 Low-effort Onboarding  ·  BR-05: Reduce OTP and profile effort

### US-13 (FR-13) · Should · 8 pts
**As a** mobile-web applicant, **I want** my profile pre-filled and fewer fields to complete, **so that** I can finish quickly on my phone.

**Acceptance criteria**
1. Given PAN is verified, Then name, DOB and address are pre-filled and editable
2. Given I search for an employer, Then fuzzy matches appear and 'Other' allows free text
3. Then the profile step has no more than 12 mandatory fields

*UAT coverage:* TC-031, TC-032

### US-14 (FR-14) · Could · 3 pts
**As a** applicant signing up, **I want** OTP auto-read and alternate channels if SMS doesn't arrive, **so that** I'm not blocked at step one.

**Acceptance criteria**
1. Given I am on Android, Then the OTP is auto-filled on arrival
2. Given 30 seconds have passed, Then the resend option becomes active
3. Given two OTP attempts fail, Then WhatsApp and voice OTP options are shown

*UAT coverage:* TC-033


## E6 Reliable e-Mandate  ·  BR-06: Increase e-mandate success

### US-15 (FR-15) · Should · 5 pts
**As a** approved applicant setting up repayment, **I want** UPI Autopay suggested by default and to see if my bank supports eNACH, **so that** my mandate succeeds first time.

**Acceptance criteria**
1. Given my EMI is within the UPI mandate limit, Then UPI Autopay is the default option
2. Given I choose Net Banking eNACH, Then banks not live on eNACH are greyed out with an alternative suggested

*UAT coverage:* TC-034, TC-035


## E7 Drop-off Recovery  ·  BR-07: Recover mid-journey drop-offs

### US-05 (FR-05) · Must · 8 pts
**As a** loan applicant who gets interrupted, **I want** to resume my application from where I left off on any device, **so that** I don't re-enter information.

**Acceptance criteria**
1. Given I completed stage N and exit, When I log in again within 30 days, Then I land on stage N+1 with prior data pre-filled
2. Given 30 days have passed, Then the draft is expired and I am informed before starting fresh

*UAT coverage:* TC-011, TC-012

### US-16 (FR-16) · Must · 5 pts
**As a** applicant who dropped off, **I want** a timely reminder with a link to continue, **so that** I can complete my application.

**Acceptance criteria**
1. Given I am inactive for 1 hour at a stage, Then I receive a stage-specific nudge with a resume deep-link
2. Given I have received 3 nudges or opted out, Then no further nudges are sent (BRL-05)
3. Given the current time is outside 9am-9pm, Then the nudge is queued until 9am

*UAT coverage:* TC-036, TC-037, TC-038

### US-17 (FR-17) · Could · 5 pts
**As a** applicant who is stuck, **I want** to request a callback from any screen, **so that** someone helps me complete the application.

**Acceptance criteria**
1. Given I tap 'Request a callback', Then a task with my application context is created in the assisted-sales queue
2. Then I see the expected callback window

*UAT coverage:* TC-039


## E8 Funnel MIS  ·  BR-08: Stage-level funnel visibility

### US-18 (FR-18) · Must · 8 pts
**As a** business analyst, **I want** every stage entry, completion and failure logged with reason codes, **so that** drop-offs can be measured and diagnosed.

**Acceptance criteria**
1. Given any stage event occurs, Then an event with application_id, stage, status, reason_code, channel, device and timestamp is written
2. Then daily event counts reconcile to the applications table within 0.5% (NFR-06)

*UAT coverage:* TC-040, TC-041

### US-19 (FR-19) · Must · 8 pts
**As a** Head of Digital Lending, **I want** a daily-refreshed funnel dashboard with drill-downs and alerts, **so that** I can act on problems within a day.

**Acceptance criteria**
1. Given the dashboard is opened, Then the six KPIs show current vs baseline vs target
2. Given I filter by channel/device/product, Then all visuals update consistently
3. Given a KPI breaches its threshold (e.g., KYC first-pass < 80%), Then the owner receives an email alert

*UAT coverage:* TC-042, TC-043, TC-044


---
**Backlog size:** 19 stories · 128 story points · 8 epics
