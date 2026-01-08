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
logging.basicConfig(filename='denoise_assamese_bengali.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Allowed languages (including Assamese and Bengali)
ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil", "te": "Telugu", "as": "Assamese", "bn": "Bengali"}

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
        output_path = os.path.join("outputs", "denoised_assamese_bengali.wav")
        torchaudio.save(output_path, wav, sr)
        logger.info(f"Denoised audio saved to {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Denoising failed: {str(e)}")
        return audio_path  # fallback
        

def process_noisy_audio(audio_path, model, detected_language):  
    """
    Processes noisy audio for translation using Whisper model for Assamese or Bengali.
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










