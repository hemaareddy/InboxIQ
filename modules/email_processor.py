"""
Email Processor Module - Cleans, normalizes, and structures raw email data.
Removes HTML, normalizes whitespace, removes signatures, truncates long emails.
"""

import re
from typing import Dict, List
from bs4 import BeautifulSoup


# Common email signature indicators
SIGNATURE_PATTERNS = [
    r"^--\s*$",
    r"^regards,?\s*$",
    r"^best regards,?\s*$",
    r"^sincerely,?\s*$",
    r"^thanks,?\s*$",
    r"^thank you,?\s*$",
    r"^warm regards,?\s*$",
    r"^cheers,?\s*$",
    r"^yours (truly|sincerely|faithfully),?\s*$",
    r"^sent from my (iphone|android|samsung|mobile)\s*$",
    r"get outlook for (ios|android)",
]

MAX_BODY_LENGTH = 3000  # chars, after this we truncate


def clean_html(text: str) -> str:
    """Remove any residual HTML tags from text."""
    if not text:
        return ""
    # Check if it looks like HTML
    if re.search(r"<[a-zA-Z][^>]*>", text):
        try:
            soup = BeautifulSoup(text, "lxml")
            for tag in soup(["script", "style"]):
                tag.decompose()
            text = soup.get_text(separator="\n")
        except Exception:
            text = re.sub(r"<[^>]+>", " ", text)
    return text


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace: collapse multiple blank lines, strip lines."""
    if not text:
        return ""
    lines = text.splitlines()
    lines = [line.strip() for line in lines]
    # Collapse 3+ consecutive blank lines into 2
    cleaned = []
    blank_count = 0
    for line in lines:
        if line == "":
            blank_count += 1
            if blank_count <= 2:
                cleaned.append(line)
        else:
            blank_count = 0
            cleaned.append(line)
    return "\n".join(cleaned).strip()


def remove_email_signature(text: str) -> str:
    """
    Try to detect and remove email signatures from the bottom of emails.
    Looks for common signature markers.
    """
    lines = text.splitlines()
    signature_start = None

    for i, line in enumerate(lines):
        stripped = line.strip().lower()
        for pattern in SIGNATURE_PATTERNS:
            if re.match(pattern, stripped, re.IGNORECASE):
                # Only cut signature if it's in the last 30% of the email
                if i > len(lines) * 0.6:
                    signature_start = i
                    break
        if signature_start is not None:
            break

    if signature_start is not None:
        lines = lines[:signature_start]

    return "\n".join(lines).strip()


def remove_quoted_text(text: str) -> str:
    """Remove quoted reply text (lines starting with '>') from email body."""
    lines = text.splitlines()
    cleaned = []
    in_quote_block = False

    for line in lines:
        stripped = line.strip()
        # Check for quoted line markers
        if stripped.startswith(">"):
            in_quote_block = True
            continue
        # Check for common "On ... wrote:" patterns that precede quotes
        if re.match(r"^on .{5,80} wrote:$", stripped, re.IGNORECASE):
            in_quote_block = True
            continue
        if re.match(r"^-+\s*original message\s*-+$", stripped, re.IGNORECASE):
            in_quote_block = True
            continue
        if re.match(r"^from:\s+", stripped, re.IGNORECASE) and in_quote_block:
            continue

        in_quote_block = False
        cleaned.append(line)

    return "\n".join(cleaned).strip()


def decode_html_entities(text: str) -> str:
    """Decode common HTML entities that may remain in text."""
    entities = {
        "&amp;": "&",
        "&lt;": "<",
        "&gt;": ">",
        "&quot;": '"',
        "&apos;": "'",
        "&nbsp;": " ",
        "&#39;": "'",
        "&#34;": '"',
        "&ldquo;": '"',
        "&rdquo;": '"',
        "&lsquo;": "'",
        "&rsquo;": "'",
        "&mdash;": "—",
        "&ndash;": "–",
        "&hellip;": "...",
    }
    for entity, char in entities.items():
        text = text.replace(entity, char)
    # Handle numeric entities
    text = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), text)
    return text


def truncate_body(text: str, max_length: int = MAX_BODY_LENGTH) -> str:
    """Truncate extremely long email bodies, preserving whole lines."""
    if len(text) <= max_length:
        return text
    truncated = text[:max_length]
    # Find last newline to avoid cutting mid-sentence
    last_newline = truncated.rfind("\n")
    if last_newline > max_length * 0.8:
        truncated = truncated[:last_newline]
    return truncated + "\n\n[... Email truncated for display ...]"


def process_email(raw_email: Dict) -> Dict:
    """
    Process a single raw email dict into a clean, structured email object.
    
    Args:
        raw_email: Dict with id, subject, sender_name, sender_email, timestamp, body
    
    Returns:
        Cleaned and structured email dict
    """
    body = raw_email.get("body", "")

    # Step 1: Clean HTML residue
    body = clean_html(body)

    # Step 2: Decode HTML entities
    body = decode_html_entities(body)

    # Step 3: Remove quoted reply text
    body = remove_quoted_text(body)

    # Step 4: Normalize whitespace
    body = normalize_whitespace(body)

    # Step 5: Remove email signature
    body = remove_email_signature(body)

    # Step 6: Final whitespace normalization
    body = normalize_whitespace(body)

    # Step 7: Truncate if too long
    body = truncate_body(body)

    # Clean subject too
    subject = raw_email.get("subject", "(No Subject)").strip()
    subject = decode_html_entities(subject)
    subject = re.sub(r"\s+", " ", subject)

    return {
        "id": raw_email.get("id", ""),
        "subject": subject,
        "sender_name": raw_email.get("sender_name", "Unknown").strip(),
        "sender_email": raw_email.get("sender_email", "unknown@unknown.com").strip().lower(),
        "timestamp": raw_email.get("timestamp", ""),
        "body": body if body else "(Email body could not be extracted)",
    }


def process_emails(raw_emails: List[Dict]) -> List[Dict]:
    """
    Process a list of raw email dicts.
    
    Args:
        raw_emails: List of raw email dicts
    
    Returns:
        List of cleaned, structured email dicts
    """
    processed = []
    for raw_email in raw_emails:
        try:
            processed_email = process_email(raw_email)
            processed.append(processed_email)
        except Exception:
            # If processing fails, use a minimally cleaned version
            processed.append({
                "id": raw_email.get("id", "unknown"),
                "subject": raw_email.get("subject", "(No Subject)"),
                "sender_name": raw_email.get("sender_name", "Unknown"),
                "sender_email": raw_email.get("sender_email", "unknown@unknown.com"),
                "timestamp": raw_email.get("timestamp", ""),
                "body": str(raw_email.get("body", ""))[:1000],
            })
    return processed
