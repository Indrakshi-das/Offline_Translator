# # import whisper
# # import os
# # from utils import convert_to_wav_if_needed
# # import torch
# # import gc

# # # Allowed languages
# # ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi"}

# # def process_clean_audio(file_path):
# #     try:
# #         wav_path = convert_to_wav_if_needed(file_path)
# #         model = whisper.load_model("medium", device="cuda" if torch.cuda.is_available() else "cpu")
        
# #         # Initial transcription to detect language
# #         initial_result = model.transcribe(
# #             wav_path,
# #             task="transcribe",  # Use transcribe to detect language
# #             language=None
# #         )
# #         detected_language = initial_result.get("language", "Unknown")
        
# #         # Check if detected language is allowed
# #         if detected_language not in ALLOWED_LANGUAGES:
# #             return f"This audio is in {detected_language}, which is not supported. Only English, Hindi, Urdu, and Punjabi are supported.", detected_language

# #         # Proceed with translation
# #         result = model.transcribe(
# #             wav_path,
# #             task="translate",
# #             language=detected_language
# #         )
# #         text = result["text"]
# #         detected_language = result.get("language", "Unknown")
        
# #         # Clean up model and memory
# #         del model
# #         gc.collect()
# #         if torch.cuda.is_available():
# #             torch.cuda.empty_cache()
            
# #         return text, detected_language
# #     except Exception as e:
# #         return f"Error: {str(e)}", "Unknown"




# import whisper
# import os
# from utils import convert_to_wav_if_needed
# import torch
# import gc

# # Allowed languages
# ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "te": "Telugu"}

# def process_clean_audio(file_path):
#     try:
#         wav_path = convert_to_wav_if_needed(file_path)
#         model = whisper.load_model("medium", device="cuda" if torch.cuda.is_available() else "cpu")
        
#         # Initial transcription to detect language
#         initial_result = model.transcribe(
#             wav_path,
#             task="transcribe",  # Use transcribe to detect language
#             language=None
#         )
#         detected_language = initial_result.get("language", "Unknown")
        
#         # Check if detected language is allowed
#         if detected_language not in ALLOWED_LANGUAGES:
#             return f"This audio is in {detected_language}, which is not supported. Only English, Hindi, Urdu, Punjabi, and Telugu are supported.", detected_language

#         # Proceed with translation
#         result = model.transcribe(
#             wav_path,
#             task="translate",
#             language=detected_language
#         )
#         text = result["text"]
#         detected_language = result.get("language", "Unknown")
        
#         # Clean up model and memory
#         del model
#         gc.collect()
#         if torch.cuda.is_available():
#             torch.cuda.empty_cache()
            
#         return text, detected_language
#     except Exception as e:
#         return f"Error: {str(e)}", "Unknown"



import whisper
import torch
import logging
from utils import convert_to_wav_if_needed

# Configure logging
logging.basicConfig(filename='app.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def translate_clean_audio(audio_path, model):
    """
    Process clean audio for translation to English using a preloaded Whisper model.
    
    Args:
        audio_path (str): Path to the input audio file (WAV or MP3).
        model (whisper.Whisper): Preloaded Whisper model instance.
    
    Returns:
        tuple: (translated_text, detected_language, error_message)
    """
    ALLOWED_LANGUAGES = {'en', 'hi', 'ur', 'pa', 'te', 'ta', 'as', 'bn', 'ne'}
    
    try:
        # Convert audio to WAV if needed
        logging.info(f"Processing clean audio: {audio_path}")
        wav_path = convert_to_wav_if_needed(audio_path)
        if not wav_path:
            logging.error("Failed to convert audio to WAV")
            return None, None, "Failed to convert audio to WAV format"

        # Transcribe and translate directly to English
        with torch.no_grad():
            result = model.transcribe(
                wav_path,
                task="translate",
                language=None,  # Auto-detect language
                beam_size=3,    # Reduced for speed
                temperature=0.0 # Single temperature for faster decoding
            )
        
        detected_language = result.get("language", "unknown")
        translated_text = result.get("text", "").strip()

        if not translated_text:
            logging.warning("No transcription generated")
            return None, detected_language, "No transcription generated"

        if detected_language not in ALLOWED_LANGUAGES:
            logging.warning(f"Unsupported language detected: {detected_language}")
            return None, detected_language, f"Language '{detected_language}' not supported. Supported languages: {', '.join(ALLOWED_LANGUAGES)}"

        logging.info(f"Transcription successful. Language: {detected_language}, Text: {translated_text}")
        return translated_text, detected_language, None

    except Exception as e:
        logging.error(f"Error processing clean audio: {str(e)}")
        return None, None, f"Error processing audio: {str(e)}"