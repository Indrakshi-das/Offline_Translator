import torch
import torchaudio
import os
import whisper
import logging
import noisereduce as nr
import numpy as np
import gc

# Setup logging
logging.basicConfig(filename='denoise_english_punjabi.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Allowed languages
ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil", "te": "Telugu", "as": "Assamese", "bn": "Bengali","ne": "Nepali"}

def estimate_snr(signal, noise_threshold=0.01):
    """Estimate SNR of audio signal."""
    signal_power = np.mean(signal ** 2)
    noise_power = np.mean((signal[np.abs(signal) < noise_threshold]) ** 2)
    if noise_power == 0:
        return float('inf')
    return 10 * np.log10(signal_power / noise_power)

def normalize_audio(wav):
    """Normalize audio amplitude to [-1, 1]."""
    max_val = torch.max(torch.abs(wav))
    if max_val > 0:
        return wav / max_val
    return wav

def denoise_audio(audio_path):
    logger.info(f"Starting denoising for {audio_path}")
    try:
        # Load audio
        wav, sr = torchaudio.load(audio_path)
        logger.info(f"Loaded audio: shape={wav.shape}, sample_rate={sr}")

        # Resample to 16 kHz
        if sr != 16000:
            logger.info(f"Resampling from {sr} Hz to 16000 Hz")
            resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
            wav = resampler(wav)
            sr = 16000

        # Save raw 16 kHz audio
        raw_path = os.path.join("outputs", "raw_16khz.wav")
        os.makedirs("outputs", exist_ok=True)
        torchaudio.save(raw_path, wav, sr)
        logger.info(f"Saved raw 16kHz audio to {raw_path}")

        # Convert to mono if stereo
        if wav.shape[0] > 1:
            logger.info("Converting stereo to mono")
            wav = wav.mean(dim=0, keepdim=True)

        # Ensure minimum length (2 seconds)
        min_length = 16000 * 2
        if wav.shape[-1] < min_length:
            logger.info(f"Padding audio from {wav.shape[-1]} to {min_length} samples")
            padding = torch.zeros(wav.shape[0], min_length - wav.shape[-1])
            wav = torch.cat([wav, padding], dim=-1)

        # Normalize audio
        wav = normalize_audio(wav)
        logger.info(f"Audio normalized, max amplitude: {torch.max(torch.abs(wav))}")

        # Noise reduction with noisereduce
        logger.info("Applying noisereduce")
        wav_np = wav.numpy().squeeze()
        reduced_noise = nr.reduce_noise(
            y=wav_np,
            sr=sr,
            stationary=False,
            prop_decrease=0.7,
            n_std_thresh_stationary=0.8
        )
        wav = torch.from_numpy(reduced_noise).float().reshape(1, -1)
        logger.info(f"SNR after noisereduce: {estimate_snr(wav_np)} dB")

        # Normalize again post-denoising
        wav = normalize_audio(wav)

        # Save denoised audio
        output_path = os.path.join("outputs", "denoised.wav")
        torchaudio.save(output_path, wav, sr)
        logger.info(f"Saved denoised audio to {output_path}")

        # Verify output file
        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            logger.error(f"Denoised file {output_path} is invalid or empty")
            raise FileNotFoundError(f"Denoised file {output_path} is invalid")

        return output_path
    except Exception as e:
        logger.error(f"Denoising failed: {str(e)}")
        return audio_path  # Fallback to raw audio

def process_noisy_audio(audio_path, model, detected_language):
    logger.info(f"Processing noisy audio for English/Punjabi: {audio_path}, Language: {detected_language}")
    try:
        # Check if detected language is English or Punjabi
        if detected_language not in {"en", "pa"}:
            logger.warning(f"Detected language {detected_language} is not English or Punjabi")
            return f"Error: This audio is in {detected_language}, which is not supported for this pipeline. Expected English or Punjabi.", detected_language

        # Denoise
        denoised_path = denoise_audio(audio_path)
        
        # Proceed with translation
        logger.info(f"Transcribing and translating denoised audio: {denoised_path}")
        with torch.no_grad():
            result = model.transcribe(
                denoised_path,
                task="translate",
                language=detected_language,  # Use provided language
                fp16=torch.cuda.is_available(),
                verbose=True,
                beam_size=3,
                temperature=0.0,
                logprob_threshold=-1.0,
                condition_on_previous_text=False
            )
        text = result["text"].strip()
        logger.info(f"Transcription result: {text}, Language: {detected_language}")

        # Log confidence scores
        if "segments" in result:
            confidences = [seg["avg_logprob"] for seg in result["segments"] if "avg_logprob" in seg]
            logger.info(f"Transcription confidence scores: {confidences}")

        # Fallback if transcription is empty
        if not text or "no speech detected" in text.lower():
            logger.warning("Empty transcription, trying original audio")
            wav, sr = torchaudio.load(audio_path)
            if sr != 16000:
                resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
                wav = resampler(wav)
                resampled_path = os.path.join("outputs", "raw_resampled.wav")
                torchaudio.save(resampled_path, wav, 16000)
                audio_path = resampled_path
            with torch.no_grad():
                result = model.transcribe(
                    audio_path,
                    task="translate",
                    language=detected_language,
                    fp16=torch.cuda.is_available(),
                    verbose=True,
                    beam_size=3,
                    temperature=0.0,
                    logprob_threshold=-1.0,
                    condition_on_previous_text=False
                )
            text = result["text"].strip()
            logger.info(f"Fallback transcription result: {text}, Language: {detected_language}")

        # Clean up memory
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        return text if text else "No transcription could be generated.", detected_language
    except Exception as e:
        logger.error(f"Processing failed: {str(e)}")
        return f"Error: {str(e)}", detected_language