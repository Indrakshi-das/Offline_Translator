import librosa
import soundfile as sf
import os
import torchaudio
from pydub import AudioSegment
from tempfile import NamedTemporaryFile
import io
import logging

logger = logging.getLogger(__name__)

def load_audio(path):
    try:
        audio, sr = sf.read(path)
        return audio, sr
    except Exception as e:
        logger.error(f"Failed to load audio {path}: {e}")
        raise

def save_wav(path, data, sr):
    try:
        sf.write(path, data, sr)
    except Exception as e:
        logger.error(f"Failed to save WAV {path}: {e}")
        raise

def convert_to_wav_if_needed(filepath):
    if filepath.endswith(".wav"):
        return filepath
    temp_wav = None
    try:
        audio = AudioSegment.from_file(filepath, format="mp3")
        temp_wav = NamedTemporaryFile(delete=False, suffix=".wav")
        audio.export(temp_wav.name, format="wav")
        return temp_wav.name
    except Exception as e:
        logger.error(f"MP3 to WAV conversion failed for {filepath}: {e}")
        raise
    finally:
        if temp_wav and os.path.exists(temp_wav.name):
            try:
                temp_wav.close()
            except Exception as e:
                logger.warning(f"Failed to close temp file {temp_wav.name}: {e}")

def convert_audio_to_wav(audio_data, input_format="wav"):
    temp_wav = None
    try:
        audio_file = io.BytesIO(audio_data)
        audio = AudioSegment.from_file(audio_file, format=input_format)
        temp_wav = NamedTemporaryFile(delete=False, suffix=".wav")
        audio.export(temp_wav.name, format="wav")
        return temp_wav.name
    except Exception as e:
        logger.error(f"Audio to WAV conversion failed: {e}")
        raise
    finally:
        if temp_wav and os.path.exists(temp_wav.name):
            try:
                temp_wav.close()
            except Exception as e:
                logger.warning(f"Failed to close temp file {temp_wav.name}: {e}")