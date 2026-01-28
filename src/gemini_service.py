
import vertexai
from vertexai.generative_models import GenerativeModel, Part
from typing import List, Any
from .interfaces import IGenerativeModel
from .config import Config

class GeminiService(IGenerativeModel):
    """Service for interacting with Gemini models via Vertex AI."""
    
    def __init__(self, config: Config):
        self.config = config
        vertexai.init(project=config.PROJECT_ID, location=config.REGION)
        self.model = GenerativeModel(model_name=config.MODEL_NAME)

    def generate_content(self, content: List[Any]) -> str:
        try:
            response = self.model.generate_content(content)
            return response.text
        except Exception as e:
            print(f"Error generating content: {e}")
            return ""

    def get_audio_part(self, uri: str) -> Part:
        return Part.from_uri(uri, mime_type="audio/mpeg")
