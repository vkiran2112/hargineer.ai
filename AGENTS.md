# AGENTS.md - Hargineer.AI Build Guide

## What This Repository Builds

A **persona-centric healthcare document management system** that demonstrates the Relational AI Stack. Three personas (Doctor, Nurse, Lab Technician) interact with patient lab reports through AI-governed interfaces.

## Core Constraint

This repository is built using **harness engineering principles**:
- Humans specify intent and design system architecture
- AI agents (Claude, Codex) write all code
- No manually-written code except governance documents

## Repository Map

```
/
├── AGENTS.md                    ← You are here (the map)
├── docs/                        ← System of record (design, plans, specs)
│   ├── ARCHITECTURE.md          ← System architecture
│   ├── DESIGN_PRINCIPLES.md     ← Golden principles
│   ├── DEPLOYMENT.md            ← AWS deployment guide
│   └── product-specs/           ← Feature specifications
├── personas/                    ← .md governance documents
│   ├── doctor.md
│   ├── nurse.md
│   └── lab-technician.md
├── backend/                     ← FastAPI application
│   ├── app/
│   │   ├── personas/            ← Persona engine
│   │   ├── documents/           ← Document management
│   │   ├── notifications/       ← Real-time alerts
│   │   └── api/                 ← REST endpoints
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                    ← React application
│   ├── src/
│   │   ├── personas/            ← Persona interfaces
│   │   ├── components/          ← Shared UI components
│   │   └── App.jsx
│   ├── package.json
│   └── Dockerfile
├── infrastructure/              ← AWS CDK deployment
│   ├── lib/
│   │   ├── hargineer-stack.ts   ← Main stack
│   │   └── constructs/          ← Reusable constructs
│   └── cdk.json
├── tests/                       ← Automated tests
└── scripts/                     ← Development utilities
```

## How to Work in This Repository

### For AI Agents Reading This

1. **Start with the map**: Read this file first
2. **Consult design docs**: Check `/docs/` for context before building
3. **Follow golden principles**: `/docs/DESIGN_PRINCIPLES.md` is non-negotiable
4. **Make things legible**: Code should be readable by future AI agents
5. **Enforce mechanically**: Use linters, types, tests to validate

### Architecture at a Glance

**Backend**: Python 3.11 + FastAPI + PostgreSQL + Redis
**Frontend**: React 18 + TypeScript + Tailwind CSS
**Deployment**: AWS (ECS Fargate + RDS + ElastiCache + ALB)
**AI Integration**: Anthropic Claude API for persona assistants

### Key Principles

1. **Persona-first**: Everything organized around personas, not tasks
2. **Natural language governance**: .md files are source of truth
3. **AWS-native**: Use managed services (RDS, ElastiCache, ECS)
4. **Type-safe**: TypeScript frontend, Pydantic backend
5. **Observable**: Structured logging, metrics, traces built-in
6. **Agent-legible**: In-repo documentation > external knowledge

## What to Build Next

Current state: Foundation laid (persona engine, .md documents)

**Phase 1: Core Application (Current)**
- [ ] Backend API with persona engine
- [ ] Document storage and retrieval
- [ ] Real-time notification system
- [ ] Three persona interfaces (Doctor, Nurse, Lab Tech)

**Phase 2: AWS Deployment**
- [ ] Dockerfiles for backend/frontend
- [ ] AWS CDK infrastructure code
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Production monitoring

**Phase 3: Polish**
- [ ] End-to-end tests
- [ ] Performance optimization
- [ ] Security hardening
- [ ] Demo documentation

## Development Workflow

1. **Agent reads spec** from `/docs/product-specs/`
2. **Agent generates code** following design principles
3. **Agent runs tests** to validate
4. **Agent opens PR** (self-review optional)
5. **Human reviews** outcome, not code
6. **Agent merges** if approved

## Design Decisions

See `/docs/ARCHITECTURE.md` for detailed decisions on:
- Why PostgreSQL for document metadata
- Why Redis for real-time notifications
- Why ECS Fargate over Lambda
- Why monorepo structure
- Why FastAPI over Flask/Django

## Quality Standards

- **Test coverage**: >80% for critical paths
- **Type coverage**: 100% in TypeScript, Pydantic models in Python
- **Response time**: <500ms p99 for API calls
- **Availability**: Design for 99.9% uptime

## Constraints

- **No manual coding**: All code written by AI agents
- **AWS-only**: No multi-cloud, simplifies deployment
- **Monorepo**: Easier to maintain, better for agents
- **PostgreSQL + Redis**: Boring tech, well-documented, agent-friendly

## Dependencies Worth Knowing

**Backend**:
- FastAPI (web framework)
- SQLAlchemy (ORM)
- Pydantic (validation)
- Redis-py (caching/pubsub)
- Anthropic SDK (AI integration)

**Frontend**:
- React + TypeScript
- Tailwind CSS
- React Query (data fetching)
- Socket.io (WebSocket)

**Infrastructure**:
- AWS CDK (TypeScript)
- Docker
- GitHub Actions

## When to Ask for Human Input

- Architectural decisions affecting system design
- Trade-offs between competing approaches
- Product feature prioritization
- Security-sensitive configurations
- Cost-impacting infrastructure choices

## References

For implementation details, consult:
- `/docs/ARCHITECTURE.md` - System design
- `/docs/DESIGN_PRINCIPLES.md` - Coding standards
- `/docs/DEPLOYMENT.md` - AWS setup
- `/personas/*.md` - Persona governance rules

---

**Version**: 1.0  
**Last Updated**: 2025-01-15  
**Maintained By**: Human founder + AI agents
