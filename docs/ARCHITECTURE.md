# Architecture - Hargineer.AI

## System Overview

Hargineer.AI is a **persona-centric healthcare document management system** that demonstrates the Relational AI Stack paradigm. The system is built using harness engineering principles where AI agents generate all code based on human-specified architecture and rules.

## Core Architectural Decisions

### 1. Persona-First, Not Task-First

**Decision**: Organize entire system around personas (Doctor, Nurse, Lab Technician), not tasks (document management, notifications, etc.).

**Rationale**:
- Traditional enterprise software is task-centric (CRM, ERP, HRMS)
- Humans work in networks of relationships, not isolated tasks
- Persona-centric design better models real organizational structure

**Implementation**:
- API routes namespaced by persona: `/api/doctor/*`, `/api/nurse/*`
- Database includes `persona_id` as first-class field
- Frontend has separate interfaces per persona
- Access control enforced per-persona, not per-task

### 2. Natural Language Governance (.md Protocol)

**Decision**: Use Markdown files to define system behavior, not code.

**Rationale**:
- Non-technical staff can read and understand rules
- Governance is auditable and transparent
- Changes don't require code deployment
- Portable across vendors (open standard)

**Implementation**:
- Each persona has a `.md` file in `/personas/`
- Persona engine parses these files at runtime
- Rules are enforced automatically
- Version controlled and auditable

**Example from `doctor.md`**:
```markdown
## Access Rules

### CAN Access
- All patient records for assigned patients
- All lab reports (pending, completed, critical) for assigned patients

### CANNOT Access
- Patient records for non-assigned patients
```

The engine reads this and enforces it programmatically.

### 3. Boring Technology Stack

**Decision**: Use proven, well-documented technologies.

**Stack**:
- **Backend**: Python 3.11 + FastAPI
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Frontend**: React 18 + TypeScript
- **Deployment**: AWS (ECS Fargate, RDS, ElastiCache)

**Rationale**:
- These are in AI agent training sets → agents understand them well
- Abundant documentation and community support
- Proven at scale (not bleeding-edge)
- Easier for future developers to understand

**Rejected alternatives**:
- ❌ MongoDB (harder for agents to model relationships)
- ❌ Custom message queue (Redis pubsub is simpler)
- ❌ Kubernetes (ECS Fargate is managed, simpler)
- ❌ Cutting-edge frontend framework (React is stable)

### 4. AWS-Native Deployment

**Decision**: Deploy only on AWS using managed services.

**Rationale**:
- Managed services reduce operational burden
- AWS CDK provides infrastructure-as-code
- No multi-cloud complexity
- Cost-effective for startups (free tier)

**AWS Services Used**:
- **ECS Fargate**: Serverless containers (no EC2 management)
- **RDS PostgreSQL**: Managed database (automated backups, patches)
- **ElastiCache Redis**: Managed cache (high availability)
- **ALB**: Load balancing with health checks
- **CloudWatch**: Logging and monitoring
- **Secrets Manager**: Credential storage

### 5. Monorepo Structure

**Decision**: Single repository for backend, frontend, infrastructure.

**Rationale**:
- Easier to maintain consistency across components
- Simpler for AI agents to navigate
- Atomic commits across full stack
- Easier to enforce design principles

**Structure**:
```
hargineer/
├── backend/        # Python/FastAPI
├── frontend/       # React/TypeScript
├── infrastructure/ # AWS CDK
├── personas/       # .md governance files
└── docs/           # Architecture & specs
```

### 6. Type Safety Everywhere

**Decision**: 100% type coverage in Python and TypeScript.

**Implementation**:
- **Python**: Pydantic models for all data
- **TypeScript**: Strict mode enabled, no `any` types
- **API contracts**: OpenAPI schema auto-generated

**Rationale**:
- Catches errors at development time
- Makes code agent-legible
- Reduces runtime bugs
- Enforced by CI/CD

## Component Architecture

### Persona Engine

**Purpose**: Parse `.md` governance documents and enforce rules at runtime.

**Location**: `backend/app/personas/engine.py`

**Responsibilities**:
- Parse Markdown governance files
- Check access permissions
- Validate action permissions (autonomous vs. requires human vs. prohibited)
- Verify communication rules between personas
- Maintain audit log

**Key Classes**:
```python
class PersonaEngine:
    def load_persona_from_md(filepath: str) -> Persona
    def check_access_permission(persona, resource, action) -> (bool, reason)
    def check_action_permission(persona, action) -> ActionType
    def can_communicate(from_persona, to_persona, content_type) -> bool
```

**Example Flow**:
1. Doctor requests lab report
2. Engine checks: Is action autonomous/requires_human/prohibited?
3. Engine checks: Can doctor access this patient's data?
4. If allowed → Return data
5. If denied → Return 403 with specific reason
6. All decisions logged to audit trail

### Document Service

**Purpose**: Manage patient lab reports (storage, retrieval, versioning).

**Location**: `backend/app/documents/`

**Database Schema**:
```sql
CREATE TABLE lab_reports (
    id UUID PRIMARY KEY,
    patient_id VARCHAR(20) NOT NULL,
    test_type VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL, -- 'pending', 'complete', 'critical'
    uploaded_by VARCHAR(100) NOT NULL, -- persona role
    values JSONB,
    notes TEXT,
    acknowledged BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_patient ON lab_reports(patient_id);
CREATE INDEX idx_status ON lab_reports(status);
CREATE INDEX idx_uploaded_by ON lab_reports(uploaded_by);
```

**Workflows**:
- Lab tech uploads report → Stored in PostgreSQL
- Critical value detected → Triggers notification
- Doctor acknowledges → Status updated
- Nurse views for med check → Access logged

### Notification Service

**Purpose**: Real-time alerts for critical lab values.

**Location**: `backend/app/notifications/`

**Architecture**:
```
Lab Tech uploads critical value
         ↓
Notification Service detects criticality
         ↓
    Redis Pub/Sub
         ↓
    ┌────┴────┐
    ↓         ↓
Doctor    Nurse
WebSocket  WebSocket
```

**Critical Value Workflow**:
1. Lab tech marks result as critical
2. Service checks ranges from persona `.md` file
3. Identifies assigned doctor (from patient → doctor mapping)
4. Sends immediate notification (WebSocket)
5. Starts 15-minute acknowledgment timer
6. If no ack → Escalate to supervisor
7. All notifications logged for audit

**Implementation**:
- Redis Pub/Sub for event broadcasting
- WebSocket for push notifications to frontends
- Acknowledgment tracking in PostgreSQL
- Escalation rules from `.md` governance files

### API Layer

**Purpose**: RESTful API for frontend consumption.

**Framework**: FastAPI with automatic OpenAPI documentation

**Endpoints by Persona**:

**Doctor** (`/api/doctor/*`):
- `GET /reports` - List accessible lab reports
- `GET /reports/{id}` - Get report detail
- `POST /reports/acknowledge` - Acknowledge critical value
- `GET /interface-priorities` - Get dashboard priorities

**Nurse** (`/api/nurse/*`):
- `GET /patients` - List assigned patients
- `GET /medication-alerts` - Safety alerts
- `GET /handover` - Shift handover summary

**Lab Tech** (`/api/lab-tech/*`):
- `GET /queue` - Processing queue
- `POST /reports/upload` - Upload new report
- `POST /reports/verify` - Verify critical value

**Authentication**:
- JWT tokens with persona claim
- Token includes: user_id, persona_role, permissions
- Validated on every request

**Error Handling**:
- Standard HTTP status codes
- Detailed error messages (without exposing internals)
- Error responses include: code, message, details

### Frontend Personas

**Purpose**: Persona-specific interfaces optimized for each role's workflow.

**Technology**: React 18 + TypeScript + Tailwind CSS

**Doctor Interface**:
- **Dashboard**: Critical alerts, new reports, priorities
- **Report List**: Filterable by status, patient, urgency
- **Report Detail**: Full lab values, context, actions
- **Quick Actions**: Acknowledge, order tests, consult

**Nurse Interface**:
- **Patient Cards**: Med alerts, latest labs
- **Medication Safety**: Auto-checks renal/liver function
- **Shift Handover**: Auto-compiled summary

**Lab Tech Interface**:
- **Processing Queue**: Samples in progress
- **Verification**: Critical value double-check
- **Auto-Notifications**: Track sent alerts

**State Management**: React Query for server state

**Real-time**: Socket.io client for notifications

## Data Flow Examples

### Critical Lab Value Flow

```
1. Lab Technician
   ↓ (uploads CBC with Hgb 6.2)
2. Backend API: POST /api/lab-tech/reports/upload
   ↓
3. Persona Engine: Check upload permission
   ↓ (allowed)
4. Document Service: Save to PostgreSQL
   ↓
5. Notification Service: Detect critical value
   ↓
6. Redis Pub/Sub: Broadcast "critical_lab_alert"
   ↓
7. WebSocket: Push to Doctor's interface
   ↓
8. Doctor Dashboard: Display immediate alert
   ↓
9. Doctor: Click "Acknowledge"
   ↓
10. Backend API: POST /api/doctor/reports/acknowledge
    ↓
11. Persona Engine: Check acknowledge permission
    ↓ (allowed)
12. Document Service: Update status
    ↓
13. Audit Log: Record acknowledgment timestamp
```

**Time**: < 2 seconds from upload to doctor notification

### Medication Safety Check Flow

```
1. Nurse prepares medication round
   ↓
2. Frontend: GET /api/nurse/medication-alerts
   ↓
3. Backend: Query recent labs for assigned patients
   ↓
4. Persona Engine: Check nurse access permissions
   ↓ (allowed for assigned ward)
5. Document Service: Fetch latest renal/liver panels
   ↓
6. Business Logic: Check drug contraindications
   ↓
7. Return alerts: "Gentamicin dose requires adjustment (Cr 1.8)"
   ↓
8. Nurse Interface: Display warning banner
   ↓
9. Nurse: Hold medication, notify doctor
```

## Security Architecture

### Authentication & Authorization

**Flow**:
1. User logs in → Authenticates against identity provider
2. Backend issues JWT with persona claim
3. Every API request includes JWT
4. Backend validates JWT + checks persona permissions

**JWT Structure**:
```json
{
  "sub": "user-123",
  "persona": "Consultant Physician / Doctor",
  "permissions": ["access_assigned_patients", "order_tests"],
  "exp": 1736937600
}
```

### Data Encryption

- **At Rest**: RDS encryption enabled (AWS KMS)
- **In Transit**: TLS everywhere (ALB terminates SSL)
- **Secrets**: AWS Secrets Manager (not env vars)

### Access Control

**Principle of Least Privilege**:
- Each persona can only access what their `.md` file permits
- Database enforces row-level security (upcoming)
- All access logged for audit

**Network Security**:
- RDS in private subnet (no internet access)
- Redis in private subnet
- ECS tasks in private subnet with NAT gateway
- ALB in public subnet (only entry point)

### Audit Trail

**Everything logged**:
- Who accessed what document
- When they accessed it
- What action they performed
- Result (allowed/denied)

**Storage**:
- PostgreSQL `audit_log` table
- CloudWatch Logs (7-day retention)
- Long-term archive to S3 (regulatory compliance)

## Scalability Considerations

### Current Capacity

**Target**: 100 concurrent users (pilot hospital, single ward)

**Database**:
- RDS t3.micro: ~100 connections
- Expected: ~10 DB queries per request
- Capacity: ~1,000 requests/minute

**Cache**:
- Redis t3.micro: ~1 GB memory
- Cached: Persona `.md` files, permission checks
- Hit rate target: >90%

**Application**:
- ECS Fargate: 0.5 vCPU, 1 GB RAM per task
- Expected: 1-2 tasks handle 100 concurrent users
- Auto-scaling: CPU >70% → add task

### Growth Plan (1,000 concurrent users)

**Database**: Upgrade to t3.small, enable read replicas
**Cache**: Upgrade to t3.small
**Application**: 5-10 ECS tasks with auto-scaling
**Cost**: ~$500-800/month

### Performance Targets

- **API Response**: <500ms p99
- **Critical Notification**: <2 seconds end-to-end
- **Database Query**: <100ms p95
- **WebSocket Latency**: <50ms

## Observability

### Logging

**Structured JSON logs**:
```json
{
  "timestamp": "2025-01-15T10:30:00Z",
  "level": "INFO",
  "service": "backend",
  "persona": "doctor",
  "action": "fetch_reports",
  "patient_id": "PT-2891",
  "trace_id": "abc-123",
  "duration_ms": 45
}
```

**Storage**: CloudWatch Logs → S3 (long-term)

### Metrics

**Tracked via CloudWatch**:
- Request rate per endpoint
- Error rate per persona
- Database connection pool usage
- Cache hit/miss ratio
- Critical notification latency

**Dashboards**:
- System health (CPU, memory, network)
- Business metrics (reports uploaded, notifications sent)
- SLO tracking (availability, latency)

### Tracing

**OpenTelemetry instrumentation**:
- Request → API → Persona Engine → Database
- Full trace with timings at each step
- Useful for debugging slow requests

## Disaster Recovery

### Backup Strategy

**RDS Automated Backups**:
- Frequency: Daily
- Retention: 7 days (production)
- Point-in-time recovery: Available

**Manual Snapshots**: Before major deployments

### Recovery Procedures

**Scenario 1: Database corruption**
→ Restore from latest automated backup (RTO: 30 minutes)

**Scenario 2: Accidental deletion**
→ Point-in-time restore to before deletion (RTO: 1 hour)

**Scenario 3: Total region failure**
→ Redeploy to different region using CDK (RTO: 4 hours)

## Future Enhancements

### Phase 2: Advanced Workflows
- Automated shift handover generation
- Predictive lab ordering (suggest tests based on patient state)
- Multi-hospital deployments with separate tenants

### Phase 3: AI Assistants
- Natural language query: "Show me patients with declining renal function"
- AI-powered triage: Prioritize doctor's attention
- Contextual suggestions: "Consider checking X based on Y result"

### Phase 4: Mobile Apps
- Native iOS/Android for nurses (bedside access)
- Push notifications for critical values
- Offline mode with sync

## Decision Log

**Why FastAPI over Flask/Django?**
- Modern async support
- Automatic OpenAPI docs
- Pydantic integration
- Better for agent code generation

**Why PostgreSQL over MongoDB?**
- Relational data (personas → patients → reports)
- ACID guarantees for critical medical data
- Better understood by AI agents
- Mature ecosystem

**Why ECS Fargate over Lambda?**
- WebSocket support needed for notifications
- Long-running connections
- Simpler mental model for agents
- Cost-effective at target scale

**Why Monorepo over Multi-repo?**
- Easier for agents to navigate
- Atomic changes across stack
- Consistent design principles
- Simpler CI/CD

---

**Version**: 1.0  
**Last Updated**: 2025-01-15  
**Next Review**: 2025-02-01
