# Gemini Multimodal Insights

This project performs sentiment analysis on customer reviews and audio files using Google Cloud's Gemini models and BigQuery. It has been refactored to follow SOLID principles.

## Structure

- `src/main.py`: Entry point of the application.
- `src/config.py`: Configuration settings.
- `src/interfaces.py`: Abstract base classes for services.
- `src/bigquery_service.py`: Handles BigQuery interactions.
- `src/gemini_service.py`: Handles Vertex AI / Gemini interactions.
- `src/visualization_service.py`: Handles data visualization and reporting.

## Prerequisites

-   Google Cloud Project with BigQuery and Vertex AI enabled.
-   Google Cloud SDK installed and authenticated.
-   Python 3.8+

## Setup

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Authentication**:
    You must authenticate with Google Cloud to run this application:
    ```bash
    gcloud auth application-default login
    ```
4.  Configuration:
    Modify `src/config.py` if you need to change the `PROJECT_ID`, `REGION`, or other settings.

## Usage

Run the main application:

```bash
python -m src.main
```
