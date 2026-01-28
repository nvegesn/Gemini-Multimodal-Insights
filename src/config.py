
import os
from dataclasses import dataclass

@dataclass
class Config:
    """Application configuration."""
    PROJECT_ID: str = "qwiklabs-gcp-01-ffc8781359e5"
    REGION: str = os.environ.get("GOOGLE_CLOUD_REGION", "global")
    LOCATION: str = "US"
    MODEL_NAME: str = "gemini-2.5-flash"
    DATASET_ID: str = f"{PROJECT_ID}.gemini_demo"
    CONNECTION_ID: str = "gemini_conn"
    BUCKET_NAME: str = f"{PROJECT_ID}-bucket"
    AUDIO_FOLDER: str = "gsp1249/audio"
