# # import torch
# # import torchaudio
# # import os
# # import whisper
# # import logging
# # import noisereduce as nr
# # import numpy as np
# # import gc

# # # Setup logging
# # logging.basicConfig(filename='denoise_hindi_urdu.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
# # logger = logging.getLogger(__name__)

# # # Allowed languages
# # ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil"}

# # def estimate_snr(signal, noise_threshold=0.01):
# #     """Estimate SNR of audio signal."""
# #     signal_power = np.mean(signal ** 2)
# #     noise_power = np.mean((signal[np.abs(signal) < noise_threshold]) ** 2)
# #     if noise_power == 0:
# #         return float('inf')
# #     return 10 * np.log10(signal_power / noise_power)

# # def normalize_audio(wav):
# #     """Normalize audio amplitude to [-1, 1]."""
# #     max_val = torch.max(torch.abs(wav))
# #     if max_val > 0:
# #         return wav / max_val
# #     return wav

# # def denoise_audio(audio_path):
# #     logger.info(f"Starting denoising for {audio_path}")
# #     try:
# #         # Load audio
# #         wav, sr = torchaudio.load(audio_path)
# #         logger.info(f"Loaded audio: shape={wav.shape}, sample_rate={sr}")

# #         # Resample to 16 kHz
# #         if sr != 16000:
# #             logger.info(f"Resampling from {sr} Hz to 16000 Hz")
# #             resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
# #             wav = resampler(wav)
# #             sr = 16000

# #         # Save raw 16 kHz audio
# #         raw_path = os.path.join("outputs", "raw_16khz.wav")
# #         os.makedirs("outputs", exist_ok=True)
# #         torchaudio.save(raw_path, wav, sr)
# #         logger.info(f"Saved raw 16kHz audio to {raw_path}")

# #         # Convert to mono if stereo
# #         if wav.shape[0] > 1:
# #             logger.info("Converting stereo to mono")
# #             wav = wav.mean(dim=0, keepdim=True)

# #         # Ensure minimum length (2 seconds)
# #         min_length = 16000 * 2
# #         if wav.shape[-1] < min_length:
# #             logger.info(f"Padding audio from {wav.shape[-1]} to {min_length} samples")
# #             padding = torch.zeros(wav.shape[0], min_length - wav.shape[-1])
# #             wav = torch.cat([wav, padding], dim=-1)

# #         # Normalize audio
# #         wav = normalize_audio(wav)
# #         logger.info(f"Audio normalized, max amplitude: {torch.max(torch.abs(wav))}")

# #         # Noise reduction with noisereduce
# #         logger.info("Applying noisereduce")
# #         wav_np = wav.numpy().squeeze()
# #         reduced_noise = nr.reduce_noise(
# #             y=wav_np,
# #             sr=sr,
# #             stationary=False,
# #             prop_decrease=0.7,
# #             n_std_thresh_stationary=0.8
# #         )
# #         wav = torch.from_numpy(reduced_noise).float().reshape(1, -1)
# #         logger.info(f"SNR after noisereduce: {estimate_snr(wav_np)} dB")

# #         # Normalize again post-denoising
# #         wav = normalize_audio(wav)

# #         # Save denoised audio
# #         output_path = os.path.join("outputs", "denoised.wav")
# #         torchaudio.save(output_path, wav, sr)
# #         logger.info(f"Saved denoised audio to {output_path}")

# #         # Verify output file
# #         if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
# #             logger.error(f"Denoised file {output_path} is invalid or empty")
# #             raise FileNotFoundError(f"Denoised file {output_path} is invalid")

# #         return output_path
# #     except Exception as e:
# #         logger.error(f"Denoising failed: {str(e)}")
# #         return audio_path  # Fallback to raw audio

# # def process_noisy_audio(audio_path, model, detected_language):
# #     logger.info(f"Processing noisy audio for Hindi/Urdu: {audio_path}, Language: {detected_language}")
# #     try:
# #         # Check if detected language is Hindi or Urdu
# #         if detected_language not in {"hi", "ur"}:
# #             logger.warning(f"Detected language {detected_language} is not Hindi or Urdu")
# #             return f"Error: This audio is in {detected_language}, which is not supported for this pipeline. Expected Hindi or Urdu.", detected_language

# #         # Denoise
# #         denoised_path = denoise_audio(audio_path)
        
# #         # Proceed with translation
# #         logger.info(f"Transcribing and translating denoised audio: {denoised_path}")
# #         with torch.no_grad():
# #             result = model.transcribe(
# #                 denoised_path,
# #                 task="translate",
# #                 language=detected_language,  # Use provided language
# #                 fp16=torch.cuda.is_available(),
# #                 verbose=True,
# #                 beam_size=3,
# #                 temperature=0.0,
# #                 logprob_threshold=-1.0,
# #                 condition_on_previous_text=False
# #             )
# #         text = result["text"].strip()
# #         logger.info(f"Transcription result: {text}, Language: {detected_language}")

# #         # Log confidence scores
# #         if "segments" in result:
# #             confidences = [seg["avg_logprob"] for seg in result["segments"] if "avg_logprob" in seg]
# #             logger.info(f"Transcription confidence scores: {confidences}")

# #         # Fallback if transcription is empty
# #         if not text or "no speech detected" in text.lower():
# #             logger.warning("Empty transcription, trying original audio")
# #             wav, sr = torchaudio.load(audio_path)
# #             if sr != 16000:
# #                 resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
# #                 wav = resampler(wav)
# #                 resampled_path = os.path.join("outputs", "raw_resampled.wav")
# #                 torchaudio.save(resampled_path, wav, 16000)
# #                 audio_path = resampled_path
# #             with torch.no_grad():
# #                 result = model.transcribe(
# #                     audio_path,
# #                     task="translate",
# #                     language=detected_language,
# #                     fp16=torch.cuda.is_available(),
# #                     verbose=True,
# #                     beam_size=3,
# #                     temperature=0.0,
# #                     logprob_threshold=-1.0,
# #                     condition_on_previous_text=False
# #                 )
# #             text = result["text"].strip()
# #             logger.info(f"Fallback transcription result: {text}, Language: {detected_language}")

# #         # Clean up memory
# #         gc.collect()
# #         if torch.cuda.is_available():
# #             torch.cuda.empty_cache()

# #         return text if text else "No transcription could be generated.", detected_language
# #     except Exception as e:
# #         logger.error(f"Processing failed: {str(e)}")
# #         return f"Error: {str(e)}", detected_language



# import torch
# import torchaudio
# import os
# import whisper
# import logging
# import noisereduce as nr
# import numpy as np
# import gc

# # Setup logging
# logging.basicConfig(filename='denoise_hindi_urdu.log', level=logging.INFO,
#                     format='%(asctime)s - %(levelname)s - %(message)s')
# logger = logging.getLogger(__name__)

# ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil"}

# def estimate_snr(signal, noise_threshold=0.01):
#     signal_power = np.mean(signal ** 2)
#     noise_power = np.mean((signal[np.abs(signal) < noise_threshold]) ** 2)
#     if noise_power == 0:
#         return float('inf')
#     return 10 * np.log10(signal_power / noise_power)

# def normalize_audio(wav):
#     max_val = torch.max(torch.abs(wav))
#     if max_val > 0:
#         return wav / max_val
#     return wav

# def denoise_audio(audio_path):
#     logger.info(f"Starting denoising for {audio_path}")
#     try:
#         wav, sr = torchaudio.load(audio_path)
#         logger.info(f"Loaded audio: shape={wav.shape}, sample_rate={sr}")

#         if sr != 16000:
#             logger.info(f"Resampling from {sr} Hz to 16000 Hz")
#             resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
#             wav = resampler(wav)
#             sr = 16000

#         raw_path = os.path.join("outputs", "raw_16khz.wav")
#         os.makedirs("outputs", exist_ok=True)
#         torchaudio.save(raw_path, wav, sr)
#         logger.info(f"Saved raw 16kHz audio to {raw_path}")

#         if wav.shape[0] > 1:
#             logger.info("Converting stereo to mono")
#             wav = wav.mean(dim=0, keepdim=True)

#         min_length = 16000 * 2
#         if wav.shape[-1] < min_length:
#             logger.info(f"Padding audio from {wav.shape[-1]} to {min_length} samples")
#             padding = torch.zeros(wav.shape[0], min_length - wav.shape[-1])
#             wav = torch.cat([wav, padding], dim=-1)

#         wav = normalize_audio(wav)
#         logger.info(f"Audio normalized, max amplitude: {torch.max(torch.abs(wav))}")

#         wav_np = wav.numpy().squeeze()
#         reduced_noise = nr.reduce_noise(
#             y=wav_np,
#             sr=sr,
#             stationary=False,
#             prop_decrease=0.8,
#             n_std_thresh_stationary=1.0,
#             use_tensorflow=False
#         )
#         wav = torch.from_numpy(reduced_noise).float().reshape(1, -1)
#         logger.info(f"SNR after noisereduce: {estimate_snr(wav_np)} dB")

#         wav = normalize_audio(wav)

#         output_path = os.path.join("outputs", "denoised.wav")
#         torchaudio.save(output_path, wav, sr)
#         logger.info(f"Saved denoised audio to {output_path}")

#         if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
#             logger.error(f"Denoised file {output_path} is invalid or empty")
#             raise FileNotFoundError(f"Denoised file {output_path} is invalid")

#         return output_path
#     except Exception as e:
#         logger.error(f"Denoising failed: {str(e)}")
#         return audio_path

# def process_noisy_audio(audio_path, model, detected_language):
#     logger.info(f"Processing noisy audio: {audio_path}, Language: {detected_language}")
#     try:
#         if detected_language not in {"hi", "ur"}:
#             logger.warning(f"Detected language {detected_language} is not Hindi or Urdu")
#             return f"Error: This audio is in {detected_language}, which is not supported.", detected_language

#         denoised_path = denoise_audio(audio_path)

#         def transcribe_with_fallback(path):
#             return model.transcribe(
#                 path,
#                 task="translate",
#                 language=detected_language,
#                 fp16=torch.cuda.is_available(),
#                 verbose=True,
#                 beam_size=5,
#                 temperature=[0.0, 0.2, 0.4],
#                 logprob_threshold=-1.0,
#                 compression_ratio_threshold=2.4,
#                 no_speech_threshold=0.5,
#                 condition_on_previous_text=False
#             )

#         result = transcribe_with_fallback(denoised_path)
#         text = result.get("text", "").strip()

#         if not text or "no speech detected" in text.lower():
#             logger.warning("Empty transcription, retrying with raw audio")
#             if os.path.exists(audio_path):
#                 if torchaudio.info(audio_path).sample_rate != 16000:
#                     wav, sr = torchaudio.load(audio_path)
#                     resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
#                     wav = resampler(wav)
#                     audio_path = os.path.join("outputs", "raw_resampled.wav")
#                     torchaudio.save(audio_path, wav, 16000)
#             result = transcribe_with_fallback(audio_path)
#             text = result.get("text", "").strip()

#         if "segments" in result:
#             confidences = [seg.get("avg_logprob", 0) for seg in result["segments"]]
#             logger.info(f"Segment confidences: {confidences}")

#         gc.collect()
#         if torch.cuda.is_available():
#             torch.cuda.empty_cache()

#         return text if text else "No transcription could be generated.", detected_language

#     except Exception as e:
#         logger.error(f"Processing failed: {str(e)}")
#         return f"Error: {str(e)}", detected_language




import torch
import torchaudio
import os
import whisper
import logging
import noisereduce as nr
import numpy as np
import gc
from scipy.signal import butter, lfilter

# ================= Logging Setup ===================
logging.basicConfig(filename='denoise_hindi_urdu.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ================= Allowed Languages ===================
ALLOWED_LANGUAGES = {"en": "English", "hi": "Hindi", "ur": "Urdu", "pa": "Punjabi", "ta": "Tamil", "te": "Telugu", "as": "Assamese","bn": "Bengali", "ne": "Nepali"}

# ================= Utility Functions ===================
def estimate_snr(signal, noise_threshold=0.01):
    signal_power = np.mean(signal ** 2)
    noise_power = np.mean((signal[np.abs(signal) < noise_threshold]) ** 2)
    if noise_power == 0:
        return float('inf')
    return 10 * np.log10(signal_power / noise_power)

def normalize_audio(wav):
    max_val = torch.max(torch.abs(wav))
    if max_val > 0:
        return wav / max_val
    return wav

# ================= Bandpass Filter ===================
def bandpass_filter(wav_np, sr, lowcut=80.0, highcut=8000.0):
    nyq = 0.5 * sr
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(4, [low, high], btype='band')
    return lfilter(b, a, wav_np)

# VAD (Voice Activity Detection
def apply_vad(wav_np, sr, frame_duration=0.03, energy_threshold=0.0005):
    frame_length = int(frame_duration * sr)
    voiced_audio = []

    for start in range(0, len(wav_np), frame_length):
        end = start + frame_length
        frame = wav_np[start:end]
        if np.mean(frame ** 2) > energy_threshold:
            voiced_audio.append(frame)

    if len(voiced_audio) == 0:
        return wav_np  # fallback to original if VAD removes everything
    return np.concatenate(voiced_audio)

# Denoising Pipeline 
def denoise_audio(audio_path):
    logger.info(f"Starting denoising for {audio_path}")
    try:
        wav, sr = torchaudio.load(audio_path)
        logger.info(f"Loaded audio: shape={wav.shape}, sample_rate={sr}")

        # Resample to 16kHz
        if sr != 16000:
            logger.info(f"Resampling from {sr} Hz to 16000 Hz")
            resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
            wav = resampler(wav)
            sr = 16000

        os.makedirs("outputs", exist_ok=True)

        # Convert stereo to mono
        if wav.shape[0] > 1:
            logger.info("Converting stereo to mono")
            wav = wav.mean(dim=0, keepdim=True)

        # Padding minimum 2 seconds
        min_length = 16000 * 2
        if wav.shape[-1] < min_length:
            padding = torch.zeros(wav.shape[0], min_length - wav.shape[-1])
            wav = torch.cat([wav, padding], dim=-1)

        # Normalize
        wav = normalize_audio(wav)

        # Convert to numpy for processing
        wav_np = wav.numpy().squeeze()

        # Apply Bandpass filter
        wav_np = bandpass_filter(wav_np, sr)

        # Apply VAD
        wav_np = apply_vad(wav_np, sr)

        # Apply Noise Reduction
        reduced_noise = nr.reduce_noise(
            y=wav_np,
            sr=sr,
            stationary=False,
            prop_decrease=0.9,
            n_std_thresh_stationary=1.2,
            use_tensorflow=False
        )

        wav = torch.from_numpy(reduced_noise).float().reshape(1, -1)

        # Normalize after denoising
        wav = normalize_audio(wav)

        output_path = os.path.join("outputs", "denoised.wav")
        torchaudio.save(output_path, wav, sr)
        logger.info(f"Saved denoised audio to {output_path}")

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            logger.error(f"Denoised file {output_path} is invalid or empty")
            raise FileNotFoundError(f"Denoised file {output_path} is invalid")

        return output_path
    except Exception as e:
        logger.error(f"Denoising failed: {str(e)}")
        return audio_path

#  Remove Repetition 
def remove_repetition(text):
    lines = text.strip().split('. ')
    seen = set()
    result = []
    for line in lines:
        if line not in seen:
            result.append(line)
            seen.add(line)
    return '. '.join(result)

#  Main Processing 
def process_noisy_audio(audio_path, model, detected_language):
    logger.info(f"Processing noisy audio: {audio_path}, Language: {detected_language}")
    try:
        if detected_language not in {"hi", "ur", "pa"}:
            logger.warning(f"Detected language {detected_language} is not Hindi/Urdu/Punjabi")
            return f"Error: This audio is in {detected_language}, not supported.", detected_language

        denoised_path = denoise_audio(audio_path)

        def transcribe_with_fallback(path):
            return model.transcribe(
                path,
                task="translate",
                language=detected_language,
                fp16=torch.cuda.is_available(),
                verbose=True,
                beam_size=7,
                temperature=[0.0, 0.2],
                logprob_threshold=-1.0,
                compression_ratio_threshold=2.4,
                no_speech_threshold=0.4,
                condition_on_previous_text=False
            )

        result = transcribe_with_fallback(denoised_path)
        text = result.get("text", "").strip()

        if not text or "no speech detected" in text.lower():
            logger.warning("Empty transcription, retrying with raw audio")
            if os.path.exists(audio_path):
                if torchaudio.info(audio_path).sample_rate != 16000:
                    wav, sr = torchaudio.load(audio_path)
                    resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
                    wav = resampler(wav)
                    audio_path = os.path.join("outputs", "raw_resampled.wav")
                    torchaudio.save(audio_path, wav, 16000)
            result = transcribe_with_fallback(audio_path)
            text = result.get("text", "").strip()

        if "segments" in result:
            confidences = [seg.get("avg_logprob", 0) for seg in result["segments"]]
            logger.info(f"Segment confidences: {confidences}")

        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        cleaned_text = remove_repetition(text)
        return cleaned_text if cleaned_text else "No transcription could be generated.", detected_language

    except Exception as e:
        logger.error(f"Processing failed: {str(e)}")
        return f"Error: {str(e)}", detected_language
