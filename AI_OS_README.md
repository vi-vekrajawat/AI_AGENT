# Personal AI Operating System - Phase 1

## Overview

A **real AI operating system** that understands natural language, makes decisions, and executes real-world actions through connected tools. This is NOT a chatbot - it's an autonomous AI agent that can send emails, manage calendar, send WhatsApp messages, and remember everything.

## Architecture

### Core Components

1. **AI Orchestrator** (`/app/backend/agents/orchestrator.py`)
   - Main AI brain using OpenAI GPT-4o for action planning
   - Function calling to route commands to appropriate tools
   - Handles permission checking and action execution
   - Integrates with memory system

2. **Tool Layer** (`/app/backend/agents/tools/`)
   - **Gmail Tool**: Send/read emails via OAuth2
   - **Calendar Tool**: Create/list Google Calendar events
   - **WhatsApp Tool**: Send messages (requires Node.js service)
   - Each tool implements `BaseTool` interface

3. **Memory Manager** (`/app/backend/agents/memory_manager.py`)
   - Uses Claude Sonnet 4.5 for semantic memory and reasoning
   - Stores conversation history, preferences, habits
   - Can retrieve relevant memories and summarize activity
   - Long-term context understanding

4. **Permission System** (`/app/backend/permissions/permission_manager.py`)
   - Three modes: Manual, Assisted, Autonomous
   - Validates dangerous actions
   - Action approval workflow

5. **Database Layer** (MongoDB)
   - Collections: users, conversations, actions, memories, tool_status, oauth_tokens
   - Async operations using Motor
   - Action logging and audit trail

### Frontend Dashboard (React)

1. **Dashboard** - System overview, tool status, quick actions
2. **Chat** - Natural language command interface with approval dialogs
3. **Memory** - View AI's memory, generate activity summaries
4. **Logs** - Complete action history with filtering

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React + TailwindCSS + shadcn/ui
- **Database**: MongoDB
- **AI Models**: 
  - OpenAI GPT-4o (action planning)
  - Claude Sonnet 4.5 (memory/reasoning)
- **OAuth**: Google OAuth2 for Gmail & Calendar
- **WhatsApp**: Baileys library (Node.js) - separate microservice

## Environment Setup

### Backend Environment Variables (`/app/backend/.env`)

```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="ai_os"
EMERGENT_LLM_KEY=sk-emergent-fEcCc39783b257e8f4

# Gmail/Calendar OAuth
GOOGLE_CLIENT_ID=your_client_id_here
GOOGLE_CLIENT_SECRET=your_client_secret_here
GOOGLE_REDIRECT_URI=https://your-domain.com/api/auth/google/callback

# WhatsApp Service
WHATSAPP_SERVICE_URL=http://localhost:3001
```

## Setup Instructions

### 1. Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API and Google Calendar API
4. Create OAuth 2.0 credentials (Web application)
5. Add redirect URI: `https://your-domain.com/api/auth/google/callback`
6. Download credentials and update `.env` file

Required scopes:
- `https://www.googleapis.com/auth/gmail.readonly`
- `https://www.googleapis.com/auth/gmail.send`
- `https://www.googleapis.com/auth/calendar`

### 2. WhatsApp Setup (Optional for Phase 1)

WhatsApp integration requires a separate Node.js service using Baileys library. See `/app/backend/whatsapp_service/` for implementation details.

**Note**: WhatsApp setup is optional. The system works fully with Gmail and Calendar.

### 3. Database Initialization

The database schema is created automatically on first run. Collections:

- `users`: User profiles and settings
- `conversations`: Chat history
- `actions`: Action logs with full audit trail
- `memories`: Semantic memory storage
- `tool_status`: Tool connection status
- `oauth_tokens`: OAuth credentials (encrypted)

## API Endpoints

### Authentication

- `GET /api/auth/google/login?user_id={userId}` - Initiate OAuth
- `GET /api/auth/google/callback` - OAuth callback
- `POST /api/auth/google/refresh` - Refresh token

### Agent

- `POST /api/agent/command` - Process natural language command
- `POST /api/agent/execute/{action_id}` - Execute approved action
- `POST /api/agent/reject/{action_id}` - Reject pending action
- `GET /api/agent/status?user_id={userId}` - Get agent/tools status
- `GET /api/agent/actions?user_id={userId}` - Get action history
- `GET /api/agent/memory?user_id={userId}` - Get memories
- `GET /api/agent/summary?user_id={userId}&days=7` - Get activity summary

## Usage Examples

### 1. Sending an Email

**User**: "Send an email to john@example.com with subject 'Meeting Tomorrow' and body 'Let's meet at 3 PM to discuss the project'"

**AI Process**:
1. Understands intent: send email
2. Extracts parameters: to, subject, body
3. Creates pending action (if manual mode)
4. Waits for user approval
5. Executes via Gmail Tool
6. Logs action and saves to memory

### 2. Creating Calendar Event

**User**: "Create a calendar event called 'Team Sync' tomorrow at 10 AM for 1 hour"

**AI Process**:
1. Parses natural language time
2. Converts to ISO 8601 format
3. Creates event via Calendar Tool
4. Returns event link

### 3. Checking Inbox

**User**: "Show me my latest 5 emails"

**AI Process**:
1. Calls Gmail Tool read_inbox
2. Formats response
3. Displays sender, subject, snippet

## Permission Modes

### Manual Mode (Default)
- **All actions** require user approval
- Shows preview of action before execution
- Maximum safety, full control

### Assisted Mode
- AI **suggests** actions with context
- Waits for approval on writes
- Allows autonomous reads

### Autonomous Mode
- AI executes **safe actions** immediately
- Only requests approval for dangerous operations
- Maximum convenience

**Dangerous Actions** (always require approval):
- Delete/remove operations
- Payment/transfer actions
- Bulk operations

## Memory System

The AI maintains several types of memory:

1. **Conversation Memory**: Complete chat history
2. **Action Memory**: Every action executed
3. **Preference Memory**: User preferences and patterns
4. **Contact Memory**: People mentioned in interactions
5. **Habit Memory**: Recurring patterns detected

### Memory Analysis

Uses Claude Sonnet 4.5 to:
- Extract important information
- Identify patterns
- Understand context
- Generate summaries

## Security Features

1. **OAuth2 Token Storage**: Encrypted refresh tokens
2. **Action Validation**: Parameter checking before execution
3. **Audit Trail**: Complete log of all actions
4. **Permission Checks**: Multi-layer approval system
5. **Tool Isolation**: Each tool runs independently

## Current Limitations

1. **WhatsApp**: Requires separate Node.js service (not included in Phase 1)
2. **Voice**: Not implemented in Phase 1
3. **Vector Search**: Memory retrieval uses simple filtering (not semantic search)
4. **Multi-User**: Designed for single user (uses demo user ID)
5. **File Attachments**: Email attachments not supported yet

## Phase 1 Deliverables ✅

- [x] AI Orchestrator with GPT-4o
- [x] Memory Manager with Claude
- [x] Gmail Tool (send/read)
- [x] Calendar Tool (create/list)
- [x] WhatsApp Tool (architecture ready)
- [x] Permission system (manual mode)
- [x] React Dashboard
- [x] Chat interface with approval flow
- [x] Memory viewer
- [x] Action logs
- [x] OAuth2 integration for Google services

## Next Steps (Phase 2)

1. **Voice Interface**
   - Speech-to-text input
   - Text-to-speech responses
   - Voice commands

2. **Enhanced Memory**
   - Vector embeddings for semantic search
   - Better memory retrieval
   - Context summarization

3. **More Tools**
   - Browser automation
   - File system access
   - Instagram posting
   - Twitter integration

4. **Autonomous Mode**
   - Task scheduling
   - Proactive suggestions
   - Background monitoring

5. **WhatsApp Service**
   - Complete Baileys integration
   - QR code authentication
   - Message receiving

## Development Notes

### Adding New Tools

1. Create tool class extending `BaseTool` in `/app/backend/agents/tools/`
2. Implement `execute()`, `check_connection()`, and `get_parameters()`
3. Register tool in orchestrator
4. Add frontend card in ToolCards component

### Testing

```bash
# Backend
curl -X POST "http://localhost:8001/api/agent/command" \
  -H "Content-Type: application/json" \
  -d '{"command": "What can you do?", "user_id": "demo-user-001"}'

# Check status
curl "http://localhost:8001/api/agent/status?user_id=demo-user-001"
```

### Database Queries

```javascript
// View all actions
db.actions.find({"user_id": "demo-user-001"}).sort({timestamp: -1})

// View memories
db.memories.find({"user_id": "demo-user-001"})

// Check OAuth tokens
db.oauth_tokens.find({"user_id": "demo-user-001"})
```

## Troubleshooting

### Gmail Not Connecting

1. Check OAuth credentials in `.env`
2. Verify redirect URI matches Google Console
3. Check if APIs are enabled
4. Review backend logs: `tail -f /var/log/supervisor/backend.out.log`

### Actions Not Executing

1. Check user permissions in database
2. Verify tool connection status
3. Check action logs for errors
4. Ensure OAuth tokens haven't expired

### Frontend Not Loading

1. Check if backend is running: `sudo supervisorctl status`
2. Verify REACT_APP_BACKEND_URL in `/app/frontend/.env`
3. Check browser console for errors
4. Review frontend logs: `tail -f /var/log/supervisor/frontend.out.log`

## Architecture Diagram

```
User Command → Chat UI → FastAPI Orchestrator → LLM (GPT-4o)
                                ↓
                         Tool Selection
                                ↓
                    ┌──────────┴──────────┐
                    ↓          ↓          ↓
                Gmail      Calendar   WhatsApp
                    ↓          ↓          ↓
                 Action    Action    Action
                    ↓          ↓          ↓
                MongoDB (Logs + Memory)
                    ↓
            Claude (Memory Analysis)
```

## License

Private project - No license

## Support

For issues, refer to the main system architect (you) or review:
- Backend logs: `/var/log/supervisor/backend.*.log`
- Frontend logs: `/var/log/supervisor/frontend.*.log`
- MongoDB logs: `/var/log/supervisor/mongodb.*.log`

---

**Built with**: FastAPI, React, MongoDB, OpenAI, Anthropic, Google APIs
**Version**: 1.0.0 (Phase 1)
**Status**: ✅ Operational
