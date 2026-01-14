# 🎥 Demo Video Script: Gmail to Sheets Automation

**Time Limit:** 2-3 minutes
**Goal:** Demonstrate the automation flow, data extraction, and duplicate prevention.

---

### Phase 1: Introduction & Setup (0:00 - 0:30)

1.  **Start Recording:** Open your screen recorder (OBS, Loom, etc.).
2.  **Opening Line:**
    > "Hello, my name is **Nandkumar Laxman Birgad**. This is my submission for the Gmail to Google Sheets Automation assignment."
3.  **Show the Codebase:**
    *   Briefly show VS Code with the project open.
    *   Point out the `src` folder and `config.py`.
4.  **Show the Input/Output:**
    *   Open your **Gmail Inbox** (show the unread emails).
    *   Open the **Google Sheet** (show that it is currently empty or has the headers ready).

---

### Phase 2: First Run - The Magic Happens (0:30 - 1:15)

1.  **Action:** Open the terminal in VS Code.
2.  **Command:** Type `python src/main.py` and hit Enter.
3.  **Narrate while it runs:**
    > "I am now running the main script. You can see the logs here..."
    *   *Point to the terminal output showing `[Connecting to Gmail...]`, `[Fetching unread emails...]`.*
    > "The script connects to the Gmail API using OAuth, fetches only the unread emails, and parses the HTML content."
4.  **Show Result:**
    *   Switch to the **Google Sheet** browser tab.
    *   Watch the rows appear (or refresh if needed).
    > "As you can see, the emails have been successfully extracted. We have the Sender, Subject, Date, and the cleaned Content text."

---

### Phase 3: Duplicate Prevention (1:15 - 2:00)

1.  **The Question:**
    > "Now, what happens if I run the script again? We don't want duplicate entries."
2.  **Action:** Run `python src/main.py` again immediately.
3.  **Observe Output:**
    *   The terminal should say: `Skipping processed email...` or `No new emails found`.
4.  **Explanation (Crucial Step):**
    > "Notice that it says '0 new emails found'. This is handled by my **State Manager**."
    *   *Open `credentials/state.json` in VS Code.*
    > "The script stores the unique ID of every processed email in this `state.json` file. Before adding an email to the sheet, it checks this local file to ensure the ID doesn't already exist. This prevents duplicates efficiently."

---

### Phase 4: Conclusion (2:00 - 2:30)

1.  **Bonus Features (Optional):**
    > "I've also implemented logging, error retries, and a Docker setup for deployment."
2.  **Closing:**
    > "This creates a robust, reliable pipeline from Gmail to Sheets. Thank you for watching!"
3.  **Stop Recording.**

---

**💡 Pro Tip:** Make sure your `credentials/state.json` is cleared (or deleted) before you start the video if you want to show the "First Run" again!
