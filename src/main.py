
import json
import io
from google.cloud import storage

from src.config import Config
from src.bigquery_service import BigQueryService
from src.gemini_service import GeminiService
from src.visualization_service import VisualizationService

# --- Prompt for Audio Analysis ---
AUDIO_PROMPT = """
Please provide a transcript for the audio.
Then provide a summary for the audio.
Then identify the keywords in the transcript.
Be concise and short.
Do not make up any information that is not part of the audio and do not be verbose.
Then determine the sentiment of the audio: positive, neutral or negative.

Also, you are a customer service representative.
How would you respond to this customer review?
From the customer reviews provide actions that the location can take to improve. The response and the actions should be simple, and to the point. Do not include any extraneous characters in your response.
Answer in JSON format with five keys: transcript, summary, keywords, sentiment, response and actions. Transcript should be a string, summary should be a sting, keywords should be a list, sentiment should be a string, customer response should be a string and actions should be string.
"""

def main():
    # 1. Initialization
    config = Config()
    bq_service = BigQueryService(config)
    gemini_service = GeminiService(config)
    visualizer = VisualizationService()
    storage_client = storage.Client(project=config.PROJECT_ID)

    print(f"Project ID: {config.PROJECT_ID}")
    print(f"Region: {config.REGION}")

    # 2. BigQuery Operations
    bq_service.create_connection()
    bq_service.create_dataset()
    
    # Load Table
    # Note: formatting uri list as string for SQL injection in the service
    csv_uri = [f"gs://{config.BUCKET_NAME}/gsp1249/customer_reviews.csv"]
    bq_service.load_table("customer_reviews", csv_uri)

    # Preview Data
    print("\n--- Previewing Customer Reviews ---")
    df_reviews = bq_service.execute_query(f"SELECT * FROM `{config.DATASET_ID}.customer_reviews` ORDER BY review_datetime LIMIT 5")
    print(df_reviews)

    # Create & Use Remote Model
    bq_service.CREATE_MODEL("gemini_flash", config.CONNECTION_ID, "gemini-2.5-flash")

    print("\n--- Running Sentiment Analysis in BigQuery ---")
    # This query is complex and specific to this workflow, so keeping it here or moving to a dedicated SQL file would be options.
    # For now, keeping the logic close to where it's used, but relying on the service to execute.
    sql_sentiment_analysis = f"""
    CREATE OR REPLACE TABLE
    `{config.DATASET_ID}.customer_reviews_analysis` AS (
    SELECT ml_generate_text_llm_result, social_media_source, review_text, customer_id, location_id, review_datetime
    FROM
    ML.GENERATE_TEXT(
    MODEL `{config.DATASET_ID}.gemini_flash`,
    (
       SELECT social_media_source, customer_id, location_id, review_text, review_datetime, CONCAT(
          'Classify the sentiment of the following text as positive or negative.',
          review_text, "In your response don't include the sentiment explanation. Remove all extraneous information from your response, it should be a boolean response either positive or negative.") AS prompt
       FROM `{config.DATASET_ID}.customer_reviews`
    ),
    STRUCT(
       0.2 AS temperature, TRUE AS flatten_json_output)));
    """
    bq_service.execute_query(sql_sentiment_analysis) # Result is empty for CREATE TABLE

    # Create Cleaned View
    print("\n--- Creating Cleaned View ---")
    sql_create_view = fr"""
    CREATE OR REPLACE VIEW `{config.DATASET_ID}.cleaned_data_view` AS
    SELECT REPLACE(REPLACE(LOWER(ml_generate_text_llm_result), '.', ''), ' ', '') AS sentiment,
    REGEXP_REPLACE(
          REGEXP_REPLACE(
                REGEXP_REPLACE(social_media_source, r'Google(\+|\sReviews|\sLocal|\sMy\sBusiness|\sreviews|\sMaps)?', 'Google'),
                'YELP', 'Yelp'
          ),
          r'SocialMedia1?', 'Social Media'
       ) AS social_media_source,
    review_text, customer_id, location_id, review_datetime
    FROM `{config.DATASET_ID}.customer_reviews_analysis`;
    """
    bq_service.execute_query(sql_create_view)

    # 3. Visualization
    print("\n--- Generating Report ---")
    sql_report = f"SELECT sentiment, COUNT(*) AS count FROM `{config.DATASET_ID}.cleaned_data_view` WHERE sentiment like 'negative%' OR sentiment like 'positive%' GROUP BY sentiment;"
    df_report = bq_service.execute_query(sql_report)
    print(df_report)
    visualizer.generate_report(df_report)

    # 4. Audio Analysis
    print("\n--- Audio Sentiment Analysis ---")
    bucket = storage_client.bucket(config.BUCKET_NAME)
    blobs = bucket.list_blobs(prefix=config.AUDIO_FOLDER)
    
    mp3_files = [blob.name for blob in blobs if blob.name.endswith('.mp3')]
    if mp3_files:
        print("MP3 files found:", mp3_files)
        
        target_audio = f"{config.AUDIO_FOLDER}/data-beans_review_7061.mp3"
        audio_uri = f"gs://{config.BUCKET_NAME}/{target_audio}"
        print(f"Processing: {audio_uri}")

        audio_part = gemini_service.get_audio_part(audio_uri)
        response_text = gemini_service.generate_content([audio_part, AUDIO_PROMPT])
        
        print("Transcript generated.")
        
        # Parse JSON response
        try:
            json_data_str = response_text.replace('```json', '').replace('```', '').strip()
            data = json.loads(json_data_str)
            
            # Format keywords for HTML
            keywords = data.get("keywords", [])
            # Pad with empty strings if fewer than 4 keywords
            keywords += [""] * (4 - len(keywords))

            html_string = f"""
            <table style="border-collapse:collapse;width:100%;padding:10px;">
            <tbody><tr style="background-color:#f2f2f2;">
            <th style="padding:10px;width:50%;text-align:left;">customer_id: 7061 - @coffee_lover789</th>
            <th style="padding:10px;width:50%;text-align:left;">&nbsp;</th>
            </tr></tbody>
            </table>
            <table>
            <tbody>
            <tr style="padding:10px;">
            <td style="padding:10px;">{data.get("transcript")}</td>
            <td style="padding:10px;color:red;">{data.get("sentiment")} feedback</td>
            </tr>
            <tr>
            </tr>
            <tr style="padding:10px;">
            <td style="padding:10px;">&nbsp;</td>
            <td style="padding:10px;">
            <table>
            <tbody>
            <tr><td>{keywords[0]}</td></tr>
            <tr><td>{keywords[1]}</td></tr>
            <tr><td>{keywords[2]}</td></tr>
            <tr><td>{keywords[3]}</td></tr>
            </tbody>
            </table>
            </td>
            </tr>
            <tr style="padding:10px;">
            <td style="padding:10px;">
            <strong>Customer summary:</strong>{data.get("summary")}</td>
            </tr>
            <tr style="padding:10px;">
            <td style="padding:10px;">
            <strong>Recommended actions:</strong>{data.get("actions")}</td>
            </tr>
            <tr style="padding:10px;">
            <td style="padding:10px;background-color:#EAE0CF;">
            <strong>Suggested Response:</strong>{data.get("response")}</td>
            </tr>
            </tbody>
            </table>
            """
            visualizer.display_html(html_string)

            # Play Audio
            blob = bucket.blob(target_audio)
            if blob.exists():
                audio_bytes = blob.download_as_bytes()
                print("Playing audio...")
                visualizer.play_audio(audio_bytes)

        except json.JSONDecodeError:
            print("Failed to parse JSON response from Gemini.")
            print("Raw response:", response_text)

    else:
        print("No MP3 files found.")

if __name__ == "__main__":
    main()
