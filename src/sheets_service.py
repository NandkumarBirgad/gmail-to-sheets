"""
Google Sheets Service Module
Handles all Google Sheets API interactions
"""

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import config


class SheetsService:
    """Google Sheets API service wrapper"""
    
    def __init__(self):
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """
        Authenticate with Google Sheets API using OAuth 2.0
        
        Uses the same token as Gmail if scopes are combined,
        otherwise creates a separate token for Sheets
        """
        creds = None
        
        # Try to use existing token
        if os.path.exists(config.TOKEN_PATH):
            creds = Credentials.from_authorized_user_file(
                config.TOKEN_PATH,
                config.GMAIL_SCOPES + config.SHEETS_SCOPES
            )
        
        # If credentials don't exist or are invalid, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("Refreshing Sheets credentials...")
                creds.refresh(Request())
            else:
                print("Authenticating with Google Sheets...")
                if not os.path.exists(config.CREDENTIALS_PATH):
                    raise FileNotFoundError(
                        f"Credentials file not found at {config.CREDENTIALS_PATH}"
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    config.CREDENTIALS_PATH,
                    config.GMAIL_SCOPES + config.SHEETS_SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials
            os.makedirs(os.path.dirname(config.TOKEN_PATH), exist_ok=True)
            with open(config.TOKEN_PATH, 'w') as token:
                token.write(creds.to_json())
        
        # Build the Sheets service
        self.service = build('sheets', 'v4', credentials=creds)
    
    def initialize_sheet(self):
        """
        Initialize the Google Sheet with headers if not already present
        
        This method:
        1. Checks if the sheet has any data
        2. If empty, adds the header row
        """
        try:
            # Check if sheet exists and has data
            result = self.service.spreadsheets().values().get(
                spreadsheetId=config.SPREADSHEET_ID,
                range=f'{config.SHEET_NAME}!A1:D1'
            ).execute()
            
            values = result.get('values', [])
            
            # If no headers found, add them
            if not values:
                print("Initializing sheet with headers...")
                self.service.spreadsheets().values().update(
                    spreadsheetId=config.SPREADSHEET_ID,
                    range=f'{config.SHEET_NAME}!A1:D1',
                    valueInputOption='RAW',
                    body={'values': [config.SHEET_HEADERS]}
                ).execute()
                print("Headers added successfully!")
            else:
                print("Sheet already initialized.")
        
        except HttpError as error:
            # Handle both 404 (Not Found) and 400 (Bad Request - Unable to parse range)
            # 400 often happens when the sheet name doesn't exist
            if error.resp.status == 404 or error.resp.status == 400:
                print(f"Sheet '{config.SHEET_NAME}' not found or invalid. Creating it...")
                try:
                    self._create_sheet()
                    self.initialize_sheet() # Recursively try again
                except HttpError as create_error:
                    # If create fails (e.g., sheet already exists but we couldn't access it?), raise original
                    print(f"Failed to create sheet: {create_error}")
                    raise error
            else:
                print(f"Error initializing sheet: {error}")
                raise
    
    def _create_sheet(self):
        """Create a new sheet in the spreadsheet"""
        try:
            request_body = {
                'requests': [{
                    'addSheet': {
                        'properties': {
                            'title': config.SHEET_NAME
                        }
                    }
                }]
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=config.SPREADSHEET_ID,
                body=request_body
            ).execute()
            
            print(f"Sheet '{config.SHEET_NAME}' created successfully!")
        
        except HttpError as error:
            print(f"Error creating sheet: {error}")
            raise
    
    def append_rows(self, rows):
        """
        Append multiple rows to the Google Sheet
        
        Args:
            rows: List of lists, where each inner list represents a row
                  Format: [[from, subject, date, content], ...]
        
        Returns:
            Number of rows successfully appended
        """
        if not rows:
            print("No rows to append.")
            return 0
        
        try:
            # Append rows to the sheet
            result = self.service.spreadsheets().values().append(
                spreadsheetId=config.SPREADSHEET_ID,
                range=f'{config.SHEET_NAME}!A:D',
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body={'values': rows}
            ).execute()
            
            updated_rows = result.get('updates', {}).get('updatedRows', 0)
            print(f"Successfully appended {updated_rows} row(s) to the sheet.")
            return updated_rows
        
        except HttpError as error:
            print(f"Error appending rows to sheet: {error}")
            return 0
    
    def get_existing_email_ids(self):
        """
        Get all existing email message IDs from the sheet
        
        This is used for duplicate prevention by checking which emails
        have already been processed.
        
        Note: This method is optional and depends on how you store state.
        An alternative is to use a separate state file.
        
        Returns:
            Set of message IDs already in the sheet
        """
        # This is a placeholder implementation
        # In the actual implementation, you might want to add a message ID column
        # or use the state file approach for better performance
        return set()
    
    def get_all_data(self):
        """
        Retrieve all data from the sheet
        
        Returns:
            List of rows (each row is a list of values)
        """
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=config.SPREADSHEET_ID,
                range=f'{config.SHEET_NAME}!A:D'
            ).execute()
            
            return result.get('values', [])
        
        except HttpError as error:
            print(f"Error reading sheet data: {error}")
            return []