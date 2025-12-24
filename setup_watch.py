from googleapiclient.discovery import build
import google.auth

def setup_gmail_watch(project_id, topic_name):
    """
    Sets up Gmail push notifications to the specified Cloud Pub/Sub topic.
    """
    creds, _ = google.auth.default()
    service = build('gmail', 'v1', credentials=creds)

    topic_path = f"projects/{project_id}/topics/{topic_name}"
    
    request_body = {
        'labelIds': ['INBOX'],
        'topicName': topic_path
    }
    
    print(f"Setting up watch on {topic_path}...")
    try:
        response = service.users().watch(userId='me', body=request_body).execute()
        print("Watch setup successful!")
        print(f"Response: {response}")
        print(f"Expiration: {response.get('expiration')}") 
        # Note: Watch requests expire after 7 days and need re-registering.
        # Use Cloud Scheduler to run this script weekly.
    except Exception as e:
        print(f"Error setting up watch: {e}")

if __name__ == "__main__":
    # REPLACE THESE WITH YOUR VALUES
    PROJECT_ID = "YOUR_PROJECT_ID" 
    TOPIC_NAME = "gmail-push-topic"
    
    setup_gmail_watch(PROJECT_ID, TOPIC_NAME)
