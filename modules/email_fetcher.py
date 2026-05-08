"""
Email Fetcher Module - Connects to Gmail via IMAP and fetches emails.
Handles multipart, MIME decoding, UTF-8, and malformed emails gracefully.
"""

import imaplib
import email
from email.header import decode_header
from email.utils import parseaddr, parsedate_to_datetime
from bs4 import BeautifulSoup
import re
import datetime
from typing import List, Dict, Optional


def decode_mime_words(s: str) -> str:
    """Decode MIME-encoded words (e.g., =?UTF-8?B?...?=) into plain text."""
    if not s:
        return ""
    decoded_parts = decode_header(s)
    result = []
    for part, charset in decoded_parts:
        if isinstance(part, bytes):
            try:
                charset = charset or "utf-8"
                result.append(part.decode(charset, errors="replace"))
            except (LookupError, UnicodeDecodeError):
                result.append(part.decode("utf-8", errors="replace"))
        else:
            result.append(str(part))
    return "".join(result)


def extract_text_from_html(html_content: str) -> str:
    """Extract clean text from HTML email body."""
    try:
        soup = BeautifulSoup(html_content, "lxml")
        # Remove script and style elements
        for element in soup(["script", "style", "head", "title", "meta", "[document]"]):
            element.decompose()
        text = soup.get_text(separator="\n")
        # Clean up whitespace
        lines = [line.strip() for line in text.splitlines()]
        lines = [line for line in lines if line]
        return "\n".join(lines)
    except Exception:
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            return soup.get_text(separator="\n")
        except Exception:
            # Last resort: strip HTML tags with regex
            return re.sub(r"<[^>]+>", " ", html_content)


def decode_payload(part) -> Optional[str]:
    """Safely decode an email part payload to string."""
    try:
        payload = part.get_payload(decode=True)
        if payload is None:
            return None
        charset = part.get_content_charset() or "utf-8"
        try:
            return payload.decode(charset, errors="replace")
        except (LookupError, UnicodeDecodeError):
            return payload.decode("utf-8", errors="replace")
    except Exception:
        return None


def extract_body(msg) -> str:
    """Extract body text from email message, handling multipart."""
    plain_text = ""
    html_text = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))

            # Skip attachments
            if "attachment" in content_disposition:
                continue

            if content_type == "text/plain" and not plain_text:
                decoded = decode_payload(part)
                if decoded:
                    plain_text = decoded

            elif content_type == "text/html" and not html_text:
                decoded = decode_payload(part)
                if decoded:
                    html_text = decoded
    else:
        content_type = msg.get_content_type()
        decoded = decode_payload(msg)
        if decoded:
            if content_type == "text/html":
                html_text = decoded
            else:
                plain_text = decoded

    if plain_text:
        return plain_text
    elif html_text:
        return extract_text_from_html(html_text)
    return ""


def parse_timestamp(msg) -> str:
    """Parse email timestamp to readable string."""
    date_str = msg.get("Date", "")
    if not date_str:
        return str(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    try:
        dt = parsedate_to_datetime(date_str)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return date_str


def fetch_emails(gmail_address: str, app_password: str, num_emails: int = 20) -> List[Dict]:
    """
    Fetch emails from Gmail via IMAP.
    
    Args:
        gmail_address: Gmail address
        app_password: Gmail app password (not regular password)
        num_emails: Number of emails to fetch (most recent first)
    
    Returns:
        List of email dicts with id, subject, sender_name, sender_email, timestamp, body
    
    Raises:
        ConnectionError: If IMAP connection fails
        ValueError: If credentials are invalid
    """
    emails = []

    try:
        # Connect to Gmail IMAP
        mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    except Exception as e:
        raise ConnectionError(f"Could not connect to Gmail IMAP server: {str(e)}")

    try:
        mail.login(gmail_address, app_password)
    except imaplib.IMAP4.error as e:
        raise ValueError(f"Gmail login failed. Please check your credentials and ensure you're using an App Password: {str(e)}")

    try:
        mail.select("INBOX")

        # Search for all emails, get IDs
        status, messages = mail.search(None, "ALL")
        if status != "OK":
            return []

        email_ids = messages[0].split()
        if not email_ids:
            return []

        # Fetch most recent N emails
        email_ids = email_ids[-num_emails:]
        email_ids = list(reversed(email_ids))  # Most recent first

        for idx, eid in enumerate(email_ids):
            try:
                status, msg_data = mail.fetch(eid, "(RFC822)")
                if status != "OK":
                    continue

                for response_part in msg_data:
                    if not isinstance(response_part, tuple):
                        continue

                    raw_email = response_part[1]
                    if not raw_email:
                        continue

                    msg = email.message_from_bytes(raw_email)

                    # Extract subject
                    subject = decode_mime_words(msg.get("Subject", "(No Subject)"))

                    # Extract sender
                    from_header = msg.get("From", "")
                    sender_name_raw, sender_email_raw = parseaddr(from_header)
                    sender_name = decode_mime_words(sender_name_raw) if sender_name_raw else sender_email_raw
                    sender_email = sender_email_raw.lower().strip()

                    # Extract timestamp
                    timestamp = parse_timestamp(msg)

                    # Extract body
                    body = extract_body(msg)
                    body = body.strip() if body else "(No body content)"

                    email_obj = {
                        "id": f"email_{idx:04d}_{eid.decode('utf-8', errors='replace')}",
                        "subject": subject or "(No Subject)",
                        "sender_name": sender_name or "Unknown",
                        "sender_email": sender_email or "unknown@unknown.com",
                        "timestamp": timestamp,
                        "body": body,
                    }
                    emails.append(email_obj)
                    break  # Only process first valid response part

            except Exception:
                # Skip malformed emails silently
                continue

    except Exception as e:
        raise RuntimeError(f"Error while fetching emails: {str(e)}")
    finally:
        try:
            mail.logout()
        except Exception:
            pass

    return emails
