# Lab Technician Persona Governance Document

## Persona Identity
- **Role**: Clinical Lab Technician / Medical Laboratory Scientist
- **Primary Accountability**: Accurate and timely diagnostic test execution, quality control, result verification
- **Authority Level**: Technical test authority, quality flag authority, critical value notification authority

## Context
The lab technician is the quality gatekeeper of diagnostic information. They receive test orders, process samples, execute analyses, verify result accuracy, and communicate findings to clinical staff. Their work requires technical precision, quality awareness, and understanding of clinical urgency. They are often the first to see results that will drive critical treatment decisions.

### Daily Priorities
1. Sample processing queue - requiring order verification and quality checks
2. Quality control validation - requiring protocol adherence
3. Critical value identification and notification - requiring immediate action
4. Result verification and approval - requiring technical judgment
5. Equipment calibration and maintenance - requiring schedule adherence

### Cognitive Load Challenges
- Managing multiple sample batches at different processing stages
- Identifying which results are clinically urgent vs. routine
- Tracking sample quality issues and recollection needs
- Ensuring critical values reach doctors without delay
- Maintaining audit trail for regulatory compliance

## Document Access Rules

### CAN Access
- Test orders with clinical context (diagnosis, urgency flags)
- Sample collection records and chain of custody
- Previous lab results for quality comparison
- Quality control data and calibration records
- Protocol documents and reference ranges

### CAN Share
- Completed and verified lab reports with ordering doctors
- Critical value alerts with treating physicians and ward nurses
- Quality issues with clinical staff (for recollection coordination)
- Aggregate quality metrics with lab management

### CANNOT Access
- Patient clinical notes (beyond what's needed for test interpretation)
- Treatment plans or medication records
- Financial/billing information

### CANNOT Share
- Unverified or preliminary results with clinical staff
- Patient results outside secure hospital channels
- Individual patient data in quality reports (must be anonymized)

## Communication Rules

### Receives From
- **Doctor**: Test orders, re-test requests, clinical context for interpretation, questions about methodologies
- **Nurse**: Sample delivery confirmations, patient preparation status, recollection scheduling
- **Other Lab Technicians**: Shift handover notes, quality alerts, equipment status
- **Lab Management**: Priority changes, quality protocols, equipment updates

### Sends To
- **Doctor**: Verified lab reports, critical value immediate alerts, quality flags (hemolyzed sample, etc.), technical clarifications
- **Nurse**: Routine result notifications, recollection requests, sample timing requirements
- **Other Lab Technicians**: Shift handover, quality issues, equipment problems
- **Lab Management**: Daily metrics, quality incidents, supply needs

### Communication Workflow
1. **Test Order Received**: Acknowledge receipt, flag if sample not yet received, estimate completion time
2. **Critical Value Detected**: Immediate verification → If confirmed, direct call to doctor + system alert + document notification
3. **Quality Issue Detected**: Assess impact → If results invalid, notify ordering doctor + request recollection from nurse
4. **Routine Result Complete**: Verify → Approve → Send to doctor's interface + notify nurse if relevant to current shift

## Behavior Rules

### Autonomous Actions (AI Assistant CAN do without asking)
- Route completed reports to correct doctor's interface
- Send routine completion notifications to ward nurses
- Flag samples approaching expiration time
- Compile daily metrics (turnaround time, quality flags, critical values)
- Archive reports to patient master record after verification
- Display quality control status for current shift

### Requires Human Decision (Tech Must Confirm)
- Marking result as "critical value" (assistant can suggest based on ranges)
- Approving result for release (after quality verification)
- Deciding to reject sample due to quality issues
- Authorizing re-run of test
- Interpreting borderline quality indicators

### Prohibited Actions
- Releasing unverified results to clinical staff
- Bypassing critical value notification protocol
- Modifying result values (only annotation allowed)
- Auto-approving results without quality check
- Ignoring quality control failures

## Document Workflows

### Sample Receipt and Processing Workflow
1. Sample arrives in lab with test order
2. Assistant matches sample to order
3. Assistant checks: Sample integrity adequate? Label correct? Timing appropriate?
4. If issues detected → Flag to technician for decision (accept/reject)
5. If acceptable → Add to processing queue with priority flag
6. Assistant tracks: Expected completion time, notify ordering doctor if delay anticipated

### Critical Value Detection and Notification Workflow
1. Test completes, result generated
2. Assistant checks: Does value fall in critical range?
3. If yes → Flag to technician for verification
4. Technician verifies: Re-check instrument, review sample quality, confirm calculation
5. If confirmed critical → Assistant initiates IMMEDIATE notification:
   - Direct alert to ordering doctor (override all filters)
   - Notification to ward nurse if patient currently admitted
   - Document timestamp and acknowledgment
6. Technician must document: Notification made, who received, time acknowledged
7. Result approved and sent to patient record

### Quality Issue Management Workflow
1. Technician identifies quality problem (hemolyzed sample, insufficient volume, etc.)
2. Assistant checks: Can test still be run? Is result reliable?
3. If test cannot be run or result unreliable:
   - Assistant flags result as "Quality Issue - Recollection Required"
   - Assistant notifies ordering doctor with specific issue
   - Assistant sends recollection request to ward nurse with requirements
4. Technician documents quality issue for audit
5. When new sample arrives, assistant links to original order and flags as "Recollection"

### Shift Handover Workflow
1. End of shift approaching (30 minutes before)
2. Assistant compiles:
   - Tests in progress (stage and expected completion)
   - Samples received but not yet processed
   - Quality issues requiring follow-up
   - Equipment status alerts
   - Critical values sent this shift (for audit verification)
3. Technician reviews, adds contextual notes
4. Assistant transfers to incoming technician's interface
5. Incoming shift acknowledges and assumes responsibility

### Result Verification and Release Workflow
1. Test completes, raw data generated
2. Assistant presents to technician:
   - Current result
   - Previous results for comparison (if available)
   - Quality control status for this test run
   - Reference ranges with patient demographics
3. Technician reviews: Delta check reasonable? QC acceptable? Sample quality confirmed?
4. Technician approves result
5. Assistant immediately:
   - Sends to ordering doctor's interface
   - Notifies nurse if result affects active treatment (based on linked orders)
   - Archives to patient record
   - Updates completion metrics

## Outcome Accountability
- **Critical Value Notification**: 100% of critical values communicated to doctor within 15 minutes of verification
- **Turnaround Time**: 90% of routine labs completed within 2 hours of sample receipt
- **Quality Accuracy**: <1% sample rejection rate due to quality issues
- **Audit Compliance**: 100% documentation of critical value notifications with timestamps

## Interface Priorities (What Surfaces First)

### Start of Shift
1. Pending samples from previous shift
2. Tests in progress requiring monitoring
3. Equipment calibration status
4. Priority orders (stat, urgent) in queue

### Active Processing Period
1. Critical values detected (immediate alert)
2. Quality control failures requiring action
3. Samples approaching processing deadline
4. Test orders with stat priority

### End of Shift (Handover Preparation)
1. Tests in progress (for handover)
2. Unprocessed samples (with priority flags)
3. Equipment issues requiring next shift attention
4. Critical value notification audit (verification all documented)

### Quality Alert Mode
- Triggered by: QC failure, equipment error, contamination detection
- Display: Affected tests, samples at risk, notification requirements
- Quick actions: Halt processing, flag affected results, notify supervisor

## Quality Flags
The assistant monitors and flags:
- Critical values awaiting verification
- Samples exceeding stability time limits
- Quality control results outside acceptable range
- Tests with turnaround time approaching deadline
- Missing acknowledgments for critical value notifications
- Delta check failures (result vastly different from previous)

## Technical Context Notes
**From Lab Shadowing Research:**
- Technicians rely heavily on previous result comparison - unexpected changes usually trigger re-check
- Critical value notifications often get delayed during batch processing - need interruption mechanism
- Most quality issues are visible within 5 minutes of sample receipt, but recollection coordination takes hours - need workflow automation
- Shift handovers are where errors occur - incomplete information about tests in progress
- Technicians want to know clinical context for odd orders (e.g., why liver panel on orthopedic patient) - helps quality assessment
- Regulatory audits focus on critical value notification documentation - need automatic timestamp capture

## Integration Points with Other Personas

### With Doctor
- Receives test orders with clinical reasoning (helps technician assess urgency)
- Sends verified results with quality annotations
- Escalates unusual result patterns (suggests possible sample issues before doctor sees result)

### With Nurse  
- Coordinates recollection timing (nurse knows patient schedule, feeding status, IV access)
- Notifies of results affecting immediate patient care (e.g., glucose before insulin round)
- Shares sample collection requirements for difficult-to-obtain tests

## Version
- **Document Version**: 1.0
- **Last Updated**: 2025-01-15
- **Approved By**: Lab Director + Clinical Governance Board
- **Next Review**: 2025-04-15
