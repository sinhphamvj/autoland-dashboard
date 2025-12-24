import base64
import json
import os
import io
import datetime
from google.cloud import firestore
from google.oauth2 import service_account
from googleapiclient.discovery import build
import google.auth
from pypdf import PdfReader

# Initialize Firestore
db = firestore.Client()

def process_pubsub_message(cloud_event):
    """
    Triggered from a message on a Cloud Pub/Sub topic.
    Args:
        cloud_event: The Cloud Event.
    """
    # 1. Parse Pub/Sub message to get historyId or emailId
    pubsub_message = base64.b64decode(cloud_event.data["message"]["data"]).decode("utf-8")
    message_data = json.loads(pubsub_message)
    
    print(f"Received notification: {message_data}")
    
    email_address = message_data.get('emailAddress')
    history_id = message_data.get('historyId')
    
    # In a real sync scenario, you use historyId to find changes.
    # For simplicity (and cost/statelessness), we might just grab the latest or specific message 
    # if the notification payload included the message ID (usually it doesn't, it just says "something changed").
    # However, standard Gmail Push Notification only gives historyId.
    # To keep this "Simple", we will just query for the MOST RECENT message or use history list.
    
    # Better approach for "Simple" demo: 
    # Fetch list of messages changed since a rough timestamp or just fetch the latest 1 email 
    # to see if it matches criteria (has attachment).
    
    # Let's implement querying the history to find the new message ID.
    
    sync_gmail(email_address, history_id)


def get_gmail_service():
    """Get Gmail API service using default credentials."""
    creds, _ = google.auth.default()
    service = build('gmail', 'v1', credentials=creds)
    return service

def sync_gmail(email_address, history_id):
    service = get_gmail_service()
    
    # Get the latest message (Simplification for the 'Simple' requirement)
    # Correct robust way: users.history.list(startHistoryId=...)
    # But we don't store previous historyId in this stateless simple function easily without DB read.
    # We will assume this triggers on NEW mail and grab the very last message.
    
    # Alternative: List messages query 'is:unread has:attachment'
    results = service.users().messages().list(userId='me', q='has:attachment is:unread', maxResults=1).execute()
    messages = results.get('messages', [])

    if not messages:
        print("No unread messages with attachments found.")
        return

    msg_id = messages[0]['id']
    process_message(service, msg_id)


def process_message(service, msg_id):
    # Check if we already processed this msg_id in Firestore to avoid dupes if PubSub retries
    # (Idempotency)
    # Docs exist? 
    # Not implemented for brevity, but recommended:
    # if db.collection('extracted_data').where('email_id', '==', msg_id).get(): return

    message = service.users().messages().get(userId='me', id=msg_id).execute()
    payload = message.get('payload', {})
    headers = payload.get('headers', [])
    parts = payload.get('parts', [])
    
    subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
    sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
    
    print(f"Processing Email: {subject} from {sender}")

    for part in parts:
        if part.get('filename') and part['filename'].lower().endswith('.pdf'):
            attachment_id = part['body'].get('attachmentId')
            if attachment_id:
                attachment = service.users().messages().attachments().get(
                    userId='me', messageId=msg_id, id=attachment_id).execute()
                
                data = base64.urlsafe_b64decode(attachment['data'].encode('UTF-8'))
                
                # Extract Text
                text_content = extract_text_pypdf(data)
                
                # Save to Firestore
                save_data(msg_id, sender, subject, part['filename'], text_content)
                
    # Mark as read (optional, to avoid re-processing if our logic depends on is:unread)
    # service.users().messages().modify(userId='me', id=msg_id, body={'removeLabelIds': ['UNREAD']}).execute()


def extract_text_pypdf(pdf_bytes):
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""

def save_data(email_id, sender, subject, filename, text):
    doc_id = f"{email_id}_{filename}"
    doc_ref = db.collection('extracted_data').document(doc_id)
    
    data = {
        "email_id": email_id,
        "sender": sender,
        "subject": subject,
        "attachment_filename": filename,
        "raw_text": text[:5000], # Limit size for free tier/readability
        "processed_at": firestore.SERVER_TIMESTAMP,
        "status": "SUCCESS"
    }
    
    doc_ref.set(data)
    print(f"Saved document {doc_id} to Firestore.")

