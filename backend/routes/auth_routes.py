from fastapi import APIRouter, HTTPException, Query
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import requests
import os
from fastapi.responses import RedirectResponse

from models.database import db

router = APIRouter(prefix="/api/auth", tags=["authentication"])

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/calendar'
]

@router.get("/google/login")
async def google_login(user_id: str = Query(...)):
    """Initiate Google OAuth flow"""
    try:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": os.environ.get('GOOGLE_CLIENT_ID'),
                    "client_secret": os.environ.get('GOOGLE_CLIENT_SECRET'),
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [os.environ.get('GOOGLE_REDIRECT_URI')]
                }
            },
            scopes=SCOPES,
            redirect_uri=os.environ.get('GOOGLE_REDIRECT_URI')
        )
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            prompt='consent',
            state=user_id  # Pass user_id as state
        )
        
        return {
            "authorization_url": authorization_url,
            "state": state
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/google/callback")
async def google_callback(code: str, state: str):
    """Handle Google OAuth callback"""
    try:
        user_id = state
        
        # Exchange code for tokens
        token_response = requests.post(
            'https://oauth2.googleapis.com/token',
            data={
                'code': code,
                'client_id': os.environ.get('GOOGLE_CLIENT_ID'),
                'client_secret': os.environ.get('GOOGLE_CLIENT_SECRET'),
                'redirect_uri': os.environ.get('GOOGLE_REDIRECT_URI'),
                'grant_type': 'authorization_code'
            }
        ).json()
        
        if 'error' in token_response:
            raise HTTPException(status_code=400, detail=token_response['error'])
        
        # Get user email
        user_info = requests.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {token_response["access_token"]}'}
        ).json()
        
        # Save tokens
        await db.save_oauth_tokens(user_id, "google", token_response)
        
        # Save user email
        user = await db.get_user(user_id)
        if not user:
            await db.create_user(user_id, user_info.get('email'))
        
        # Redirect to frontend
        frontend_url = os.environ.get('REACT_APP_BACKEND_URL', 'http://localhost:3000')
        return RedirectResponse(url=f"{frontend_url}/?connected=gmail")
    
    except Exception as e:
        print(f"OAuth callback error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/google/refresh")
async def refresh_google_token(user_id: str):
    """Refresh expired Google OAuth token"""
    try:
        tokens = await db.get_oauth_tokens(user_id, "google")
        if not tokens or 'refresh_token' not in tokens:
            raise HTTPException(status_code=400, detail="No refresh token available")
        
        creds = Credentials(
            token=None,
            refresh_token=tokens['refresh_token'],
            token_uri="https://oauth2.googleapis.com/token",
            client_id=os.environ.get('GOOGLE_CLIENT_ID'),
            client_secret=os.environ.get('GOOGLE_CLIENT_SECRET')
        )
        
        creds.refresh(Request())
        
        new_tokens = {
            'access_token': creds.token,
            'refresh_token': tokens['refresh_token'],
            'token_uri': creds.token_uri
        }
        
        await db.save_oauth_tokens(user_id, "google", new_tokens)
        
        return {"success": True, "access_token": creds.token}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))