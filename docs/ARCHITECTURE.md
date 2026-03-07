# Architecture Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │QuickCheck│  │   Chat   │  │  Score   │  │   LeadCapture    │ │
│  │  Flow    │──│Interface │──│  Card    │──│     Modal        │ │
│  └──────────┘  └────┬─────┘  └──────────┘  └──────────────────┘ │
└──────────────────────┼──────────────────────────────────────────┘
                       │ SSE Stream
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Backend (FastAPI)                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    API Routes                             │   │
│  │  /api/chat    /api/leads    /api/coverage    /api/documents│  │
│  └──────────────────────┬───────────────────────────────────┘   │
│                         │                                        │
│  ┌──────────────────────▼───────────────────────────────────┐   │
│  │                  Insurance Agent (Gia)                    │   │
│  │  ┌─────────┐  ┌──────────┐  ┌───────────────────────┐    │   │
│  │  │ System  │  │   Tool   │  │    Streaming Loop     │    │   │
│  │  │ Prompt  │──│Definitions│──│  (multi-turn tools)   │    │   │
│  │  └─────────┘  └──────────┘  └───────────────────────┘    │   │
│  └──────────────────────┬───────────────────────────────────┘   │
│                         │                                        │
│  ┌──────────────────────▼───────────────────────────────────┐   │
│  │                     Services                              │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │   │
│  │  │  Lead    │  │ Storage  │  │ Document │  │  Email   │  │   │
│  │  │ Service  │  │ Service  │  │ Service  │  │ Service  │  │   │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  │   │
│  └───────┼─────────────┼─────────────┼─────────────┼────────┘   │
└──────────┼─────────────┼─────────────┼─────────────┼────────────┘
           │             │             │             │
           ▼             ▼             ▼             ▼
      ┌────────┐   ┌──────────┐   ┌─────────┐   ┌──────────┐
      │SQLite/ │   │ Supabase │   │ Claude  │   │ SendGrid │
      │Postgres│   │ Storage  │   │   API   │   │   API    │
      └────────┘   └──────────┘   └─────────┘   └──────────┘
```

## Data Flow

### 1. Chat Conversation Flow

```
User Message
    │
    ▼
POST /api/chat (SSE stream)
    │
    ▼
┌───────────────────────────┐
│  run_agent_stream()       │
│  1. Add few-shot examples │
│  2. Add session context   │
│  3. Call Claude API       │
│  4. Stream text chunks    │
│  5. Handle tool calls     │
│  6. Execute tools         │
│  7. Continue loop         │
│  8. Return final response │
└───────────────────────────┘
    │
    ▼
SSE Events: text → tool_call → lead_capture → done
```

### 2. Document Upload Flow

```
User uploads file
    │
    ▼
POST /api/documents/upload
    │
    ▼
┌───────────────────────────┐
│  Document Service         │
│  1. Validate file type    │
│  2. Check size limits     │
│  3. Upload to Supabase    │
│  4. Return file_id        │
└───────────────────────────┘
    │
    ▼
User asks "analyze my policy"
    │
    ▼
┌───────────────────────────┐
│  analyze_policy_document  │
│  1. Download from Supabase│
│  2. Extract PDF text      │
│  3. Send to Claude        │
│  4. Return analysis       │
└───────────────────────────┘
```

### 3. Lead Capture Flow

```
User wants quote/agent
    │
    ▼
Claude calls capture_lead tool
    │
    ▼
Frontend shows LeadCaptureModal
    │
    ▼
User submits form
    │
    ▼
POST /api/leads
    │
    ▼
┌───────────────────────────┐
│  Lead Service             │
│  1. Save to database      │
│  2. Send email to agent   │
│  3. Return confirmation   │
└───────────────────────────┘
```

## Component Details

### Backend Agents

**insurance_agent.py**
- Main agent loop with streaming
- Handles multi-turn tool use
- Manages conversation context

**tools.py**
- 10 tool definitions for Claude
- Tool execution functions
- Georgia-specific data lookups

**prompts.py**
- Gia persona definition
- Georgia insurance knowledge
- Conversation flow guidelines
- Few-shot examples

### Backend Services

**lead_service.py**
- Save/retrieve leads from DB
- Email notifications via SendGrid
- Lead deduplication by session

**storage_service.py**
- Supabase Storage integration
- File upload/download/delete
- Path generation with session isolation

**document_service.py**
- File validation (type, size, pages)
- PDF text extraction (pypdf)
- Image preparation for Vision API

### Frontend Components

**ChatInterface.jsx**
- Main conversation UI
- SSE streaming handler
- Quick reply buttons
- File upload integration

**FileUpload.jsx**
- Drag & drop uploads
- Progress indicators
- File previews
- Delete functionality

**CoverageScoreCard.jsx**
- Visual coverage score (0-100)
- Gap list with severity
- Strengths list

**LeadCaptureModal.jsx**
- Contact form
- TCPA consent checkbox
- Validation

## Database Schema

### Lead Table

```sql
CREATE TABLE leads (
    id UUID PRIMARY KEY,
    session_id VARCHAR(255),
    name VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(20),
    zip_code VARCHAR(10),
    coverage_interest JSON,
    trigger_reason TEXT,
    urgency VARCHAR(20),
    coverage_score INTEGER,
    identified_gaps JSON,
    status VARCHAR(20) DEFAULT 'new',
    agent_notified BOOLEAN DEFAULT FALSE,
    tcpa_consent BOOLEAN,
    source VARCHAR(50),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Conversation Table

```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    session_id VARCHAR(255),
    messages JSON,
    context JSON,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

## Security Considerations

1. **API Keys** - Never exposed to frontend, env vars only
2. **CORS** - Restricted to frontend origin
3. **Rate Limiting** - 30 req/min per IP on chat endpoint
4. **Input Validation** - Pydantic models for all requests
5. **File Uploads** - Type/size validation, isolated storage
6. **Database** - Parameterized queries via SQLAlchemy ORM

## Scaling Considerations

### Current (Dev/MVP)
- SQLite database
- Single uvicorn process
- Local file storage or Supabase

### Production Ready
- PostgreSQL with connection pooling
- Multiple uvicorn workers behind nginx
- Supabase Storage for files
- Redis for session caching (optional)
- Sentry for error tracking
