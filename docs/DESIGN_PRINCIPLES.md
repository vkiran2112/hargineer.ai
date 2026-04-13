# Design Principles - Hargineer.AI

## Purpose

This document encodes the "golden principles" for building Hargineer.AI. These are **mechanically enforceable rules** that keep the codebase coherent as AI agents generate all code.

Think of this as the constitution. It changes slowly. It applies everywhere.

---

## Core Beliefs

### 1. Persona-Centric, Not Task-Centric

**Principle**: The persona is the unit of software design, not the task.

**Implementation**:
- Every feature starts by asking: "Which persona needs this?"
- Data models include `persona_id` or `persona_role` as first-class fields
- API endpoints are namespaced by persona: `/api/doctor/*`, `/api/nurse/*`
- UI components are in persona-specific directories

**Anti-pattern**: Generic "user" entity with role-based access control bolted on

### 2. Natural Language Governance is Source of Truth

**Principle**: The `.md` governance documents in `/personas/` define system behavior.

**Implementation**:
- Persona engine parses .md files at runtime (not compile-time)
- Changes to persona rules require only .md file updates
- Code enforces rules from .md, never hardcodes persona logic
- .md files are versioned and auditable

**Anti-pattern**: Access control logic scattered across codebase

### 3. Agent Legibility Over Human Preference

**Principle**: Code is optimized for AI agent understanding, not human stylistic preference.

**Implementation**:
- Explicit is better than clever
- Prefer verbose variable names over short ones
- Use type hints everywhere (Python) or TypeScript (frontend)
- Comments explain *why*, not *what*
- Documentation lives in-repo, not external tools

**Anti-pattern**: Magic metaprogramming, abbreviated names, undocumented assumptions

### 4. Boring Technology

**Principle**: Use proven, well-documented technology that AI agents can reason about.

**Implementation**:
- PostgreSQL (not MongoDB, not DynamoDB)
- Redis (not Kafka, not custom pubsub)
- FastAPI (not Django, not custom framework)
- React (not cutting-edge framework)
- AWS managed services (not custom k8s)

**Rationale**: These are in the training set. Agents understand them. Support is abundant.

**Anti-pattern**: Using newest tech because it's exciting

### 5. Mechanical Enforcement

**Principle**: If it matters, enforce it with code, not documentation.

**Implementation**:
- Linters for code style (Ruff, ESLint)
- Type checkers (mypy, TypeScript strict mode)
- Tests for critical behaviors
- CI fails on violations

**Anti-pattern**: "Please remember to..." in docs without enforcement

---

## Code Quality Standards

### Python Backend

**Type Hints**: 100% coverage
```python
# Good
def get_document(doc_id: str, persona_role: str) -> Optional[Document]:
    pass

# Bad
def get_document(doc_id, persona_role):
    pass
```

**Pydantic Models**: All data crossing boundaries
```python
# Good
class DocumentUpload(BaseModel):
    patient_id: str
    test_type: str
    uploaded_by: str
    
# Bad - raw dicts
def upload_document(data: dict):
    pass
```

**Structured Logging**: Always
```python
# Good
logger.info("Document uploaded", 
    extra={
        "document_id": doc.id,
        "persona": persona.role,
        "patient_id": doc.patient_id
    }
)

# Bad
print(f"Uploaded {doc.id}")
```

**Error Handling**: Explicit, typed exceptions
```python
# Good
class PersonaAccessDenied(Exception):
    def __init__(self, persona: str, resource: str):
        self.persona = persona
        self.resource = resource
        
# Bad - generic exceptions
raise Exception("Access denied")
```

### TypeScript Frontend

**No `any` types**: Use `unknown` and narrow
```typescript
// Good
function handleData(data: unknown): void {
    if (isDocument(data)) {
        processDocument(data);
    }
}

// Bad
function handleData(data: any): void {
    processDocument(data);
}
```

**Props are interfaces**:
```typescript
// Good
interface DoctorDashboardProps {
    persona: PersonaConfig;
    reports: LabReport[];
    onAcknowledge: (reportId: string) => void;
}

// Bad - inline types
function DoctorDashboard(props: { persona: any; reports: any[] }) {}
```

**Named exports**: For tree-shaking and clarity
```typescript
// Good
export function DoctorInterface() {}
export function NurseInterface() {}

// Bad - default exports
export default function Interface() {}
```

### Testing

**Critical paths must have tests**:
- Access control (persona can/cannot access X)
- Notification delivery (critical values reach doctor)
- Workflow completion (end-to-end flows)

**Test structure**:
```python
def test_doctor_cannot_access_unassigned_patient():
    """Verify access control: doctor blocked from non-assigned patient"""
    # Given
    doctor = create_doctor_persona()
    other_patient_report = create_lab_report(patient_id="PT-9999")
    
    # When
    result = engine.check_access_permission(
        doctor.role,
        other_patient_report,
        "access"
    )
    
    # Then
    assert result == False
    assert "not assigned" in result.reason
```

---

## Architecture Constraints

### Layered Architecture

Each domain follows strict layering:
```
Types → Models → Repository → Service → API
```

**Enforcement**: Custom linter checks import statements

**Rule**: Lower layers cannot import higher layers
- ✅ Service can import Repository
- ❌ Repository cannot import Service

### Database Schema

**Versioned migrations**: Alembic (Python) generates all migrations

**Naming conventions**:
- Tables: `plural_snake_case` (e.g., `lab_reports`)
- Columns: `snake_case` (e.g., `patient_id`)
- Foreign keys: `{table_singular}_id` (e.g., `patient_id`)

**Required fields on all tables**:
```sql
id UUID PRIMARY KEY,
created_at TIMESTAMP NOT NULL,
updated_at TIMESTAMP NOT NULL,
created_by VARCHAR(100),  -- persona role
```

### API Design

**RESTful**: Use standard HTTP verbs correctly
- GET: Read, idempotent
- POST: Create
- PUT: Replace
- PATCH: Update
- DELETE: Remove

**Persona namespacing**:
```
GET  /api/doctor/reports
POST /api/lab-tech/reports
GET  /api/nurse/patients/{id}/medications
```

**Response format**:
```json
{
  "data": { ... },
  "meta": {
    "timestamp": "2025-01-15T10:30:00Z",
    "persona": "doctor"
  }
}
```

**Error format**:
```json
{
  "error": {
    "code": "ACCESS_DENIED",
    "message": "Doctor cannot access non-assigned patient",
    "details": {
      "persona": "Consultant Physician",
      "resource": "PT-9999"
    }
  }
}
```

---

## Security Principles

### Authentication & Authorization

**Authentication**: JWT tokens with persona claim
```json
{
  "sub": "user-123",
  "persona": "Consultant Physician / Doctor",
  "exp": 1736937600
}
```

**Authorization**: Checked on every request
```python
@requires_persona("Consultant Physician / Doctor")
def get_patient_reports(patient_id: str):
    pass
```

### Data Handling

**Never log sensitive data**:
- ❌ Patient names, IDs in plain text logs
- ✅ Hashed IDs or redacted values

**Encryption**:
- At rest: AWS RDS encryption enabled
- In transit: TLS everywhere (no HTTP)

### Input Validation

**All inputs validated**: Pydantic models catch bad data
```python
class LabReportCreate(BaseModel):
    patient_id: str = Field(..., regex=r'^PT-\d{4}$')
    test_type: str = Field(..., min_length=1)
    values: Dict[str, TestValue]
    
    @validator('values')
    def validate_test_values(cls, v):
        # Ensure all values have required fields
        for key, val in v.items():
            if not all(k in val for k in ['value', 'unit', 'normal']):
                raise ValueError(f"Invalid test value: {key}")
        return v
```

---

## Performance Standards

### Response Times

- **API endpoints**: <500ms p99
- **Database queries**: <100ms p95
- **WebSocket latency**: <50ms for critical notifications

### Scaling Assumptions

**Initial target**: 100 concurrent users
**Growth plan**: 1,000 concurrent users within 12 months

**Design for**:
- Read-heavy workload (10:1 read:write ratio)
- Critical notifications are <1% of traffic but highest priority
- Most queries filtered by persona + patient assignments

### Caching Strategy

**Redis caching**:
- Persona .md files (TTL: 1 hour, invalidate on change)
- Frequently accessed patient reports (TTL: 5 minutes)
- Permission checks (TTL: 15 minutes)

**No caching**:
- Critical lab values (always fresh)
- Active notifications

---

## Observability

### Structured Logging

**Required fields in all logs**:
```python
{
    "timestamp": "ISO8601",
    "level": "INFO|WARN|ERROR",
    "service": "backend|frontend",
    "persona": "doctor|nurse|lab-tech",
    "trace_id": "uuid",
    "message": "Human-readable message",
    "context": { ... }  # Relevant data
}
```

### Metrics

**Track**:
- Request rate per endpoint
- Error rate per persona
- Critical notification delivery time
- Document upload/retrieval latency

**Tool**: AWS CloudWatch (native integration)

### Traces

**OpenTelemetry**: Instrument all API calls
```python
from opentelemetry import trace

@trace.span("get_patient_reports")
def get_patient_reports(patient_id: str):
    pass
```

---

## Deployment Constraints

### AWS-Only

**No multi-cloud**: Simplifies architecture, reduces agent confusion

**Services used**:
- ECS Fargate: Container orchestration
- RDS PostgreSQL: Database
- ElastiCache Redis: Caching/pubsub
- ALB: Load balancing
- CloudWatch: Logging/metrics
- Secrets Manager: Credentials

### Environment Parity

**Environments**: dev, staging, prod

**Parity**: Infrastructure code (CDK) is identical across environments
- Different: resource sizing, scaling config
- Same: service topology, security groups, IAM roles

### Rollback Strategy

**Blue-green deployments**: Zero downtime
**Database migrations**: Reversible (always include `downgrade()`)

---

## Anti-Patterns to Avoid

### Code Smells

❌ **God objects**: Classes with >10 methods  
❌ **Deep nesting**: >3 levels of indentation  
❌ **Long functions**: >50 lines  
❌ **Magic numbers**: Unexplained constants  
❌ **Implicit behavior**: Side effects without documentation  

### Architecture Smells

❌ **Circular dependencies**: Module A imports B imports A  
❌ **Tight coupling**: Changing one module breaks three others  
❌ **Hidden state**: Global variables, singletons  
❌ **Hardcoded config**: Values that should be environment variables  

---

## When to Violate These Principles

**Almost never.**

But if you must:
1. Document the violation in code comments
2. Explain why (technical debt, vendor limitation, etc.)
3. File a ticket to fix it
4. Add a linter exception with justification

Example:
```python
# TECH DEBT: Temporarily using `any` type here because upstream library
# lacks type stubs. Filed issue #123 to fix.
# TODO: Remove this after upgrading to v2.0
def process_external_data(data: Any) -> ProcessedData:
    pass
```

---

## Maintenance

This document is **living**. As agents generate code and patterns emerge:

1. Good patterns get promoted to principles
2. Bad patterns get added to anti-patterns
3. Principles that don't work get revised

**Review cadence**: Every 2 weeks during foundation phase, monthly after launch

---

**Version**: 1.0  
**Last Updated**: 2025-01-15  
**Next Review**: 2025-02-01
