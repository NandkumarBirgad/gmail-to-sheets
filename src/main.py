"""
Main Entry Point
Orchestrates the Gmail to Sheets automation workflow
"""

import sys
import os
import json
import logging

# Add src directory to path
# Add project root directory to path to allow importing config.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from gmail_service import GmailService
from sheets_service import SheetsService
from email_parser import EmailParser
import config


class StateManager:
    """
    Manages persistent state to track processed emails
    
    State is stored in a JSON file containing:
    - processed_message_ids: Set of message IDs already processed
    - last_run_timestamp: Timestamp of last successful run
    
    This approach was chosen because:
    1. Simple and reliable - JSON file is easy to read and debug
    2. Fast lookups - Using a set for O(1) duplicate checking
    3. Persistent - Survives program restarts
    4. No external dependencies - No database needed
    """
    
    def __init__(self, state_file=config.STATE_PATH):
        self.state_file = state_file
        self.state = self._load_state()
    
    def _load_state(self):
        """Load state from file or create new state"""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    # Convert list back to set for fast lookups
                    state['processed_message_ids'] = set(state.get('processed_message_ids', []))
                    return state
            except Exception as e:
                print(f"Error loading state file: {e}")
                return self._create_new_state()
        else:
            return self._create_new_state()
    
    def _create_new_state(self):
        """Create a new empty state"""
        return {
            'processed_message_ids': set(),
            'last_run_timestamp': None
        }
    
    def save_state(self):
        """Save current state to file"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
            
            # Convert set to list for JSON serialization
            state_to_save = {
                'processed_message_ids': list(self.state['processed_message_ids']),
                'last_run_timestamp': self.state['last_run_timestamp']
            }
            
            with open(self.state_file, 'w') as f:
                json.dump(state_to_save, f, indent=2)
            
            print(f"State saved successfully. Total processed: {len(self.state['processed_message_ids'])}")
        
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def is_processed(self, message_id):
        """Check if a message has already been processed"""
        return message_id in self.state['processed_message_ids']
    
    def mark_as_processed(self, message_id):
        """Mark a message as processed"""
        self.state['processed_message_ids'].add(message_id)
    
    def update_last_run(self):
        """Update the last run timestamp"""
        from datetime import datetime
        self.state['last_run_timestamp'] = datetime.now().isoformat()


def main():
    """
    Main workflow:
    1. Initialize services
    2. Load state
    3. Fetch unread emails
    4. Filter out already processed emails
    5. Parse and format new emails
    6. Append to Google Sheet
    7. Mark emails as read
    8. Save state
    """
    
    # Configure logging
    os.makedirs(os.path.dirname(config.LOG_FILE), exist_ok=True)
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config.LOG_FILE),
            logging.StreamHandler(sys.stdout)
        ]
    )
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("Gmail to Google Sheets Automation Started")
    logger.info("=" * 60)
    
    # Initialize state manager
    logger.info("[1/7] Loading state...")
    state_manager = StateManager()
    
    # Initialize Gmail service
    logger.info("[2/7] Connecting to Gmail...")
    gmail = GmailService()
    
    # Initialize Sheets service
    logger.info("[3/7] Connecting to Google Sheets...")
    sheets = SheetsService()
    sheets.initialize_sheet()
    
    # Fetch unread emails
    logger.info("[4/7] Fetching unread emails...")
    messages = gmail.fetch_unread_emails()
    
    if not messages:
        logger.info("No unread emails found. Exiting.")
        return
    
    # Filter out already processed emails AND apply subject filter
    logger.info("[5/7] Filtering new emails...")
    new_messages = []
    
    # Get filters from config
    filters = [f.lower() for f in config.SUBJECT_FILTERS] if config.SUBJECT_FILTERS else []
    if filters:
        logger.info(f"Applying filters: {filters}")

    for message in messages:
        message_id = message['id']
        
        # 1. Check if processed
        if state_manager.is_processed(message_id):
            logger.debug(f"Skipping processed email: {message_id}")
            continue

        # 2. Check Subject Filter (if configured)
        if filters:
            # We need to parse headers to get subject for filtering
            # Note: This is slightly inefficient as we parse twice (here and later), 
            # but cleaner for separation of concerns without refactoring everything.
            temp_parsed = EmailParser.parse_message(message)
            subject = temp_parsed.get('subject', '').lower()
            
            if not any(f in subject for f in filters):
                logger.debug(f"Skipping email (subject mismatch): {subject[:30]}...")
                continue
        
        new_messages.append(message)
    
    if not new_messages:
        logger.info("All unread emails have already been processed or filtered out.")
        return
    
    logger.info(f"Found {len(new_messages)} new email(s) to process.")
    
    # Parse emails and prepare rows for sheet
    logger.info("[6/7] Processing emails...")
    rows_to_add = []
    processed_ids = []
    
    for message in new_messages:
        try:
            # Parse email metadata
            parsed_data = EmailParser.parse_message(message)
            
            # Get email body
            body = gmail.get_message_body(message)
            
            # Format for sheet
            row = EmailParser.format_for_sheet(parsed_data, body)
            rows_to_add.append(row)
            processed_ids.append(parsed_data['message_id'])
            
            logger.info(f"  ✓ Parsed: {parsed_data['subject'][:50]}...")
        
        except Exception as e:
            logger.error(f"  ✗ Error processing message {message['id']}: {e}")
    
    # Append to Google Sheet
    logger.info("[7/7] Adding emails to Google Sheet...")
    if rows_to_add:
        sheets.append_rows(rows_to_add)
        
        # Mark emails as read (if configured)
        if config.MARK_AS_READ:
            logger.info("Marking emails as read...")
            for message_id in processed_ids:
                gmail.mark_as_read(message_id)
        
        # Update state
        for message_id in processed_ids:
            state_manager.mark_as_processed(message_id)
        
        state_manager.save_state()
        
        logger.info("=" * 60)
        logger.info(f"✓ SUCCESS! Processed {len(rows_to_add)} email(s)")
        logger.info("=" * 60)
        
        # Auto-open Google Sheet
        try:
            import webbrowser
            sheet_url = f"https://docs.google.com/spreadsheets/d/{config.SPREADSHEET_ID}"
            logger.info(f"Opening Google Sheet: {sheet_url}")
            webbrowser.open(sheet_url)
        except Exception as e:
            logger.warning(f"Could not open browser: {e}")

    else:
        logger.info("No emails were successfully processed.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)