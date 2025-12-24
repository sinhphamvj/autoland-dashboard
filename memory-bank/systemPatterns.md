# System Patterns

## Architecture
```mermaid
graph LR
    A[Gmail] -->|Push Notification| B(Cloud Pub/Sub)
    B -->|Trigger| C{Cloud Function (Gen 2)}
    C -->|Fetch & Parse| D[PDF Extraction Logic]
    D -->|Write Data| E[(Firestore)]
    E -->|Read Data| F[Looker Studio]
```

## Key Technical Decisions
1.  **Ingestion: Gmail API Push Notifications (Pub/Sub)**
    -   *Why*: More efficient than polling (crontab). Real-time.
2.  **Compute: Cloud Functions Gen 2**
    -   *Why*: Serverless, scales to zero, generous free tier (2M invocations/month).
3.  **Storage: Firestore (Native Mode)**
    -   *Why*: Schema-less flexibility for varying PDF structures. Real-time updates. Free tier covers typical dashboard usage.
4.  **Visualization: Looker Studio (Data Studio)**
    -   *Why*: Free, native connector to Firestore, drag-and-drop interface.
5.  **PDF Parsing: `pypdf` (Python Library)**
    -   *Why*: Free/Open source. Good for text-based PDFs. (Fallback: Document AI if OCR is strictly needed, but `pypdf` is chosen for cost optimization).

## Data Schema
**Collection**: `extracted_data`
-   `email_id`: Unique ID of the email.
-   `sender`: Sender email.
-   `subject`: Email subject.
-   `received_at`: Timestamp.
-   `attachment_filename`: Output filename.
-   `raw_text`: Extracted content.
-   `status`: Extraction status (`SUCCESS`, `FAILED`).
