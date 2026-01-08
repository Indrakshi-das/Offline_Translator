# import torch
# import torchaudio
# import os
# import whisper
# import logging
# import noisereduce as nr
# import numpy as np
# import gc

# # Setup logging
# logging.basicConfig(filename='denoise_tamil.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
# logger = logging.getLogger(__name__)

# # Allowed languages
# ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil"}

# def estimate_snr(signal, noise_threshold=0.01):
#     """Estimate SNR of audio signal."""
#     signal_power = np.mean(signal ** 2)
#     noise_power = np.mean((signal[np.abs(signal) < noise_threshold]) ** 2)
#     if noise_power == 0:
#         return float('inf')
#     return 10 * np.log10(signal_power / noise_power)

# def normalize_audio(wav):
#     """Normalize audio amplitude to [-1, 1]."""
#     max_val = torch.max(torch.abs(wav))
#     if max_val > 0:
#         return wav / max_val
#     return wav

# def denoise_audio(audio_path):
#     logger.info(f"Starting denoising for {audio_path}")
#     try:
#         # Load audio
#         wav, sr = torchaudio.load(audio_path)
#         logger.info(f"Loaded audio: shape={wav.shape}, sample_rate={sr}")

#         # Resample to 16 kHz
#         if sr != 16000:
#             logger.info(f"Resampling from {sr} Hz to 16000 Hz")
#             resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
#             wav = resampler(wav)
#             sr = 16000

#         # Save raw 16 kHz audio
#         raw_path = os.path.join("outputs", "raw_16khz.wav")
#         os.makedirs("outputs", exist_ok=True)
#         torchaudio.save(raw_path, wav, sr)
#         logger.info(f"Saved raw 16kHz audio to {raw_path}")

#         # Convert to mono if stereo
#         if wav.shape[0] > 1:
#             logger.info("Converting stereo to mono")
#             wav = wav.mean(dim=0, keepdim=True)

#         # Ensure minimum length (2 seconds)
#         min_length = 16000 * 2
#         if wav.shape[-1] < min_length:
#             logger.info(f"Padding audio from {wav.shape[-1]} to {min_length} samples")
#             padding = torch.zeros(wav.shape[0], min_length - wav.shape[-1])
#             wav = torch.cat([wav, padding], dim=-1)

#         # Normalize audio
#         wav = normalize_audio(wav)
#         logger.info(f"Audio normalized, max amplitude: {torch.max(torch.abs(wav))}")

#         # Noise reduction with noisereduce
#         logger.info("Applying noisereduce")
#         wav_np = wav.numpy().squeeze()
#         reduced_noise = nr.reduce_noise(
#             y=wav_np,
#             sr=sr,
#             stationary=False,
#             prop_decrease=0.7,
#             n_std_thresh_stationary=0.8
#         )
#         wav = torch.from_numpy(reduced_noise).float().reshape(1, -1)
#         logger.info(f"SNR after noisereduce: {estimate_snr(wav_np)} dB")

#         # Normalize again post-denoising
#         wav = normalize_audio(wav)

#         # Save denoised audio
#         output_path = os.path.join("outputs", "denoised.wav")
#         torchaudio.save(output_path, wav, sr)
#         logger.info(f"Saved denoised audio to {output_path}")

#         # Verify output file
#         if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
#             logger.error(f"Denoised file {output_path} is invalid or empty")
#             raise FileNotFoundError(f"Denoised file {output_path} is invalid")

#         return output_path
#     except Exception as e:
#         logger.error(f"Denoising failed: {str(e)}")
#         return audio_path  # Fallback to raw audio

# def process_noisy_audio(audio_path, model, detected_language):
#     logger.info(f"Processing noisy audio for Tamil: {audio_path}, Language: {detected_language}")
#     try:
#         # Check if detected language is Tamil
#         if detected_language != "ta":
#             logger.warning(f"Detected language {detected_language} is not Tamil")
#             return f"Error: This audio is in {detected_language}, which is not supported for this pipeline. Expected Tamil.", detected_language

#         # Denoise
#         denoised_path = denoise_audio(audio_path)
        
#         # Proceed with translation
#         logger.info(f"Transcribing and translating denoised audio: {denoised_path}")
#         with torch.no_grad():
#             result = model.transcribe(
#                 denoised_path,
#                 task="translate",
#                 language=detected_language,  # Use provided language
#                 fp16=torch.cuda.is_available(),
#                 verbose=True,
#                 beam_size=3,
#                 temperature=0.0,
#                 logprob_threshold=-1.0,
#                 condition_on_previous_text=False
#             )
#         text = result["text"].strip()
#         logger.info(f"Transcription result: {text}, Language: {detected_language}")

#         # Log confidence scores
#         if "segments" in result:
#             confidences = [seg["avg_logprob"] for seg in result["segments"] if "avg_logprob" in seg]
#             logger.info(f"Transcription confidence scores: {confidences}")

#         # Fallback if transcription is empty
#         if not text or "no speech detected" in text.lower():
#             logger.warning("Empty transcription, trying original audio")
#             wav, sr = torchaudio.load(audio_path)
#             if sr != 16000:
#                 resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
#                 wav = resampler(wav)
#                 resampled_path = os.path.join("outputs", "raw_resampled.wav")
#                 torchaudio.save(resampled_path, wav, 16000)
#                 audio_path = resampled_path
#             with torch.no_grad():
#                 result = model.transcribe(
#                     audio_path,
#                     task="translate",
#                     language=detected_language,
#                     fp16=torch.cuda.is_available(),
#                     verbose=True,
#                     beam_size=3,
#                     temperature=0.0,
#                     logprob_threshold=-1.0,
#                     condition_on_previous_text=False
#                 )
#             text = result["text"].strip()
#             logger.info(f"Fallback transcription result: {text}, Language: {detected_language}")

#         # Clean up memory
#         gc.collect()
#         if torch.cuda.is_available():
#             torch.cuda.empty_cache()

#         return text if text else "No transcription could be generated.", detected_language
#     except Exception as e:
#         logger.error(f"Processing failed: {str(e)}")
#         return f"Error: {str(e)}", detected_language



import os
import torch
import torchaudio
import whisper
import logging
import numpy as np
import noisereduce as nr
import gc
from scipy.signal import butter, lfilter
import torchaudio.transforms as T

# Setup logging
logging.basicConfig(filename='denoise_tamil.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Allowed languages (can be expanded)
ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil", "te": "Telugu", "as": "Assamese","bn": "Bengali", "ne": "Nepali"}

def normalize_audio(wav):
    """Normalize audio to [-1, 1] range."""
    max_val = torch.max(torch.abs(wav))
    return wav / max_val if max_val > 0 else wav

def bandpass_filter(wav_np, sr, lowcut=80.0, highcut=8000.0):
    """Bandpass filter to isolate speech frequencies."""
    nyq = 0.5 * sr
    b, a = butter(4, [lowcut / nyq, highcut / nyq], btype='band')
    return lfilter(b, a, wav_np)

def denoise_audio(audio_path):
    """Denoise audio using VAD, bandpass filtering and noisereduce."""
    try:
        logger.info(f"Loading audio from {audio_path}")
        wav, sr = torchaudio.load(audio_path)

        # Resample if needed
        if sr != 16000:
            logger.info(f"Resampling from {sr} to 16000")
            resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
            wav = resampler(wav)
            sr = 16000

        # Convert to mono
        if wav.shape[0] > 1:
            wav = wav.mean(dim=0, keepdim=True)

        # Apply VAD
        vad = T.Vad(sample_rate=sr)
        wav = vad(wav)

        # Ensure min length
        if wav.shape[-1] < sr * 2:
            padding = torch.zeros(wav.shape[0], sr * 2 - wav.shape[-1])
            wav = torch.cat([wav, padding], dim=-1)

        # Normalize and convert to numpy
        wav = normalize_audio(wav)
        wav_np = wav.numpy().squeeze()

        # Bandpass filter
        wav_np = bandpass_filter(wav_np, sr)

        # Noise reduction
        reduced = nr.reduce_noise(
            y=wav_np,
            sr=sr,
            stationary=True,
            prop_decrease=0.5,
            n_std_thresh_stationary=1.2
        )

        # Convert back to tensor and normalize again
        wav = torch.from_numpy(reduced).float().reshape(1, -1)
        wav = normalize_audio(wav)

        # Save denoised output
        os.makedirs("outputs", exist_ok=True)
        output_path = os.path.join("outputs", "denoised.wav")
        torchaudio.save(output_path, wav, sr)
        logger.info(f"Denoised audio saved to {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Denoising failed: {str(e)}")
        return audio_path  # fallback

def process_noisy_audio(audio_path, model, detected_language):  
    """
    Processes noisy audio for translation using Whisper model.
    Returns: (translated_text, detected_language)
    """
    try:
        logger.info(f"Starting processing for: {audio_path}")

        # Step 1: Denoise
        denoised_path = denoise_audio(audio_path)

        # Step 2: Transcribe and Translate
        with torch.no_grad():
            result = model.transcribe(
                denoised_path,
                task="translate",
                language=None,
                temperature=[0.0, 0.2, 0.4],
                beam_size=5,
                best_of=3,
                logprob_threshold=-1.0,
                condition_on_previous_text=False,
                fp16=torch.cuda.is_available(),
                verbose=True
            )

        translated_text = result.get("text", "").strip()
        detected_language = result.get("language", "unknown")

        if not translated_text or "no speech" in translated_text.lower():
            logger.warning("Fallback: reprocessing original audio")
            result = model.transcribe(
                audio_path,
                task="translate",
                language=None,
                temperature=[0.0, 0.2, 0.4],
                beam_size=5,
                best_of=3,
                logprob_threshold=-1.0,
                condition_on_previous_text=False,
                fp16=torch.cuda.is_available(),
                verbose=True
            )
            translated_text = result.get("text", "").strip()
            detected_language = result.get("language", "unknown")

        # Memory cleanup
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        if not translated_text:
            logger.warning("No text returned from transcription.")
            return "No transcription could be generated.", detected_language

        logger.info(f"Transcription complete: {translated_text} (Lang: {detected_language})")
        return translated_text, detected_language

    except Exception as e:
        logger.error(f"Failed to process audio: {str(e)}")
        return f"Error: {str(e)}", "unknown"

