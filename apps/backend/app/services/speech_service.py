"""
Speech Services for Google Speech-to-Text
"""

import os
import logging
from google.cloud import speech

logger = logging.getLogger(__name__)

class SpeechService:
    def __init__(self):
        # Initialize Google Speech-to-Text client
        self.speech_client = speech.SpeechClient()

    async def transcribe_audio(self, audio_data: bytes, language_code: str = "km-KH") -> str:
        """
        Transcribe audio using Google Speech-to-Text API
        
        Args:
            audio_data: Audio file bytes
            language_code: Language code (default: km-KH for Khmer)
            
        Returns:
            Transcribed text string
        """
        try:
            # Configure audio and recognition settings
            audio = speech.RecognitionAudio(content=audio_data)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                language_code=language_code,
                model="latest_short",  # Best for short utterances
                use_enhanced=True,     # Use enhanced model if available
                enable_automatic_punctuation=True,
            )

            # Perform the transcription
            response = self.speech_client.recognize(config=config, audio=audio)

            # Extract transcription from response
            transcripts = []
            for result in response.results:
                transcripts.append(result.alternatives[0].transcript)

            transcribed_text = " ".join(transcripts)
            
            if not transcribed_text.strip():
                logger.warning("No transcription result from Google Speech-to-Text")
                return ""

            logger.info(f"Transcription successful: {transcribed_text[:100]}...")
            return transcribed_text.strip()

        except Exception as e:
            logger.error(f"Speech transcription failed: {e}")
            raise Exception(f"Failed to transcribe audio: {str(e)}")