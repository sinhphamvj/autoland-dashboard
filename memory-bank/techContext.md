# Tech Context

## Technology Stack
-   **Language**: Python 3.10+
-   **Cloud Provider**: Google Cloud Platform (GCP)
-   **Infrastructure**:
    -   Cloud Pub/Sub
    -   Cloud Functions (2nd Gen)
    -   Firestore
-   **Libraries**:
    -   `functions-framework`: For Cloud Events.
    -   `google-cloud-firestore`: Database interaction.
    -   `google-api-python-client`: Gmail API interaction.
    -   `pypdf`: PDF text extraction.

## Development Environment
-   **Local**: `gcloud` CLI installed and authenticated.
-   **Auth**: Application Default Credentials (ADC) or Service Account keys.

## Deployment
-   **Method**: `gcloud functions deploy`
-   **Configuration**: Environment variables via `env.yaml` (if needed) or direct CLI flags.
-   **Initialization**: Requires a one-time script execution to call `users().watch()` on the Gmail API to bind the inbox to the Pub/Sub topic.
