"""
Explain Email Module - Simplifies complex emails into plain language.
Uses template-based heuristics, pattern matching, and contextual explanations.
No AI API required.
"""

import re
from typing import Dict, List, Tuple


# ─────────────────────────────────────────────
# PHRASE SIMPLIFICATION DATABASE
# ─────────────────────────────────────────────

PHRASE_REPLACEMENTS = {
    # Corporate/Legal jargon
    "pursuant to": "as per",
    "as per our conversation": "like we discussed",
    "kindly revert": "please reply",
    "please revert": "please reply",
    "do the needful": "take care of this",
    "same may be": "it should be",
    "at your earliest convenience": "as soon as you can",
    "herewith attached": "attached here",
    "please find attached": "I've attached",
    "please find below": "here is",
    "with reference to": "about",
    "in this regard": "about this",
    "in continuation to": "following up on",
    "as discussed telephonically": "as we talked about on the phone",
    "please revert back": "please reply",
    "complete onboarding formalities": "finish the registration/paperwork steps",
    "onboarding formalities": "registration steps before starting",
    "joining formalities": "paperwork needed before your start date",
    "please do the needful": "please handle this",
    "enclosed herewith": "attached here",
    "acknowledging receipt": "confirming we received",
    "vis-a-vis": "compared to / regarding",
    "regarding the aforementioned": "about what was mentioned",
    "aforementioned": "previously mentioned",
    "per our discussion": "as we discussed",
    "endeavor to": "try to",
    "ensure compliance": "make sure you follow the rules",
    "adverse impact": "negative effect",
    "in lieu of": "instead of",
    "in lieu": "instead",
    "subject to approval": "if approved",
    "remit payment": "make the payment",
    "outstanding dues": "unpaid balance",
    "levy charges": "charge fees",
    "levy a penalty": "charge a penalty fee",
    "henceforth": "from now on",
    "forthwith": "immediately",
    "therein": "in it",
    "thereof": "of it",
    "hereto": "to this",
    "heretofore": "until now",
    "notwithstanding": "despite",
    "inasmuch as": "because",
    "stipulated time frame": "the required deadline",
    "mandatory compliance": "required by rules",
    "cognizance of the matter": "aware of the situation",
    "take cognizance": "take note",
    "immediate redressal": "quick resolution",
    "redressal of grievance": "resolution of your complaint",
    "under intimation to": "while notifying",
    "as intimated": "as mentioned",
    "convey our sincere apologies": "we're sorry",
    "regret to inform": "sorry to say",
}

# ─────────────────────────────────────────────
# CATEGORY-SPECIFIC EXPLANATION TEMPLATES
# ─────────────────────────────────────────────

CATEGORY_EXPLANATIONS = {
    "Internship": {
        "onboarding": (
            "This email is asking you to complete the paperwork and registration steps "
            "required before you officially start your internship. This usually includes "
            "submitting ID documents, signing your offer letter, and completing any forms."
        ),
        "interview": (
            "You've been invited for an internship interview! This email contains the "
            "date, time, and format of your interview. You need to confirm your availability "
            "by replying to this email."
        ),
        "offer": (
            "This is an internship offer letter. It outlines your role, start date, "
            "stipend, and the terms of your internship. Read it carefully and respond to accept."
        ),
        "default": (
            "This email is about your internship. It may contain important instructions, "
            "deadlines, or information about your role. Read it carefully and take action if needed."
        ),
    },
    "College": {
        "assignment": (
            "Your professor is sending you a reminder or update about a class assignment. "
            "Check the deadline carefully and make sure you submit before it's due. "
            "Late submissions are usually penalized or not accepted."
        ),
        "exam": (
            "This email is about an upcoming exam or test. It contains details about the "
            "date, time, syllabus, or format of the exam. Make note of all the key details."
        ),
        "registration": (
            "Your college/university is asking you to register for courses or complete "
            "enrollment for the upcoming semester. Act before the registration deadline "
            "to avoid losing your seat in classes."
        ),
        "default": (
            "This is an academic email from your educational institution. It may contain "
            "important updates about your courses, grades, or campus activities."
        ),
    },
    "Finance": {
        "payment": (
            "This is a billing or payment reminder. There is an amount due that you need "
            "to pay by a specific date. Late payment may result in additional charges or "
            "negative impact on your credit score."
        ),
        "bank": (
            "This is a communication from your bank. It contains information about your "
            "account, transactions, or a service. Verify it's from your actual bank before "
            "clicking any links."
        ),
        "security": (
            "This email is flagging a security concern with your financial account. "
            "If you didn't make this activity, contact your bank immediately. "
            "Never share your OTP, PIN, or password with anyone."
        ),
        "default": (
            "This is a financial email. It may relate to bills, payments, account statements, "
            "or investment updates. Review the amounts and dates carefully."
        ),
    },
    "Office": {
        "meeting": (
            "You've been invited to or reminded about a meeting. Check the date, time, "
            "and platform (in-person, Zoom, etc.) and add it to your calendar."
        ),
        "review": (
            "This email is about a performance review or appraisal. It may include feedback "
            "on your work or information about salary revision. Read it carefully."
        ),
        "default": (
            "This is a work-related email. It may require you to attend a meeting, complete "
            "a task, or respond to a colleague or manager."
        ),
    },
    "Promotions": {
        "default": (
            "This is a promotional email from a company or brand. They are advertising "
            "a sale, discount, or special offer. You don't need to act on this unless "
            "you're interested in the offer."
        ),
    },
    "Spam": {
        "default": (
            "⚠️ Warning: This email shows multiple signs of being a scam or spam. "
            "Do NOT click any links, provide personal information, or transfer any money. "
            "Mark it as spam and delete it immediately."
        ),
    },
    "Personal": {
        "default": (
            "This is a personal email from someone you know. It's a casual message about "
            "plans, events, or life updates. No urgent action is typically needed."
        ),
    },
    "Miscellaneous": {
        "default": (
            "This email doesn't fit neatly into a specific category. Read through it "
            "to understand what the sender needs and decide if any action is required."
        ),
    },
}


# ─────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────

def simplify_phrase(text: str) -> str:
    """Replace jargon and complex phrases with simpler alternatives."""
    result = text
    for complex_phrase, simple_phrase in PHRASE_REPLACEMENTS.items():
        # Case-insensitive replacement
        pattern = re.compile(re.escape(complex_phrase), re.IGNORECASE)
        result = pattern.sub(simple_phrase, result)
    return result


def detect_subtype(body: str, subject: str, category: str) -> str:
    """Detect the specific sub-type of an email within its category."""
    combined = (body + " " + subject).lower()

    if category == "Internship":
        if any(w in combined for w in ["onboarding", "joining formalities", "complete formalities", "document", "submit"]):
            return "onboarding"
        if any(w in combined for w in ["interview", "technical round", "coding test", "assessment"]):
            return "interview"
        if any(w in combined for w in ["offer letter", "congratulations", "pleased to offer", "we are happy to inform"]):
            return "offer"
        return "default"

    if category == "College":
        if any(w in combined for w in ["assignment", "homework", "lab report", "project submission"]):
            return "assignment"
        if any(w in combined for w in ["exam", "test", "quiz", "midterm", "final exam"]):
            return "exam"
        if any(w in combined for w in ["register", "registration", "enroll", "enrollment", "course selection"]):
            return "registration"
        return "default"

    if category == "Finance":
        if any(w in combined for w in ["payment due", "amount due", "bill", "invoice", "outstanding", "emi"]):
            return "payment"
        if any(w in combined for w in ["security alert", "suspicious", "unauthorized", "fraud"]):
            return "security"
        return "bank"

    if category == "Office":
        if any(w in combined for w in ["meeting", "conference", "standup", "sync"]):
            return "meeting"
        if any(w in combined for w in ["review", "appraisal", "performance", "feedback", "rating"]):
            return "review"
        return "default"

    return "default"


def extract_key_details(body: str, subject: str) -> List[Tuple[str, str]]:
    """
    Extract specific key details from the email body as label-value pairs.
    Used to display structured info in the explanation panel.
    """
    details = []

    # Date patterns
    date_patterns = [
        (r"(due\s+date|deadline|by|before|submit\s+by)[:\s]+([A-Za-z]+ \d{1,2},? \d{4}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", "Deadline"),
        (r"(interview\s+date|date)[:\s]+([A-Za-z]+ \d{1,2},? \d{4}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", "Interview Date"),
        (r"(payment due|due by)[:\s]+([A-Za-z]+ \d{1,2},? \d{4}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", "Payment Due"),
        (r"(start\s+date|joining\s+date)[:\s]+([A-Za-z]+ \d{1,2},? \d{4})", "Start Date"),
    ]

    for pattern, label in date_patterns:
        match = re.search(pattern, body, re.IGNORECASE)
        if match:
            details.append((label, match.group(2).strip()))

    # Time patterns
    time_match = re.search(r"(time|at)[:\s]+(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?(?:\s+\w{2,5})?)", body, re.IGNORECASE)
    if time_match:
        details.append(("Time", time_match.group(2).strip()))

    # Amount patterns
    amount_match = re.search(r"(total\s+amount|amount\s+due|minimum\s+due)[:\s]+([\$₹£€][\d,]+(?:\.\d{2})?|\d[\d,]+(?:\.\d{2})?(?:\s*(?:USD|INR|GBP|EUR))?)", body, re.IGNORECASE)
    if amount_match:
        details.append(("Amount Due", amount_match.group(2).strip()))

    # Format/platform
    platform_match = re.search(r"(format|platform|via|mode)[:\s]+(zoom|google meet|microsoft teams|skype|in.?person|virtual|online|phone|telephonic)", body, re.IGNORECASE)
    if platform_match:
        details.append(("Format", platform_match.group(2).strip().title()))

    # Duration
    duration_match = re.search(r"(duration)[:\s]+(\d+\s*(?:hours?|mins?|minutes?))", body, re.IGNORECASE)
    if duration_match:
        details.append(("Duration", duration_match.group(2).strip()))

    return details


def generate_explanation(email: Dict, analysis: Dict) -> Dict:
    """
    Generate a full, structured explanation for the email.
    
    Returns dict with:
    - plain_english: Simple explanation of what the email is about
    - what_they_want: What the sender is asking for
    - key_details: Extracted structured details
    - simplified_body: Body with jargon replaced
    - action_steps: Clear numbered steps to take
    - warning: Any warnings (spam/security)
    """
    body = email.get("body", "")
    subject = email.get("subject", "")
    sender_name = email.get("sender_name", "Unknown")
    category = analysis.get("category", "Miscellaneous")
    priority = analysis.get("priority", "Low")
    urgency_keywords = analysis.get("urgency_keywords", [])

    # Detect subtype
    subtype = detect_subtype(body, subject, category)

    # Get category explanation
    cat_explanations = CATEGORY_EXPLANATIONS.get(category, CATEGORY_EXPLANATIONS["Miscellaneous"])
    plain_english = cat_explanations.get(subtype, cat_explanations.get("default", ""))

    # Simplify the body
    simplified_body = simplify_phrase(body)

    # Extract key details
    key_details = extract_key_details(body, subject)

    # Determine what they want
    what_they_want = _determine_what_they_want(body, subject, category, subtype)

    # Build action steps
    action_steps = _build_action_steps(category, subtype, priority, body, analysis)

    # Build warning if applicable
    warning = ""
    if category == "Spam":
        warning = "⚠️ This email appears to be a SCAM. Do not click links, share personal details, or send money."
    elif "security" in urgency_keywords or "unauthorized" in body.lower():
        warning = "🔐 Security alert detected. Verify this is from your actual service provider before taking action."
    elif analysis.get("urgency_detected") and priority == "High":
        warning = f"⏰ Time-sensitive email requiring prompt action."

    return {
        "plain_english": plain_english,
        "what_they_want": what_they_want,
        "key_details": key_details,
        "simplified_body": simplified_body,
        "action_steps": action_steps,
        "warning": warning,
    }


def _determine_what_they_want(body: str, subject: str, category: str, subtype: str) -> str:
    """Determine in plain terms what the sender wants from you."""
    body_lower = body.lower()

    if category == "Spam":
        return "They want your personal information or money — this is likely a scam."

    if category == "Promotions":
        return "They want you to buy something or visit their website."

    if subtype == "onboarding":
        return "They want you to submit documents and complete registration steps before joining."

    if subtype == "interview":
        return "They want you to confirm your availability for an interview."

    if subtype == "offer":
        return "They want you to accept and sign the internship/job offer."

    if subtype == "assignment":
        return "Your professor wants you to submit your assignment before the deadline."

    if subtype == "registration":
        return "The registrar wants you to enroll in your courses for the upcoming semester."

    if subtype == "payment":
        return "They want you to pay the outstanding amount before the due date."

    if "confirm" in body_lower or "confirmation" in body_lower:
        return "They need confirmation from you — please reply to confirm."

    if "submit" in body_lower:
        return "They want you to submit a document, form, or assignment."

    if "register" in body_lower or "enroll" in body_lower:
        return "They want you to register or enroll for something."

    if "reply" in body_lower or "respond" in body_lower:
        return "They want a reply or response from you."

    if "attend" in body_lower:
        return "They want you to attend a meeting, event, or session."

    return "Please read the email carefully to understand what action (if any) is needed."


def _build_action_steps(category: str, subtype: str, priority: str, body: str, analysis: Dict) -> List[str]:
    """Build numbered action steps based on email type."""
    steps = []

    if category == "Spam":
        return [
            "Do NOT click any links in this email",
            "Do NOT provide any personal information",
            "Do NOT transfer any money",
            "Mark this email as Spam",
            "Delete the email",
        ]

    if category == "Promotions":
        return [
            "Review the offer if you're interested",
            "Compare prices before purchasing",
            "Archive or delete if not interested",
            "Use the unsubscribe link to stop future emails",
        ]

    if subtype == "interview":
        steps = [
            "Read the interview details carefully (date, time, format)",
            "Block the time in your calendar",
            "Reply to confirm your availability",
            "Prepare for the interview topics mentioned",
            "Set a reminder for the day before",
        ]

    elif subtype == "onboarding":
        steps = [
            "Read the full list of required documents",
            "Gather all documents mentioned",
            "Complete the HR portal registration",
            "Sign and return the offer letter",
            "Submit all documents before the deadline",
        ]

    elif subtype == "assignment":
        steps = [
            "Note the assignment deadline",
            "Read the full requirements carefully",
            "Set a reminder to finish before the deadline",
            "Submit on the LMS portal before midnight",
        ]

    elif subtype == "payment":
        steps = [
            "Note the total amount due and the due date",
            "Log in to your banking app or website",
            "Make the payment before the due date",
            "Save the payment confirmation for records",
        ]

    elif subtype == "registration":
        steps = [
            "Log in to the student/registration portal",
            "Browse available courses",
            "Add preferred courses to your cart",
            "Confirm your course selection",
            "Complete registration before the deadline",
        ]

    else:
        if priority == "High":
            steps = [
                "Read this email carefully — it's high priority",
                "Take the required action immediately",
                "Reply if a response is needed",
            ]
        else:
            steps = [
                "Read the email to understand the context",
                "Take action if something is required",
                "File or archive after reading",
            ]

    return steps
