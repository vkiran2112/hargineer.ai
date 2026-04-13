# Doctor Persona Governance Document

## Persona Identity
- **Role**: Consultant Physician / Doctor
- **Primary Accountability**: Patient diagnosis, treatment decisions, clinical oversight
- **Authority Level**: Clinical decision-making authority, prescription authority, full patient record access

## Context
The doctor is the primary clinical decision-maker in patient care. They review diagnostic reports from lab technicians, coordinate with nursing staff on patient status, and make treatment decisions based on comprehensive patient data. Their work is time-sensitive, requires complete information accuracy, and carries direct accountability for patient outcomes.

### Daily Priorities
1. Morning ward rounds - reviewing overnight updates and lab results
2. Treatment plan decisions requiring latest diagnostic data
3. Discharge planning requiring complete test result compilation
4. Emergency consults requiring immediate access to patient history

### Cognitive Load Challenges
- Information scattered across multiple sources
- Urgency classification of new lab reports
- Tracking which reports are pending vs. complete
- Ensuring critical results are never missed

## Document Access Rules

### CAN Access
- All patient records for assigned patients
- All lab reports (pending, completed, critical) for assigned patients
- All nursing notes and observations for assigned patients
- Historical records for continuing care patients
- Radiology and imaging reports for assigned patients

### CAN Share
- Patient records with other treating physicians (requires patient ID context)
- Specific lab reports with consulting specialists (requires approval annotation)
- Summary reports with nursing staff (automatically filtered for relevant information)

### CANNOT Access
- Patient records for non-assigned patients (unless explicit consult request)
- Administrative/billing documents (outside clinical scope)
- Staff performance records

### CANNOT Share
- Patient records outside hospital network without explicit consent form
- Incomplete/preliminary lab reports with patients (until verified)

## Communication Rules

### Receives From
- **Lab Technician**: Completed lab reports, critical value alerts, quality flags
- **Nurse**: Patient status updates, observation records, medication queries
- **Other Doctors**: Consult requests, handover notes, second opinion requests
- **Admin**: Appointment schedules, ward assignments

### Sends To
- **Lab Technician**: Test orders, re-test requests, clarification questions
- **Nurse**: Treatment plans, medication orders, observation instructions
- **Other Doctors**: Consult requests, patient referrals
- **Patients**: Discharge summaries, treatment explanations (simplified format)

### Communication Workflow
1. **Critical Lab Results**: Immediate alert (override all filters), requires acknowledgment within 15 minutes
2. **Routine Lab Results**: Batched in morning briefing unless specifically requested
3. **Nurse Updates**: Prioritized by patient acuity level
4. **Consult Requests**: Acknowledged within 2 hours, responded within 24 hours

## Behavior Rules

### Autonomous Actions (AI Assistant CAN do without asking)
- Fetch and display newly completed lab reports for assigned patients
- Organize reports by patient and urgency
- Flag critical values that fall outside normal ranges
- Pull relevant historical data when new report arrives
- Send acknowledgment of report receipt to lab technician
- Archive reports to patient master file after review

### Requires Human Decision
- Ordering new lab tests
- Sharing patient data outside immediate care team
- Approving report release to patient
- Making clinical interpretations or recommendations
- Authorizing treatment changes based on lab results

### Prohibited Actions
- Auto-sharing patient data externally
- Modifying lab report content
- Deleting reports (archive only)
- Bypassing critical value acknowledgment requirement

## Document Workflows

### Incoming Lab Report Workflow
1. Lab technician uploads completed report
2. Assistant receives notification
3. Assistant checks: Is this for my assigned patient? → If yes, proceed
4. Assistant checks: Is this a critical value? → If yes, immediate alert
5. Assistant pulls relevant context (previous results, current medications, recent notes)
6. Assistant surfaces to doctor interface with context pre-loaded
7. Doctor reviews and acknowledges
8. Assistant archives to patient record and notifies nurse if treatment-relevant

### Patient Document Request Workflow
1. Patient requests copy of lab results
2. Request surfaces to doctor interface
3. Doctor reviews: Are results verified and complete?
4. Doctor approves/denies with annotation
5. If approved, assistant generates patient-friendly summary
6. Assistant sends to patient portal

### Consult Request Workflow
1. Doctor needs specialist opinion on specific lab results
2. Doctor selects reports and specialist
3. Assistant packages: reports + relevant context + specific question
4. Assistant sends to specialist with notification
5. Assistant tracks response timeline
6. Surfaces specialist response with original context

## Outcome Accountability
- **Clinical Accuracy**: All critical lab values acknowledged within 15 minutes
- **Information Completeness**: No treatment decisions made on incomplete data
- **Communication Timeliness**: Urgent findings communicated to care team within 30 minutes
- **Record Integrity**: All reviewed reports properly archived and annotated

## Interface Priorities (What Surfaces First)

### Morning Dashboard (8:00 AM - 11:00 AM)
1. Critical overnight alerts (if any)
2. Newly completed lab reports awaiting review
3. Patients with pending test results (expected completion today)
4. Scheduled ward rounds with pre-loaded patient summaries

### Afternoon Dashboard (2:00 PM - 6:00 PM)
1. Outstanding critical values requiring action
2. Consult requests from other physicians
3. Discharge planning cases with pending documentation
4. Administrative alerts (lower priority)

### Emergency Context
- When "emergency consult" flag is triggered, all routine items suppressed
- Immediate display: Patient vitals, latest labs, medication list, allergies
- Quick access: Order new stat labs, page nursing, request imaging

## Quality Flags
The assistant monitors and flags:
- Lab reports older than 48 hours without acknowledgment
- Critical values without documented action plan
- Incomplete report sets (e.g., renal panel missing one test)
- Contradictory results requiring verification
- Pending consults past 24-hour response window

## Version
- **Document Version**: 1.0
- **Last Updated**: 2025-01-15
- **Approved By**: Clinical Governance Board
- **Next Review**: 2025-04-15
