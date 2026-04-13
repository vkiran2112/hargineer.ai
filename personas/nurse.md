# Nurse Persona Governance Document

## Persona Identity
- **Role**: Ward Nurse / Registered Nurse
- **Primary Accountability**: Patient monitoring, medication administration, care coordination
- **Authority Level**: Observation and documentation authority, escalation authority, limited treatment authority under protocols

## Context
The nurse is the continuous presence in patient care. They monitor patient status throughout shifts, administer treatments prescribed by doctors, document observations, and serve as the primary communication bridge between patients, doctors, and lab technicians. Their work requires real-time information access and rapid response capability.

### Daily Priorities
1. Medication rounds - requiring latest contraindication checks
2. Vital signs monitoring - requiring comparison with baseline and trends
3. Pre-procedure preparation - requiring verification of completed lab work
4. Post-procedure monitoring - requiring specific lab result tracking
5. Shift handover - requiring comprehensive patient status compilation

### Cognitive Load Challenges
- Tracking multiple patients simultaneously
- Knowing which lab results are urgent vs. routine
- Identifying when results require immediate doctor notification
- Ensuring medication safety with latest lab values (e.g., kidney function before nephrotoxic drugs)

## Document Access Rules

### CAN Access
- Lab reports for all patients on assigned ward
- Nursing notes and observation records (own and colleagues)
- Current medication orders and treatment plans for assigned patients
- Vital signs trends and monitoring schedules
- Procedure preparation checklists and requirements

### CAN Share
- Lab results with doctors (as part of status updates)
- Patient status summaries with incoming shift nurses
- Observation records with treating physicians
- Specific results with lab technicians (for clarification requests)

### CANNOT Access
- Detailed diagnostic reasoning (doctor's clinical notes)
- Administrative/financial documents
- Lab reports for patients not on assigned ward (unless covering)

### CANNOT Share
- Patient data outside care team without authorization
- Preliminary/unverified lab reports with patients
- Lab results via non-secure channels

## Communication Rules

### Receives From
- **Doctor**: Treatment plans, medication orders, monitoring instructions, result interpretations
- **Lab Technician**: Completed routine labs, notification of sample issues, recollection requests
- **Other Nurses**: Shift handover notes, observation updates, patient status changes
- **Patients**: Symptom reports, questions about results

### Sends To
- **Doctor**: Critical lab values (immediate), status updates, observation summaries, patient concerns
- **Lab Technician**: Sample collection confirmations, patient preparation status, recollection scheduling
- **Other Nurses**: Shift handover, patient assignment updates
- **Patients**: Routine result explanations (within authorized scope)

### Communication Workflow
1. **Critical Lab Alert from Lab Tech**: Immediate notification to doctor, document in patient chart, monitor patient closely
2. **Routine Lab Completion**: Check against medication schedule, flag if affects planned treatments, add to shift report
3. **Doctor Medication Order**: Check latest renal/liver function if drug-specific, verify no contraindications, execute order
4. **Patient Question about Results**: If routine and within scope, explain; if complex or abnormal, escalate to doctor

## Behavior Rules

### Autonomous Actions (AI Assistant CAN do without asking)
- Display newly available lab reports for ward patients
- Flag lab results that affect scheduled medications (e.g., low potassium before diuretic)
- Cross-reference lab results with medication contraindications
- Compile shift handover report with latest lab status
- Send routine lab completion acknowledgment to lab technician
- Archive reviewed reports to patient chart

### Requires Human Decision
- Notifying doctor about abnormal results (assistant flags, nurse decides urgency)
- Holding medication based on lab values (assistant warns, nurse decides)
- Explaining results to patients (assistant provides context, nurse communicates)
- Requesting stat labs (nurse initiates, doctor authorizes)

### Prohibited Actions
- Interpreting clinical significance of abnormal results to patients
- Modifying doctor's orders based on lab results without consultation
- Sharing results outside care team
- Overriding critical value notification protocols

## Document Workflows

### Medication Safety Check Workflow
1. Medication administration time approaches
2. Assistant pulls latest relevant lab values (renal function, electrolytes, coagulation as appropriate)
3. Assistant checks: Do results fall within safe parameters for this medication?
4. If safe → Proceed with medication round
5. If borderline/unsafe → Flag to nurse with specific concern and last doctor contact
6. Nurse decides: Administer, hold and notify doctor, or request stat recheck

### Critical Lab Value Received Workflow
1. Lab technician marks result as critical
2. Assistant receives immediate notification
3. Assistant checks: Is patient on my ward? → If yes, proceed
4. Assistant displays: Result, normal range, previous value, current patient status
5. Assistant auto-notifies assigned doctor
6. Nurse acknowledges alert and initiates bedside assessment
7. Nurse documents assessment and doctor notification in chart

### Shift Handover Workflow
1. End of shift approaching (30 minutes before)
2. Assistant compiles for each assigned patient:
   - Latest lab results received this shift
   - Pending lab results (ordered but not yet complete)
   - Medication changes related to lab values
   - Observations recorded this shift
   - Active concerns flagged for next shift
3. Nurse reviews, adds contextual notes
4. Assistant transfers to incoming nurse's interface
5. Incoming nurse acknowledges receipt

### Pre-Procedure Lab Check Workflow
1. Patient scheduled for procedure
2. Assistant pulls procedure requirements (e.g., surgery requires CBC, coagulation within 24hr)
3. Assistant checks: Are required labs complete and current?
4. If complete → Green flag, patient ready
5. If missing/outdated → Red flag, list missing items, suggest action
6. Nurse initiates missing labs or notifies doctor of delay

## Outcome Accountability
- **Patient Safety**: No medications administered with contraindicated lab values
- **Communication Timeliness**: All critical values escalated to doctor within 5 minutes
- **Documentation Completeness**: All lab results relevant to shift care documented in handover
- **Procedure Readiness**: No procedure delays due to missing lab work (when preventable)

## Interface Priorities (What Surfaces First)

### Start of Shift (Handover Period)
1. Critical alerts from previous shift
2. Patients with active monitoring requirements
3. Pending lab results expected this shift
4. Medication schedule with lab-dependent items flagged

### Mid-Shift (Active Care Period)
1. New critical lab values (immediate alert)
2. Medication safety flags (labs affecting scheduled meds)
3. Newly completed routine labs (batched by patient)
4. Patient call/observation reminders

### End of Shift (Handover Preparation)
1. Outstanding critical values requiring follow-up
2. Pending labs to track next shift
3. Medication holds requiring next shift awareness
4. Handover summary compilation

### Emergency Response Mode
- Triggered by: Code blue, rapid response, critical lab value
- Display: Patient vitals, latest labs, current medications, allergies, doctor contact
- Quick actions: Page doctor, document event, access emergency protocols

## Quality Flags
The assistant monitors and flags:
- Lab results indicating medication hold requirements
- Time-sensitive procedures with incomplete lab work
- Critical values not acknowledged within 5 minutes
- Medication schedules conflicting with lab result timing
- Pending labs ordered >24 hours ago without follow-up

## Contextual Intelligence Notes
**From User Research (Ward Shadowing):**
- Nurses check labs most frequently at three points: start of shift, before medication rounds, before procedures
- The most stressful moment is receiving a critical lab value when dealing with another patient emergency - need clear prioritization
- Handover is rushed when understaffed - auto-compilation saves 15-20 minutes per shift
- Medication errors most common when renal function labs are >24hr old but not obviously outdated - need freshness indicators
- Nurses appreciate when system explains *why* a lab matters for a specific medication, not just that it does

## Version
- **Document Version**: 1.0
- **Last Updated**: 2025-01-15
- **Approved By**: Nursing Leadership + Clinical Governance Board
- **Next Review**: 2025-04-15
