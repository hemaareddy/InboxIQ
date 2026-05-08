# 📬 InboxIQ — AI-Style Inbox Assistant

> **Smart email analysis — fully offline, no API keys required.**

InboxIQ is a local-first email assistant that connects to your Gmail via IMAP, fetches your emails, and uses a custom rule-based NLP engine to categorize, prioritize, summarize, and explain your emails — all without sending your data to any external AI service.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 Smart Categorization | Classifies emails into 8 categories using keyword & heuristic analysis |
| 🔥 Urgency Detection | Scores emails for urgency using 50+ keyword patterns |
| 💡 Plain English Summaries | Generates intelligent, specific summaries per email |
| 📖 Email Explainer | Translates corporate/legal jargon into simple language |
| 📊 Analytics Dashboard | Charts showing category/priority distribution |
| 🎮 Demo Mode | Works without Gmail — loads realistic sample emails |
| 🔒 100% Local | Credentials never stored; no data leaves your machine |

---

## 🚀 Installation

### Prerequisites
- Python 3.11+
- pip

### Steps

```bash
# 1. Clone or download the project
cd InboxIQ

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 🔑 Gmail App Password Setup

InboxIQ uses IMAP to read your emails. Gmail requires an **App Password** (not your regular password) when 2-Step Verification is enabled.

1. Go to [myaccount.google.com](https://myaccount.google.com)
2. Navigate to **Security** → **2-Step Verification** → **App Passwords**
3. Select **Mail** as the app and **Other** as the device (name it "InboxIQ")
4. Copy the generated 16-character password
5. Paste it into InboxIQ's login screen

> **No App Passwords option?** Make sure 2-Step Verification is turned on first.

---

## 🎮 Demo Mode

You don't need a Gmail account to try InboxIQ. Click **"Try Demo Mode"** on the login screen to load 8 realistic sample emails covering:

- Google internship interview invitation
- University assignment deadline reminder
- HDFC Bank credit card payment due
- Amazon promotional sale email
- Crypto investment scam email
- TechCorp onboarding documents request
- Personal birthday dinner plans
- University semester registration

---

## 🏗️ Architecture

```
InboxIQ/
│
├── app.py                    # Main Streamlit app & routing
│
├── modules/
│   ├── email_fetcher.py      # Gmail IMAP connection & email fetching
│   ├── email_processor.py    # HTML cleaning, normalization, signature removal
│   ├── local_analyzer.py     # Core AI engine: categorization, urgency, summaries
│   ├── explain_email.py      # Plain-English explanation generator
│   └── ui_components.py      # Reusable Streamlit UI components
│
├── utils/
│   ├── helpers.py            # Utility functions (load demo, format, etc.)
│   └── validators.py         # Input validation
│
├── assets/
│   └── styles.css            # Custom CSS styling
│
├── demo/
│   └── mock_emails.json      # 8 realistic sample emails
│
├── requirements.txt
└── README.md
```

### How the Local AI Engine Works

The `local_analyzer.py` module replaces an LLM with a multi-layer scoring system:

```
Email Text
    ↓
[Urgency Scoring]    → 50+ keyword patterns, regex, position weighting
    ↓
[Category Scoring]   → Strong/weak keyword sets per category + domain heuristics  
    ↓
[Spam/Promo Detection] → Regex phrase matching
    ↓
[Summary Generation] → Sentence scoring: dates, money amounts, action verbs
    ↓
[Explanation] → Template + heuristic + jargon replacement
    ↓
Analysis Output
```

**Urgency score thresholds:**
- `≥ 8` → High Priority
- `4–7` → Medium Priority  
- `< 4` → Low Priority
- Interviews always → High Priority (override)

---

## 📁 Categories

| Category | Detects |
|---|---|
| 💼 Internship | Offers, onboarding, interview invitations, stipend info |
| 🎓 College | Assignments, exams, registration, academic notices |
| 🏢 Office | Meetings, performance reviews, work tasks |
| 💳 Finance | Bills, bank statements, payments, invoices |
| 👤 Personal | Friends, family, events, casual emails |
| 🏷️ Promotions | Sales, discounts, newsletters, marketing |
| 🚫 Spam | Scams, crypto schemes, lottery fraud |
| 📬 Miscellaneous | Everything else |

---

## 🔒 Privacy

- Credentials are stored **only in memory** for the duration of the session
- No email content is sent to any external server or API
- The app runs completely locally after installation
- No database, no logging, no tracking

---

## 🛠️ Tech Stack

- **Streamlit** — Web UI framework
- **imaplib** — Gmail IMAP access (Python stdlib)
- **BeautifulSoup4 + lxml** — HTML email parsing
- **regex** — Pattern matching for NLP
- **Plotly** — Analytics charts
- **TextBlob** — (available for extension)

---

## 🤝 Extending InboxIQ

Want to add real NLP? Replace or augment `local_analyzer.py` with:

```python
# Optional: Add TextBlob sentiment
from textblob import TextBlob
sentiment = TextBlob(body).sentiment.polarity

# Optional: Add spaCy for named entity recognition
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp(body)
dates = [ent.text for ent in doc.ents if ent.label_ == "DATE"]
```

---

## 📸 Screenshots

*(Run the app in Demo Mode to see the full UI)*

- **Login Page** — Modern dark UI with privacy disclosure
- **Inbox View** — Email cards with category/priority badges
- **Email Detail** — 4-tab view: AI Analysis, Body, Plain English, Action Steps
- **Analytics** — Donut chart + bar chart dashboard

---

*Built with ❤️ using Python + Streamlit. Fully local, fully private.*
