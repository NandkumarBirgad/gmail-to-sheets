import os

# Base directory setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Google API Scopes
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
SHEETS_SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Paths
CREDENTIALS_PATH = os.path.join(BASE_DIR, 'credentials', 'credentials.json')
TOKEN_PATH = os.path.join(BASE_DIR, 'credentials', 'token.json')
STATE_PATH = os.path.join(BASE_DIR, 'credentials', 'state.json')

# Google Sheet Configuration
# Replace this with your actual Google Sheet ID after creating a sheet
SPREADSHEET_ID = '1Ir8jOMttOamHTFgjq1w-Bzm-9ZbBjSSAMmU43nFaWFs'
SHEET_NAME = 'EmailLog'

# Email processing configuration
MAX_RESULTS = 100  # Maximum number of emails to fetch per run
MARK_AS_READ = True  # Whether to mark emails as read after processing
SUBJECT_FILTERS = []  # List of keywords to filter by (e.g., ['Invoice', 'Job']). Empty list [] means process all.

# Logging Configuration
LOG_FILE = os.path.join(BASE_DIR, 'logs', 'automation.log')
LOG_LEVEL = 'INFO'


# Column headers for the Google Sheet
SHEET_HEADERS = ['From', 'Subject', 'Date', 'Content']