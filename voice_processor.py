import os
import logging
import whisper
import torch

logger = logging.getLogger(__name__)

# Load model lazily to save memory on startup if not needed
_model = None

def get_model():
    global _model
    if _model is None:
        logger.info("Loading Whisper model...")
        # Use base model for better performance/accuracy balance
        _model = whisper.load_model("base")
    return _model

def transcribe_voice(file_path):
    """Transcribes audio file to text using Whisper."""
    try:
        model = get_model()
        result = model.transcribe(file_path)
        text = result.get("text", "").strip()
        logger.info(f"Transcription successful: {text}")
        return text
    except Exception as e:
        logger.error(f"Error during transcription: {e}")
        return None
