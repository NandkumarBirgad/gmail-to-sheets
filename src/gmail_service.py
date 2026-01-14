"""
Gmail Service Module
Handles all Gmail API interactions including authentication and email fetching
"""

import os
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import time
import random
import logging
from bs4 import BeautifulSoup
import config

logger = logging.getLogger(__name__)

def retry_api_call(max_retries=3, initial_delay=1):
    """Decorator for retrying API calls with exponential backoff"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except HttpError as e:
                    last_exception = e
                    # 429: Too Many Requests, 5xx: Server Error
                    if e.resp.status in [429, 500, 502, 503, 504]:
                        logger.warning(f"API Error {e.resp.status}: Retrying in {delay}s... (Attempt {attempt+1}/{max_retries})")
                        time.sleep(delay)
                        delay *= 2 + random.uniform(0, 1) # Exponential backoff with jitter
                    else:
                        raise e
                except Exception as e:
                    logger.error(f"Unexpected error in {func.__name__}: {e}")
                    raise e
            
            logger.error(f"Failed after {max_retries} attempts.")
            raise last_exception
        return wrapper
    return decorator


class GmailService:
    """Gmail API service wrapper"""
    
    def __init__(self):
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """
        Authenticate with Gmail API using OAuth 2.0
        
        This method:
        1. Checks for existing token
        2. Refreshes token if expired
        3. Initiates OAuth flow if no valid token exists
        4. Saves credentials for future use
        """
        creds = None
        
        # Load existing credentials if available
        if os.path.exists(config.TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(
                config.TOKEN_PATH, 
                config.GMAIL_SCOPES
            )
        
        # If credentials don't exist or are invalid, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                print("Starting OAuth 2.0 authentication flow...")
                if not os.path.exists(config.CREDENTIALS_PATH):
                    raise FileNotFoundError(
                        f"Credentials file not found at {config.CREDENTIALS_PATH}. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    config.CREDENTIALS_PATH,
                    config.GMAIL_SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials for future runs
            os.makedirs(os.path.dirname(config.TOKEN_PATH), exist_ok=True)
            with open(config.TOKEN_PATH, 'w') as token:
                token.write(creds.to_json())
            print("Authentication successful!")
        
        # Build the Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
    
    @retry_api_call()
    def fetch_unread_emails(self, max_results=None):
        """
        Fetch unread emails from inbox
        
        Args:
            max_results: Maximum number of emails to fetch (default from config)
            
        Returns:
            List of email message objects
        """
        if max_results is None:
            max_results = config.MAX_RESULTS
        
        try:
            # Query for unread emails in inbox
            results = self.service.users().messages().list(
                userId='me',
                labelIds=['INBOX'],
                q='is:unread',
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                print("No unread emails found.")
                return []
            
            print(f"Found {len(messages)} unread email(s)")
            
            # Fetch full message details for each email
            detailed_messages = []
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='full'
                ).execute()
                detailed_messages.append(msg)
            
            return detailed_messages
        
        except HttpError as error:
            print(f"An error occurred while fetching emails: {error}")
            return []
    
    def mark_as_read(self, message_id):
        """
        Mark an email as read by removing the UNREAD label
        
        Args:
            message_id: The ID of the message to mark as read
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
        except HttpError as error:
            print(f"Error marking message {message_id} as read: {error}")
    
    def get_message_body(self, message):
        """
        Extract the email body from message payload
        
        Args:
            message: Gmail message object
            
        Returns:
            Plain text body of the email
        """
        try:
            # Check if message has parts (multipart email)
            if 'parts' in message['payload']:
                parts = message['payload']['parts']
                body = self._extract_body_from_parts(parts)
            else:
                # Simple email with body directly in payload
                body_data = message['payload'].get('body', {}).get('data', '')
                body = self._decode_body(body_data)
            
            body = body.strip() if body else ""
            
            # Convert HTML to plain text if it looks like HTML
            if body and ('<' in body and '>' in body):
                try:
                    soup = BeautifulSoup(body, 'html.parser')
                    # Get text with separator to preserve some structure
                    text = soup.get_text(separator=' ', strip=True)
                    return text
                except Exception as e:
                    logger.warning(f"Failed to parse HTML with BeautifulSoup: {e}")
                    return body
            
            return body
        
        except Exception as e:
            print(f"Error extracting message body: {e}")
            return ""
    
    def _extract_body_from_parts(self, parts):
        """
        Recursively extract body from message parts
        
        Args:
            parts: List of message parts
            
        Returns:
            Decoded message body
        """
        body = ""
        
        for part in parts:
            mime_type = part.get('mimeType', '')
            
            # Look for plain text part first
            if mime_type == 'text/plain':
                body_data = part.get('body', {}).get('data', '')
                return self._decode_body(body_data)
            
            # If it has nested parts, recurse
            if 'parts' in part:
                body = self._extract_body_from_parts(part['parts'])
                if body:
                    return body
            
            # Fall back to HTML if no plain text found
            if mime_type == 'text/html' and not body:
                body_data = part.get('body', {}).get('data', '')
                body = self._decode_body(body_data)
        
        return body
    
    def _decode_body(self, data):
        """
        Decode base64url encoded message body
        
        Args:
            data: Base64url encoded string
            
        Returns:
            Decoded string
        """
        if not data:
            return ""
        
        try:
            # Gmail uses base64url encoding
            decoded_bytes = base64.urlsafe_b64decode(data)
            return decoded_bytes.decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"Error decoding body: {e}")
            return ""