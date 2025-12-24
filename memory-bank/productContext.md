# Product Context

## Problem Statement
Users receive valuable data (e.g., invoices, reports) via PDF attachments in Gmail. Manually opening, reading, and entering this data into a system for analysis is time-consuming and prone to error.

## Solution Strategy
Automate the ingestion pipeline using an event-driven architecture.
1.  **Trigger**: Listen for new emails in real-time.
2.  **Extract**: Parse PDF contents programmatically.
3.  **Visualize**: Present the data in an always-up-to-date dashboard.

## Success Metrics
-   **Latency**: Data appears on the dashboard shortly after email receipt.
-   **Cost**: Monthly infrastructure cost should be near zero for low-to-moderate volume (personal/SMB use).
-   **Reliability**: System handles extraction failures gracefully (logging them/flagging for review).
