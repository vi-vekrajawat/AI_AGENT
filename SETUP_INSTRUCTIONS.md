# AI Operating System - Setup Instructions

## Prerequisites

Before running this application on a new machine, ensure you have:

1. **Python 3.11+** installed
2. **Node.js 18+** and **npm** or **yarn** installed
3. **MongoDB** installed and running (local or cloud)
4. **Google Cloud Account** (for Gmail/Calendar OAuth)

## Quick Start Guide

### 1. Extract the ZIP File

```bash
unzip ai-os-code.zip
cd ai-os-code
```

### 2. Backend Setup

```bash
cd backend

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env file with your credentials (see below)
nano .env  # or use any text editor
```

#### Backend Environment Variables (.env)

Open `backend/.env` and configure:

```env
# MongoDB Configuration
MONGO_URL="mongodb://localhost:27017"
DB_NAME="ai_os"
CORS_ORIGINS="*"

# Emergent LLM Key (Already provided - for OpenAI & Claude)
EMERGENT_LLM_KEY=sk-emergent-fEcCc39783b257e8f4

# Google OAuth (You need to create these - see step 3)
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here
GOOGLE_REDIRECT_URI=http://localhost:3000/api/auth/google/callback

# WhatsApp Service (Optional for Phase 1)
WHATSAPP_SERVICE_URL=http://localhost:3001
```

### 3. Google OAuth Setup (Required for Gmail/Calendar)

#### Step 3.1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Create Project" or select existing project
3. Name it (e.g., "AI Operating System")
4. Click "Create"

#### Step 3.2: Enable APIs

1. In the left sidebar, go to **APIs & Services** → **Library**
2. Search for and enable:
   - **Gmail API**
   - **Google Calendar API**

#### Step 3.3: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. If prompted, configure OAuth consent screen:
   - User Type: **External**
   - App name: "AI Operating System"
   - User support email: your email
   - Developer contact: your email
   - Click **Save and Continue**
   - Scopes: Click **Add or Remove Scopes**
     - Add: `https://www.googleapis.com/auth/gmail.readonly`
     - Add: `https://www.googleapis.com/auth/gmail.send`
     - Add: `https://www.googleapis.com/auth/calendar`
   - Click **Save and Continue**
   - Test users: Add your email
   - Click **Save and Continue**

4. Back to **Create OAuth client ID**:
   - Application type: **Web application**
   - Name: "AI OS Web Client"
   - Authorized redirect URIs:
     - Add: `http://localhost:3000/api/auth/google/callback` (for local)
     - Add: `https://your-domain.com/api/auth/google/callback` (for production)
   - Click **Create**

5. **Copy the Client ID and Client Secret**
6. Update `backend/.env`:
   ```env
   GOOGLE_CLIENT_ID=your_client_id_from_google
   GOOGLE_CLIENT_SECRET=your_client_secret_from_google
   ```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install
# or
yarn install

# Copy environment template
cp .env.example .env

# Edit .env with your backend URL
nano .env
```

#### Frontend Environment Variables (.env)

```env
# For local development
REACT_APP_BACKEND_URL=http://localhost:8001

# For production
# REACT_APP_BACKEND_URL=https://your-domain.com
```

### 5. MongoDB Setup

#### Option A: Local MongoDB

```bash
# Install MongoDB (Ubuntu/Debian)
sudo apt-get install -y mongodb-org

# Start MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod

# Verify it's running
sudo systemctl status mongod
```

#### Option B: MongoDB Atlas (Cloud)

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create free cluster
3. Create database user
4. Get connection string
5. Update `backend/.env`:
   ```env
   MONGO_URL="mongodb+srv://username:password@cluster.mongodb.net/"
   ```

### 6. Run the Application

#### Terminal 1 - Backend

```bash
cd backend
source venv/bin/activate
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

Backend will run on: http://localhost:8001

#### Terminal 2 - Frontend

```bash
cd frontend
npm start
# or
yarn start
```

Frontend will run on: http://localhost:3000

### 7. First Time Setup

1. Open browser: http://localhost:3000
2. You'll see the dashboard with 0/3 tools connected
3. Click **"Connect Gmail & Calendar"** button
4. Authorize with your Google account
5. You'll be redirected back to the dashboard
6. Tools should now show as "Connected"

## Testing the AI Agent

### Test Commands in Chat Interface

1. Go to **Chat** page
2. Try these commands:

**Check Status:**
```
What can you do?
```

**Send Email (requires approval):**
```
Send an email to test@example.com with subject "Test Email" and body "This is a test from AI OS"
```

**Create Calendar Event:**
```
Create a calendar event called "Team Meeting" tomorrow at 2 PM for 1 hour
```

**Read Emails:**
```
Show me my latest 5 emails
```

**Check Calendar:**
```
What's on my calendar this week?
```

## Project Structure

```
ai-os-code/
├── backend/
│   ├── server.py              # Main FastAPI app
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example          # Environment template
│   ├── agents/
│   │   ├── orchestrator.py   # AI brain
│   │   ├── memory_manager.py # Memory system
│   │   └── tools/            # Tool implementations
│   ├── models/
│   │   ├── database.py       # MongoDB operations
│   │   └── schemas.py        # Data models
│   ├── routes/
│   │   ├── auth_routes.py    # OAuth endpoints
│   │   └── agent_routes.py   # Agent API
│   └── permissions/
│       └── permission_manager.py
├── frontend/
│   ├── package.json          # Node dependencies
│   ├── .env.example         # Environment template
│   ├── src/
│   │   ├── App.js           # Main app
│   │   ├── pages/           # Dashboard, Chat, Memory, Logs
│   │   └── components/      # Reusable components
└── SETUP_INSTRUCTIONS.md    # This file
```

## Environment Variables Summary

### Backend (.env)
| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| MONGO_URL | MongoDB connection string | Yes | `mongodb://localhost:27017` |
| DB_NAME | Database name | Yes | `ai_os` |
| EMERGENT_LLM_KEY | AI models key (provided) | Yes | `sk-emergent-...` |
| GOOGLE_CLIENT_ID | OAuth client ID | Yes | `123456-abc.apps.googleusercontent.com` |
| GOOGLE_CLIENT_SECRET | OAuth secret | Yes | `GOCSPX-...` |
| GOOGLE_REDIRECT_URI | OAuth callback URL | Yes | `http://localhost:3000/api/auth/google/callback` |
| WHATSAPP_SERVICE_URL | WhatsApp service URL | No | `http://localhost:3001` |

### Frontend (.env)
| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| REACT_APP_BACKEND_URL | Backend API URL | Yes | `http://localhost:8001` |

## Common Issues & Solutions

### Issue 1: "Module not found" errors

**Solution:**
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### Issue 2: MongoDB connection failed

**Solution:**
- Check MongoDB is running: `sudo systemctl status mongod`
- Verify MONGO_URL in `.env`
- For Atlas, check network access and user credentials

### Issue 3: Google OAuth "redirect_uri_mismatch"

**Solution:**
- Verify GOOGLE_REDIRECT_URI in `.env` matches Google Console
- Must be exact match including protocol (http/https)
- For local: `http://localhost:3000/api/auth/google/callback`

### Issue 4: CORS errors in browser

**Solution:**
- Check REACT_APP_BACKEND_URL doesn't have trailing slash
- Verify backend CORS_ORIGINS includes frontend URL
- Clear browser cache

### Issue 5: "Emergent LLM Key" errors

**Solution:**
- The key is already provided in .env.example
- Ensure it's copied correctly to .env
- This key works for OpenAI and Claude APIs

## Production Deployment

### Backend (FastAPI)

```bash
# Install production server
pip install gunicorn

# Run with gunicorn
gunicorn server:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8001
```

### Frontend (React)

```bash
# Build for production
npm run build

# Serve with nginx or any static server
# Build output is in: frontend/build/
```

### Environment Variables for Production

1. Update `GOOGLE_REDIRECT_URI` to production domain
2. Update `REACT_APP_BACKEND_URL` to production backend
3. Use strong MongoDB credentials
4. Consider using environment-specific .env files

## API Documentation

Once running, visit:
- **Backend API Docs**: http://localhost:8001/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8001/redoc

## Security Notes

1. **Never commit .env files** to version control
2. **Rotate OAuth credentials** regularly
3. **Use HTTPS** in production
4. **Encrypt MongoDB** connections in production
5. **Review permissions** before enabling Autonomous mode

## Support & Troubleshooting

### Check Logs

```bash
# Backend logs (if running in terminal)
# Will show all API requests and errors

# Check MongoDB logs
sudo journalctl -u mongod -f
```

### Test API Directly

```bash
# Test backend health
curl http://localhost:8001/api/health

# Test agent status
curl "http://localhost:8001/api/agent/status?user_id=demo-user-001"
```

### Reset Database

```bash
# Connect to MongoDB
mongosh

# Switch to database
use ai_os

# Drop collections
db.dropDatabase()
```

## Next Steps After Setup

1. **Test basic functionality**: Send test email, create calendar event
2. **Explore Memory system**: Check what AI remembers
3. **Review Action Logs**: See complete audit trail
4. **Adjust Permission Mode**: Try Assisted or Autonomous modes
5. **Add more users**: Modify code to support multiple users

## Optional: WhatsApp Integration

WhatsApp requires a separate Node.js service (not included in base package).
See main README for Baileys integration instructions.

## License & Credits

- Built with: FastAPI, React, MongoDB, OpenAI, Anthropic
- OAuth: Google APIs
- UI Components: shadcn/ui
- AI Models: GPT-4o, Claude Sonnet 4.5

---

**Questions?** Review `/app/AI_OS_README.md` for detailed documentation.

**Ready to start?** Follow steps 1-7 above and you'll have your AI Operating System running!
