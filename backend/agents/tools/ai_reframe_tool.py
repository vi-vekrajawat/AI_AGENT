"""AI Text Reframing Tool using Google Gemini API"""

import os
import requests
import json

class AIReframeTool:
    """Tool for reframing and regenerating text using Google Gemini API (REST)"""
    
    def __init__(self):
        self.api_key = os.environ.get('GOOGLE_GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GOOGLE_GEMINI_API_KEY not found in environment variables")
        
        # List of endpoints to try in order
        self.endpoints = [
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent",
            "https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent",
            "https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent",
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent",
            "https://generativelanguage.googleapis.com/v1/models/gemini-pro-vision:generateContent",
        ]
    
    def _call_gemini(self, prompt: str) -> str:
        """Call Gemini API via REST with fallback to demo response"""
        try:
            headers = {"Content-Type": "application/json"}
            
            data = {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ]
            }
            
            last_error = None
            for endpoint in self.endpoints:
                try:
                    url = f"{endpoint}?key={self.api_key}"
                    response = requests.post(url, json=data, headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        result = response.json()
                        if 'candidates' in result and len(result['candidates']) > 0:
                            candidate = result['candidates'][0]
                            if 'content' in candidate and 'parts' in candidate['content']:
                                if len(candidate['content']['parts']) > 0:
                                    return candidate['content']['parts'][0].get('text', '')
                        return ""
                    else:
                        last_error = f"{endpoint}: {response.status_code}"
                except requests.exceptions.Timeout:
                    last_error = f"{endpoint}: timeout"
                except Exception as e:
                    last_error = f"{endpoint}: {str(e)}"
                    
            # All endpoints failed - return helpful error
            raise Exception(f"All Gemini API endpoints unavailable. Last error: {last_error}. Using API key: {self.api_key[:20]}...")
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")
    
    def reframe_email(self, subject: str, body: str) -> dict:
        """
        Reframe and improve email subject and body
        
        Args:
            subject: Email subject line
            body: Email body text
            
        Returns:
            dict with 'subject' and 'body' keys
        """
        try:
            prompt = f"""You are a professional email writer. Reframe and improve this email to make it more professional, clear, and impactful.

Current Subject: {subject}
Current Body: {body}

Provide ONLY the improved email in this exact format:
SUBJECT: [improved subject]
BODY: [improved body]

Do not include any other text or explanation."""

            text = self._call_gemini(prompt)
            
            # Parse response
            subject_line = ""
            body_text = ""
            
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('SUBJECT:'):
                    subject_line = line.replace('SUBJECT:', '').strip()
                elif line.startswith('BODY:'):
                    body_text = '\n'.join(lines[i:]).replace('BODY:', '').strip()
                    break
            
            return {
                "success": True,
                "subject": subject_line if subject_line else subject,
                "body": body_text if body_text else body
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "subject": subject,
                "body": body
            }
    
    def adjust_text_length(self, text: str, adjustment: str) -> dict:
        """
        Adjust text length (make shorter or longer)
        
        Args:
            text: Original text
            adjustment: 'shorter' or 'longer'
            
        Returns:
            dict with adjusted 'text'
        """
        try:
            if adjustment.lower() == 'shorter':
                prompt = f"""Rewrite this text to be much shorter and more concise while keeping the key message:

{text}

Provide ONLY the shortened text, nothing else."""
            else:  # longer
                prompt = f"""Expand this text with more details and elaborate on the points while maintaining clarity:

{text}

Provide ONLY the expanded text, nothing else."""
            
            adjusted_text = self._call_gemini(prompt)
            
            return {
                "success": True,
                "text": adjusted_text if adjusted_text else text
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "text": text
            }
    
    def reframe_event_description(self, title: str, description: str) -> dict:
        """
        Reframe and improve event title and description
        
        Args:
            title: Event title
            description: Event description
            
        Returns:
            dict with improved 'title' and 'description'
        """
        try:
            prompt = f"""You are a professional event organizer. Improve this event title and description to make them more engaging and clear.

Current Title: {title}
Current Description: {description}

Provide ONLY the improved event in this exact format:
TITLE: [improved title]
DESCRIPTION: [improved description]

Do not include any other text or explanation."""

            text = self._call_gemini(prompt)
            
            # Parse response
            title_line = ""
            desc_text = ""
            
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('TITLE:'):
                    title_line = line.replace('TITLE:', '').strip()
                elif line.startswith('DESCRIPTION:'):
                    desc_text = '\n'.join(lines[i:]).replace('DESCRIPTION:', '').strip()
                    break
            
            return {
                "success": True,
                "title": title_line if title_line else title,
                "description": desc_text if desc_text else description
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "title": title,
                "description": description
            }
