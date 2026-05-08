"""
Local Intelligence Engine - The core "AI" of InboxIQ.
Uses rule-based NLP, keyword analysis, regex, scoring, and heuristics
to categorize, prioritize, summarize, and analyze emails without any API.
"""

import re
from typing import Dict, List, Tuple
from datetime import datetime
import collections


# ─────────────────────────────────────────────
# KEYWORD DATABASES
# ─────────────────────────────────────────────

URGENCY_KEYWORDS = {
    "critical": [
        "urgent", "urgently", "immediately", "asap", "as soon as possible",
        "right away", "without delay", "critical", "emergency",
    ],
    "deadline": [
        "deadline", "due date", "due by", "expires", "expiring", "expiration",
        "last date", "final date", "submit before", "respond by", "reply by",
        "respond before", "by end of", "by tomorrow", "by tonight", "by midnight",
        "by end of day", "eod", "end of day", "last chance", "final reminder",
        "final notice", "final warning", "closing soon",
    ],
    "action_required": [
        "action required", "action needed", "immediate action", "please confirm",
        "confirm your", "please respond", "your response is required",
        "please reply", "reply required", "response required", "please submit",
        "must submit", "you must", "required to", "need to complete",
        "please complete", "complete your", "please provide",
        "verify your", "please verify",
    ],
    "interview": [
        "interview", "interview invitation", "interview scheduled", "interview slot",
        "technical interview", "hr interview", "coding round", "assessment",
        "coding test", "take-home", "technical round", "telephonic interview",
        "video interview", "zoom interview", "google meet interview",
    ],
    "payment": [
        "payment due", "payment required", "payment pending", "amount due",
        "overdue", "past due", "late payment", "penalty", "late fee",
        "outstanding balance", "minimum payment", "pay now", "pay immediately",
        "credit card bill", "statement due", "invoice due", "emi due",
    ],
    "security": [
        "security alert", "suspicious activity", "unauthorized access",
        "account compromised", "verify your account", "account locked",
        "password reset", "unusual sign-in", "login attempt",
        "two-factor", "2fa", "verification code",
    ],
}

CATEGORY_KEYWORDS = {
    "Internship": {
        "strong": [
            "internship", "intern", "onboarding", "joining date", "offer letter",
            "stipend", "internship offer", "summer internship", "winter internship",
            "intern position", "trainee", "apprentice", "industrial training",
        ],
        "weak": [
            "experience", "role", "joining", "mentor", "project", "placement",
            "fresher", "entry level", "campus", "hiring",
        ],
    },
    "College": {
        "strong": [
            "assignment", "homework", "exam", "examination", "professor",
            "faculty", "department", "course registration", "semester",
            "gpa", "grades", "transcript", "lecture", "lab report",
            "university", "college", "campus", "thesis", "dissertation",
            "academic", "student", "enrollment", "registrar", "syllabus",
            "curriculum", "class schedule", "midterm", "final exam", "quiz",
        ],
        "weak": [
            "submission", "project report", "study", "learning", "education",
            "school", "institute", "attendance", "leave", "holiday",
        ],
    },
    "Office": {
        "strong": [
            "meeting", "conference call", "standup", "sprint", "project deadline",
            "client", "manager", "team lead", "colleague", "hr department",
            "performance review", "appraisal", "office", "work from home",
            "wfh", "remote work", "onsite", "quarterly review", "annual leave",
            "sick leave", "employee", "resignation", "job offer", "promotion",
            "salary", "payslip",
        ],
        "weak": [
            "work", "task", "deliverable", "report", "presentation", "team",
            "schedule", "agenda", "minutes", "follow up", "feedback",
        ],
    },
    "Finance": {
        "strong": [
            "payment", "invoice", "bill", "statement", "transaction",
            "bank", "credit card", "debit card", "account number", "ifsc",
            "emi", "loan", "interest", "tax", "gst", "income tax",
            "mutual fund", "investment", "dividend", "refund", "reimbursement",
            "wallet", "upi", "neft", "rtgs", "cheque", "balance",
            "amount due", "outstanding", "premium", "insurance claim",
        ],
        "weak": [
            "money", "pay", "funds", "financial", "charges", "fees",
            "cost", "price", "rate", "earning", "salary",
        ],
    },
    "Promotions": {
        "strong": [
            "sale", "discount", "offer", "coupon", "promo code", "deal",
            "% off", "percent off", "limited time", "flash sale", "clearance",
            "buy now", "shop now", "exclusive offer", "special offer",
            "save up to", "savings", "cashback", "rewards points",
            "newsletter", "weekly digest", "unsubscribe", "opt out",
            "marketing", "advertisement", "sponsored",
        ],
        "weak": [
            "new arrival", "just launched", "trending", "popular", "bestseller",
            "free shipping", "order now", "click here", "view more",
        ],
    },
    "Spam": {
        "strong": [
            "guaranteed profit", "you have won", "lottery", "claim your prize",
            "wire transfer", "nigerian prince", "make money fast",
            "work from home earn", "free iphone", "you are selected",
            "crypto guaranteed", "investment returns", "double your money",
            "risk free", "multilevel", "mlm", "pyramid", "get rich",
            "millions waiting", "click to claim", "unclaimed funds",
            "inheritance", "atm card", "beneficiary",
        ],
        "weak": [
            "earn money", "passive income", "financial freedom", "opportunity",
            "exclusive access", "congratulations", "lucky winner",
        ],
    },
    "Personal": {
        "strong": [
            "birthday", "anniversary", "family", "friend", "wedding", "party",
            "vacation", "holiday", "christmas", "new year", "diwali", "eid",
            "mom", "dad", "sister", "brother", "cousin", "reunion",
        ],
        "weak": [
            "hey", "hi there", "hope you are", "how are you", "catch up",
            "dinner", "lunch", "meet up", "get together", "personal",
        ],
    },
}

SPAM_PHRASES = [
    r"you\s+have\s+(won|been\s+selected|been\s+chosen)",
    r"(claim|collect)\s+your\s+(prize|reward|gift|money)",
    r"(guaranteed|risk.?free)\s+(profit|return|income|earning)",
    r"make\s+\$?\d+\s+(daily|weekly|monthly)\s+guaranteed",
    r"(nigerian|foreign)\s+(prince|official|minister)",
    r"wire\s+transfer",
    r"your\s+(atm|debit)\s+card\s+(is\s+ready|has\s+been\s+approved)",
    r"(unclaimed|frozen)\s+funds",
    r"(click\s+here|visit\s+now)\s+to\s+(claim|collect|get)",
    r"\d{3,}\s*%\s+(profit|return|gain)",
]

PROMOTION_PHRASES = [
    r"\d+\s*%\s+off",
    r"(up\s+to|save)\s+\d+\s*%",
    r"(free\s+shipping|free\s+delivery)",
    r"(promo|coupon|discount)\s+code",
    r"(flash|mega|end\s+of\s+season)\s+sale",
    r"(limited\s+time|today\s+only|expires?\s+in)",
    r"(shop|buy|order)\s+now",
    r"unsubscribe",
]

DATE_PATTERNS = [
    r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2},?\s*\d{4}\b",
    r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
    r"\b(jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)\.?\s+\d{1,2},?\s*\d{4}\b",
    r"\b\d{4}-\d{2}-\d{2}\b",
    r"\b(tomorrow|tonight|today|this\s+(week|month|friday|monday|tuesday|wednesday|thursday|saturday|sunday))\b",
    r"\bby\s+(end\s+of\s+)?(day|week|month)\b",
    r"\bin\s+\d+\s+(hours?|days?|weeks?)\b",
]

MONEY_PATTERNS = [
    r"\$[\d,]+(?:\.\d{2})?",
    r"₹[\d,]+(?:\.\d{2})?",
    r"£[\d,]+(?:\.\d{2})?",
    r"€[\d,]+(?:\.\d{2})?",
    r"\d+(?:,\d{3})*(?:\.\d{2})?\s*(usd|inr|gbp|eur|dollars?|rupees?|pounds?)",
]


# ─────────────────────────────────────────────
# SCORING ENGINE
# ─────────────────────────────────────────────

def compute_urgency_score(text: str, subject: str) -> Tuple[int, List[str]]:
    """
    Compute urgency score based on keywords and patterns.
    
    Returns:
        (score, list_of_detected_keywords)
    """
    score = 0
    detected = []
    combined = (subject + " " + text).lower()

    for category, keywords in URGENCY_KEYWORDS.items():
        for kw in keywords:
            if kw in combined:
                detected.append(kw)
                if category == "critical":
                    score += 4
                elif category == "deadline":
                    score += 3
                elif category == "action_required":
                    score += 3
                elif category == "interview":
                    score += 5
                elif category == "payment":
                    score += 3
                elif category == "security":
                    score += 4

    # Bonus: urgency words in SUBJECT line carry more weight
    subject_lower = subject.lower()
    for kw in ["urgent", "asap", "deadline", "interview", "action required", "final reminder"]:
        if kw in subject_lower:
            score += 2

    # Exclamation marks suggest urgency (common in spam too, so capped)
    exclamation_count = min(combined.count("!"), 3)
    score += exclamation_count

    # All-caps words (screaming urgency)
    caps_words = re.findall(r"\b[A-Z]{4,}\b", subject + " " + text)
    score += min(len(caps_words), 3)

    return score, list(set(detected))


def score_category(text: str, subject: str, sender_email: str) -> Dict[str, int]:
    """Score each category for the given email content."""
    scores = {cat: 0 for cat in CATEGORY_KEYWORDS}
    scores["Miscellaneous"] = 0
    combined = (subject + " " + text + " " + sender_email).lower()

    for category, keyword_sets in CATEGORY_KEYWORDS.items():
        for kw in keyword_sets.get("strong", []):
            if kw in combined:
                scores[category] += 3
        for kw in keyword_sets.get("weak", []):
            if kw in combined:
                scores[category] += 1

    # Regex-based spam detection
    for pattern in SPAM_PHRASES:
        if re.search(pattern, combined, re.IGNORECASE):
            scores["Spam"] += 5

    # Regex-based promo detection
    for pattern in PROMOTION_PHRASES:
        if re.search(pattern, combined, re.IGNORECASE):
            scores["Promotions"] += 3

    # Domain-based heuristics
    domain = sender_email.split("@")[-1] if "@" in sender_email else ""
    if domain in ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com"]:
        scores["Personal"] += 1
    if any(edu in domain for edu in [".edu", "university", "college", "school", ".ac."]):
        scores["College"] += 3
    if any(bank in domain for bank in ["bank", "finance", "credit", "pay", "wallet", "insurance"]):
        scores["Finance"] += 3

    # Known spam TLDs
    if any(domain.endswith(tld) for tld in [".xyz", ".tk", ".ml", ".ga", ".cf"]):
        scores["Spam"] += 4

    return scores


def detect_dates(text: str) -> List[str]:
    """Detect date mentions in email text."""
    found = []
    for pattern in DATE_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if not matches:
            continue
        for m in matches:
            if isinstance(m, tuple):
                found.append(" ".join(m).strip())
            else:
                found.append(str(m).strip())
    return list(set(f for f in found if f))


def detect_money_amounts(text: str) -> List[str]:
    """Detect monetary amounts in email text."""
    found = []
    for pattern in MONEY_PATTERNS:
        found.extend(re.findall(pattern, text, re.IGNORECASE))
    return list(set(str(f) for f in found if f))


# ─────────────────────────────────────────────
# SUMMARY GENERATION
# ─────────────────────────────────────────────

def score_sentence_importance(sentence: str, subject: str, urgency_keywords: List[str]) -> float:
    """Score a sentence for summary importance."""
    score = 0.0
    s_lower = sentence.lower()
    sub_lower = subject.lower()

    # Sentences with urgency keywords score high
    for kw in urgency_keywords:
        if kw in s_lower:
            score += 2.0

    # Sentences with dates
    for pattern in DATE_PATTERNS:
        if re.search(pattern, sentence, re.IGNORECASE):
            score += 2.5
            break

    # Sentences with money amounts
    for pattern in MONEY_PATTERNS:
        if re.search(pattern, sentence, re.IGNORECASE):
            score += 2.0
            break

    # Sentences with action verbs
    action_verbs = ["please", "must", "required", "need to", "submit", "confirm", "complete",
                    "verify", "click", "reply", "respond", "schedule", "attend", "download",
                    "upload", "pay", "register", "sign", "approve"]
    for verb in action_verbs:
        if verb in s_lower:
            score += 1.0

    # Sentence overlaps with subject
    for word in sub_lower.split():
        if len(word) > 3 and word in s_lower:
            score += 0.5

    # Prefer sentences of moderate length
    word_count = len(sentence.split())
    if 8 <= word_count <= 30:
        score += 1.0
    elif word_count < 4:
        score -= 1.0

    # Penalize generic openers
    generic_starters = ["dear", "hi", "hello", "greetings", "hope this", "i hope", "this is"]
    for g in generic_starters:
        if s_lower.startswith(g):
            score -= 0.5

    return score


def generate_summary(email: Dict, category: str, urgency_keywords: List[str]) -> str:
    """
    Generate an intelligent, specific summary of the email.
    Uses sentence ranking and key information extraction.
    """
    body = email.get("body", "")
    subject = email.get("subject", "")
    sender_name = email.get("sender_name", "")

    if not body:
        return f"Email from {sender_name} regarding: {subject}"

    # Split into sentences
    sentences = re.split(r"(?<=[.!?])\s+|\n+", body)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 15]

    if not sentences:
        return f"Email from {sender_name} about {subject}."

    # Score sentences
    scored = []
    for sent in sentences[:40]:  # Only evaluate first 40 sentences
        score = score_sentence_importance(sent, subject, urgency_keywords)
        scored.append((score, sent))

    scored.sort(key=lambda x: x[0], reverse=True)

    # Pick top 2 sentences for summary
    top_sentences = [s for _, s in scored[:2] if s]

    # Detect specific information
    dates = detect_dates(body)
    amounts = detect_money_amounts(body)

    # Build contextual summary
    summary_parts = []

    if category == "Internship":
        if "onboarding" in body.lower() or "joining" in body.lower():
            summary_parts.append(f"Onboarding email from {sender_name}")
        elif "interview" in body.lower():
            summary_parts.append(f"Interview invitation from {sender_name}")
        else:
            summary_parts.append(f"Internship-related email from {sender_name}")

    elif category == "Finance":
        if amounts:
            summary_parts.append(f"Financial email involving {amounts[0]}")
        else:
            summary_parts.append(f"Financial email from {sender_name}")

    elif category == "College":
        if "assignment" in subject.lower() or "assignment" in body.lower():
            summary_parts.append(f"Assignment notice from {sender_name}")
        elif "exam" in body.lower():
            summary_parts.append(f"Exam-related notice from {sender_name}")
        else:
            summary_parts.append(f"Academic notice from {sender_name}")

    # Add date context if found
    if dates:
        summary_parts.append(f"Date mentioned: {dates[0]}")

    # Add top sentence if it adds value
    if top_sentences:
        best = top_sentences[0]
        if len(best) < 150:
            summary_parts.append(best)

    if summary_parts:
        return ". ".join(summary_parts[:2]) + "."
    
    # Fallback: use first meaningful sentence
    return top_sentences[0] if top_sentences else f"Email from {sender_name} regarding: {subject}"


# ─────────────────────────────────────────────
# MAIN ANALYSIS FUNCTION
# ─────────────────────────────────────────────

def analyze_email(email: Dict) -> Dict:
    """
    Analyze a single processed email and return full analysis.
    
    Args:
        email: Processed email dict with id, subject, sender_name, sender_email, timestamp, body
    
    Returns:
        Analysis dict with category, priority, summary, reason, suggested_action,
        urgency_detected, urgency_keywords
    """
    subject = email.get("subject", "")
    body = email.get("body", "")
    sender_email = email.get("sender_email", "")
    sender_name = email.get("sender_name", "")

    # Step 1: Compute urgency
    urgency_score, urgency_keywords = compute_urgency_score(body, subject)
    urgency_detected = urgency_score >= 5

    # Step 2: Categorize
    category_scores = score_category(body, subject, sender_email)

    # Spam / Promo takes priority if clearly detected
    if category_scores.get("Spam", 0) >= 8:
        category = "Spam"
    elif category_scores.get("Promotions", 0) >= 6:
        category = "Promotions"
    else:
        # Pick highest scoring category (excluding Miscellaneous)
        relevant = {k: v for k, v in category_scores.items() if k != "Miscellaneous"}
        top_cat = max(relevant, key=lambda k: relevant[k])
        category = top_cat if relevant[top_cat] >= 2 else "Miscellaneous"

    # Step 3: Determine priority
    if category in ["Spam", "Promotions"]:
        priority = "Low"
    elif urgency_score >= 8:
        priority = "High"
    elif urgency_score >= 4:
        priority = "Medium"
    else:
        priority = "Low"

    # Override priority for interviews regardless of score
    interview_words = ["interview", "coding round", "technical interview", "assessment test"]
    if any(w in subject.lower() or w in body.lower() for w in interview_words):
        priority = "High"
        if "Interview" not in urgency_keywords:
            urgency_keywords.append("interview")
        urgency_detected = True

    # Step 4: Generate summary
    summary = generate_summary(email, category, urgency_keywords)

    # Step 5: Build reason string
    reason_parts = []
    if urgency_keywords:
        reason_parts.append(f"Urgency indicators: {', '.join(urgency_keywords[:4])}")
    if category == "Spam":
        reason_parts.append("Multiple spam indicators detected")
    elif category == "Promotions":
        reason_parts.append("Promotional/marketing content detected")
    else:
        top_score = max(category_scores.items(), key=lambda x: x[1])
        if top_score[1] > 0:
            reason_parts.append(f"Classified as {category} based on content keywords")

    dates = detect_dates(body + " " + subject)
    if dates:
        reason_parts.append(f"Deadline/date detected: {dates[0]}")

    reason = ". ".join(reason_parts) if reason_parts else f"Classified as {category} based on content analysis"

    # Step 6: Suggest action
    suggested_action = _suggest_action(category, priority, subject, body, urgency_keywords)

    return {
        "category": category,
        "priority": priority,
        "summary": summary,
        "reason": reason,
        "suggested_action": suggested_action,
        "urgency_detected": urgency_detected,
        "urgency_keywords": urgency_keywords,
        "urgency_score": urgency_score,
        "detected_dates": dates,
        "detected_amounts": detect_money_amounts(body),
    }


def _suggest_action(category: str, priority: str, subject: str, body: str, urgency_keywords: List[str]) -> str:
    """Generate a contextual suggested action for the email."""
    body_lower = body.lower()
    subject_lower = subject.lower()

    if category == "Spam":
        return "Mark as spam and delete. Do not click any links."

    if category == "Promotions":
        return "Archive or unsubscribe if not interested."

    if "interview" in urgency_keywords or "interview" in subject_lower:
        if "confirm" in body_lower or "confirmation" in body_lower:
            return "Reply to confirm your interview slot immediately."
        return "Review interview details and prepare accordingly."

    if "payment" in urgency_keywords or "payment due" in body_lower:
        return "Review the payment amount and due date. Pay promptly to avoid penalty."

    if "assignment" in body_lower or "homework" in body_lower:
        return "Check the deadline and start working on the assignment."

    if "onboarding" in body_lower or "joining" in body_lower:
        return "Collect the required documents and submit them before the deadline."

    if "register" in body_lower or "registration" in body_lower or "enroll" in body_lower:
        return "Complete registration before the deadline to secure your spot."

    if "security" in urgency_keywords or "unauthorized" in body_lower:
        return "Review this security alert carefully and change your password if needed."

    if priority == "High":
        return "Reply or take action promptly — this is high priority."

    if priority == "Medium":
        return "Review and respond within the next 24-48 hours."

    return "Read and file for reference."


def analyze_emails(emails: List[Dict]) -> List[Dict]:
    """
    Analyze a list of processed emails.
    
    Returns:
        List of (email, analysis) combined dicts
    """
    results = []
    for email in emails:
        try:
            analysis = analyze_email(email)
            combined = {**email, **analysis}
            results.append(combined)
        except Exception as e:
            # Fallback analysis
            results.append({
                **email,
                "category": "Miscellaneous",
                "priority": "Low",
                "summary": f"Email from {email.get('sender_name', 'Unknown')}",
                "reason": "Could not analyze this email",
                "suggested_action": "Review manually",
                "urgency_detected": False,
                "urgency_keywords": [],
                "urgency_score": 0,
                "detected_dates": [],
                "detected_amounts": [],
            })
    return results


def get_analytics(analyzed_emails: List[Dict]) -> Dict:
    """Compute analytics summary from analyzed emails."""
    total = len(analyzed_emails)
    if total == 0:
        return {
            "total": 0, "urgent": 0, "high": 0, "medium": 0, "low": 0,
            "categories": {}, "priorities": {},
        }

    categories = collections.Counter(e.get("category", "Miscellaneous") for e in analyzed_emails)
    priorities = collections.Counter(e.get("priority", "Low") for e in analyzed_emails)
    urgent = sum(1 for e in analyzed_emails if e.get("urgency_detected", False))

    return {
        "total": total,
        "urgent": urgent,
        "high": priorities.get("High", 0),
        "medium": priorities.get("Medium", 0),
        "low": priorities.get("Low", 0),
        "categories": dict(categories),
        "priorities": dict(priorities),
    }
