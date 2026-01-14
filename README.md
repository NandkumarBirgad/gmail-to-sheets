# Gmail to Sheets Automation

**Author:** Nandkumar Laxman Birgad

---

## 📋 Project Overview

This project is a Python-based automation tool that connects your Gmail Inbox to a Google Spreadsheet. It automatically fetches unread emails, extracts key details (Sender, Subject, Date, Content), and logs them into a structured Google Sheet. 

It is designed to be:
*   **Efficient:** Processes only new emails.
*   **Smart:** Prevents duplicate entries using a state management system.
*   **Secure:** Uses official Google OAuth 2.0 authentication.

---

## 🏗️ Architecture

![Architecture Diagram](proof/architecture_diagram.png)

The system consists of three main components:
1.  **Gmail Service:** Authenticates and fetches unread messages from the user's inbox.
2.  **Processing Logic:** The Python script parses the email body and filters out already processed IDs.
3.  **Sheets Service:** Appends the cleaned data to the target Google Sheet.

All state (processed message IDs) is stored locally in `state.json` to ensure continuity across runs.

---

## 🚀 Setup & Installation

### Prerequisites
*   Python 3.8 or higher
*   A Google Cloud Project with Gmail and Sheets APIs enabled
*   `credentials.json` file from Google Cloud Console

### Step-by-Step Instructions

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/gmail-to-sheets.git
    cd gmail-to-sheets
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Credentials**
    *   Place your `credentials.json` file in the `credentials/` folder.

4.  **Run the Automation**
    ```bash
    python src/main.py
    ```
    *On the first run, a browser window will open for you to log in with your Google account.*

---

## 🔐 OAuth Explanation

This application uses **OAuth 2.0** to securely access your data without ever seeing your password.

1.  **Client ID & Secret:** The app identifies itself to Google using `credentials.json`.
2.  **User Consent:** You are redirected to a Google permission screen to approve access to:
    *   `https://www.googleapis.com/auth/gmail.modify` (Read & Modify emails)
    *   `https://www.googleapis.com/auth/spreadsheets` (Read & Write sheets)
3.  **Token Exchange:** Once approved, Google sends a temporary code which the app exchanges for an **Access Token** and **Refresh Token**.
4.  **Persistent Access:** These tokens are saved in `credentials/token.json`. Future runs use this token to authenticate automatically without user intervention.

---

## 🛡️ Duplicate Prevention & State Management

To avoid adding the same email twice, the system uses a **local state file** (`credentials/state.json`).

*   **Before processing:** The script loads the set of `processed_message_ids` from the file.
*   **During fetching:** It checks if the unique Gmail Message ID exists in this set.
*   **If New:** The email is processed, added to the sheet, and the ID is added to the set.
*   **After processing:** The updated set is saved back to `state.json`.

**Why this approach?**
It is faster and more reliable than querying the Google Sheet for existing rows, as it avoids unnecessary API calls and works even if the sheet content is modified manually.

---

## 💡 Challenge & Solution

**Challenge:** 
Handling the "token expiration" issue where the script would stop working after an hour.

**Solution:**
I implemented **automatic token refreshing** using the `google.auth.transport.requests` module. The script checks if the loaded token is expired (`creds.expired`). If it is, and a refresh token is available (`creds.refresh_token`), it automatically sends a request to Google's auth server to get a fresh access token seamlessly, allowing the script to run indefinitely without re-authentication.

---

## ⚠️ Limitations

1.  **Desktop Only:** The initial OAuth setup requires a local browser to click "Allow".
2.  **API Quotas:** Google has daily limits on API usage (though this script uses very little).
3.  **Attachment Handling:** Currently, the script extracts text content but does not download or save attachments.

---

*This project was developed by **Nandkumar Laxman Birgad** as part of the assignments.*
