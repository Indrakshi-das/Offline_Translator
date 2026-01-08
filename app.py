# # # # # # import streamlit as st
# # # # # # from translate_clean import process_clean_audio
# # # # # # from denoise_translate import process_noisy_audio
# # # # # # import os
# # # # # # import logging
# # # # # # import hashlib
# # # # # # import json
# # # # # # import pyttsx3
# # # # # # import time
# # # # # # from tempfile import NamedTemporaryFile
# # # # # # import base64

# # # # # # # Setup logging
# # # # # # logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
# # # # # #     logging.FileHandler('app.log'),  # Log to file for debugging
# # # # # #     logging.StreamHandler()  # Log to console for visibility
# # # # # # ])
# # # # # # logger = logging.getLogger(__name__)

# # # # # # # Path to store translation history
# # # # # # HISTORY_FILE = "translation_history.json"

# # # # # # # Language code to full name mapping
# # # # # # LANGUAGE_MAP = {
# # # # # #     "ur": "Urdu",
# # # # # #     "pa": "Punjabi",
# # # # # #     "hi": "Hindi",
# # # # # #     "hn": "Hindi",
# # # # # #     "te": "Telugu",
# # # # # #     "ta": "Tamil",
# # # # # #     "kn": "Kannada",
# # # # # #     "ml": "Malayalam",
# # # # # #     "bn": "Bengali",
# # # # # #     "gu": "Gujarati",
# # # # # #     "mr": "Marathi",
# # # # # #     "si": "Sinhala",
# # # # # #     "or": "Odia",
# # # # # #     "as": "Assamese",
# # # # # #     "kok": "Konkani",
# # # # # #     "dv": "Mahl",
# # # # # #     "jes": "Jeseri",
# # # # # #     "nic": "Nicobarese",
# # # # # #     "Unknown": "Unknown"
# # # # # # }

# # # # # # # Initialize session state
# # # # # # if 'logged_in' not in st.session_state:
# # # # # #     st.session_state['logged_in'] = False
# # # # # # if 'username' not in st.session_state:
# # # # # #     st.session_state['username'] = ""
# # # # # # if 'typewriter_displayed' not in st.session_state:
# # # # # #     st.session_state['typewriter_displayed'] = False
# # # # # # if 'last_uploaded_file_hash' not in st.session_state:
# # # # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # # # if 'translated_text' not in st.session_state:
# # # # # #     st.session_state['translated_text'] = None
# # # # # # if 'audio_output_path' not in st.session_state:
# # # # # #     st.session_state['audio_output_path'] = None
# # # # # # if 'detected_language' not in st.session_state:
# # # # # #     st.session_state['detected_language'] = None
# # # # # # if 'recorded_audio' not in st.session_state:
# # # # # #     st.session_state['recorded_audio'] = None
# # # # # # if 'translation_history' not in st.session_state:
# # # # # #     if os.path.exists(HISTORY_FILE):
# # # # # #         try:
# # # # # #             with open(HISTORY_FILE, "r", encoding="utf-8") as f:
# # # # # #                 st.session_state['translation_history'] = json.load(f)
# # # # # #         except Exception as e:
# # # # # #             logger.error(f"Failed to load translation history: {e}")
# # # # # #             st.session_state['translation_history'] = []
# # # # # #     else:
# # # # # #         st.session_state['translation_history'] = []
# # # # # # if 'audio_counter' not in st.session_state:
# # # # # #     st.session_state['audio_counter'] = len(st.session_state['translation_history'])
# # # # # # if 'download_file_path' not in st.session_state:
# # # # # #     st.session_state['download_file_path'] = None

# # # # # # USERS = {"admin": "admin"}

# # # # # # def apply_background():
# # # # # #     """Apply a background using CSS."""
# # # # # #     background_image_path = "image.png"
# # # # # #     try:
# # # # # #         with open(background_image_path, "rb") as image_file:
# # # # # #             encoded_string = base64.b64encode(image_file.read()).decode()
# # # # # #         st.markdown(
# # # # # #             f"""
# # # # # #             <style>
# # # # # #             .stApp {{
# # # # # #                 background-image: url("data:image/png;base64,{encoded_string}");
# # # # # #                 background-size: cover;
# # # # # #                 background-position: center;
# # # # # #                 background-repeat: no-repeat;
# # # # # #                 background-attachment: fixed;
# # # # # #                 position: fixed;
# # # # # #                 top: 0;
# # # # # #                 left: 0;
# # # # # #                 width: 100%;
# # # # # #                 height: 100%;
# # # # # #                 z-index: -1;
# # # # # #             }}
# # # # # #             </style>
# # # # # #             """,
# # # # # #             unsafe_allow_html=True
# # # # # #         )
# # # # # #     except FileNotFoundError:
# # # # # #         st.error("Background image 'image.png' not found.")

# # # # # # def display_logos():
# # # # # #     """Display three logos at the top."""
# # # # # #     logo_files = ["navy1.png", "navy2.png", "mii.png"]
# # # # # #     for logo in logo_files:
# # # # # #         if not os.path.exists(logo):
# # # # # #             st.error(f"Logo file '{logo}' not found.")
# # # # # #             return
# # # # # #     col1, col2, col3 = st.columns(3)
# # # # # #     with col1:
# # # # # #         st.image("navy1.png", width=110)
# # # # # #     with col2:
# # # # # #         st.image("navy2.png", width=95)
# # # # # #     with col3:
# # # # # #         st.image("mii.png", width=200)

# # # # # # def display_footer_logo():
# # # # # #     """Display logo at the bottom."""
# # # # # #     logo_path = "iema.png"
# # # # # #     if not os.path.exists(logo_path):
# # # # # #         st.error("Logo file 'iema.png' not found.")
# # # # # #         return
# # # # # #     st.markdown("<br><br>", unsafe_allow_html=True)
# # # # # #     st.image(logo_path, width=100, caption="")

# # # # # # def login():
# # # # # #     """Display login form."""
# # # # # #     apply_background()
# # # # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # # # #     display_logos()
# # # # # #     st.markdown("<h1 style='text-align: center; color: orange;'>Eva.AI Intercept</h1>", unsafe_allow_html=True)
# # # # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # # # #     with st.form("login_form"):
# # # # # #         username = st.text_input("Username")
# # # # # #         password = st.text_input("Password", type="password")
# # # # # #         login_btn = st.form_submit_button("Login")
# # # # # #     if login_btn:
# # # # # #         if username in USERS and USERS[username] == password:
# # # # # #             st.session_state['logged_in'] = True
# # # # # #             st.session_state['username'] = username
# # # # # #             st.success(f"Welcome, {username}!")
# # # # # #             st.rerun()
# # # # # #         else:
# # # # # #             st.error("Invalid username or password")
# # # # # #     display_footer_logo()
# # # # # #     st.markdown('</div>', unsafe_allow_html=True)

# # # # # # def logout():
# # # # # #     """Log out and clear session state."""
# # # # # #     st.session_state['logged_in'] = False
# # # # # #     st.session_state['username'] = ""
# # # # # #     st.session_state['typewriter_displayed'] = False
# # # # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # # #     st.session_state['translated_text'] = None
# # # # # #     st.session_state['audio_output_path'] = None
# # # # # #     st.session_state['detected_language'] = None
# # # # # #     st.session_state['recorded_audio'] = None
# # # # # #     st.session_state['download_file_path'] = None
# # # # # #     st.info("Logged out successfully")
# # # # # #     st.rerun()

# # # # # # def save_history_to_file():
# # # # # #     """Save translation history to JSON file."""
# # # # # #     try:
# # # # # #         with open(HISTORY_FILE, "w", encoding="utf-8") as f:
# # # # # #             json.dump(st.session_state['translation_history'], f, ensure_ascii=False, indent=2)
# # # # # #     except Exception as e:
# # # # # #         logger.error(f"Failed to save translation history: {e}")
# # # # # #         st.error(f"Failed to save translation history: {e}")

# # # # # # def get_full_language_name(lang_code):
# # # # # #     """Convert language code to full name."""
# # # # # #     return LANGUAGE_MAP.get(lang_code, "Unknown")

# # # # # # def add_to_history(audio_name, detected_language_code, translated_text):
# # # # # #     """Add translation entry to history."""
# # # # # #     detected_language = get_full_language_name(detected_language_code)
# # # # # #     st.session_state['translation_history'].append({
# # # # # #         "audio_name": audio_name,
# # # # # #         "detected_language": detected_language,
# # # # # #         "translated_text": translated_text
# # # # # #     })
# # # # # #     save_history_to_file()

# # # # # # def delete_history_entry(index):
# # # # # #     """Delete a history entry."""
# # # # # #     if 0 <= index < len(st.session_state['translation_history']):
# # # # # #         st.session_state['translation_history'].pop(index)
# # # # # #         st.session_state['audio_counter'] = len(st.session_state['translation_history'])
# # # # # #         save_history_to_file()
# # # # # #         st.rerun()

# # # # # # def display_history():
# # # # # #     """Display translation history in sidebar."""
# # # # # #     st.sidebar.title("Translation History")
# # # # # #     if not st.session_state['translation_history']:
# # # # # #         st.sidebar.write("No translations yet.")
# # # # # #         return
# # # # # #     for idx, entry in enumerate(st.session_state['translation_history']):
# # # # # #         with st.sidebar.expander(f"{entry['audio_name']}"):
# # # # # #             st.write(f"**Detected Language:** {entry['detected_language']}")
# # # # # #             st.write(f"**Translated Text:** {entry['translated_text']}")
# # # # # #             if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
# # # # # #                 delete_history_entry(idx)

# # # # # # def typewriter_effect(text, placeholder, delay=0.05):
# # # # # #     """Display text with typewriter effect."""
# # # # # #     lines = text.split('\n')
# # # # # #     current_text = ""
# # # # # #     for line in lines:
# # # # # #         for char in line:
# # # # # #             current_text += char
# # # # # #             placeholder.markdown(
# # # # # #                 f"""
# # # # # #                 <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # # #                     <h4 style="color: black;">Translated Text</h4>
# # # # # #                     <p style="color: black;">{current_text}</p>
# # # # # #                 </div>
# # # # # #                 """,
# # # # # #                 unsafe_allow_html=True
# # # # # #             )
# # # # # #             time.sleep(delay)
# # # # # #         current_text += "\n"
# # # # # #     return current_text

# # # # # # def text_to_speech(text, output_path):
# # # # # #     """Convert text to speech."""
# # # # # #     try:
# # # # # #         engine = pyttsx3.init()
# # # # # #         engine.setProperty('rate', 160)
# # # # # #         engine.save_to_file(text, output_path)
# # # # # #         engine.runAndWait()
# # # # # #         if not os.path.exists(output_path):
# # # # # #             raise FileNotFoundError(f"Audio file {output_path} was not created")
# # # # # #         logger.info(f"Audio file generated: {output_path}")
# # # # # #         return True
# # # # # #     except Exception as e:
# # # # # #         logger.error(f"Text-to-speech failed: {e}")
# # # # # #         st.error(f"Text-to-speech failed: {e}")
# # # # # #         return False

# # # # # # if not st.session_state['logged_in']:
# # # # # #     login()
# # # # # #     st.stop()

# # # # # # # Main UI
# # # # # # apply_background()
# # # # # # st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # # # # display_logos()
# # # # # # st.markdown("<h1 style='text-align: center; color: orange;'>Eva.AI Intercept</h1>", unsafe_allow_html=True)
# # # # # # st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # # # # st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # # # # st.markdown("""
# # # # # #     ### **_A Private Audio Translator_**
# # # # # #     ##### Developed for the Indian Navy to support secure, offline intelligence operations.
# # # # # #     *Ensures confidentiality* while translating **Urdu & Punjabi** to English — without internet.
# # # # # # """)
# # # # # # if st.button("Logout"):
# # # # # #     logout()

# # # # # # # Display history
# # # # # # display_history()

# # # # # # # Ensure uploads directory exists
# # # # # # os.makedirs("uploads", exist_ok=True)

# # # # # # # Audio input
# # # # # # st.markdown("<h4>Record Audio</h4>", unsafe_allow_html=True)
# # # # # # # Use a static key to prevent widget reset
# # # # # # recorded_audio = st.audio_input("Click to record audio", key="audio_input")

# # # # # # # Process recorded audio
# # # # # # if recorded_audio is not None:
# # # # # #     st.success("Audio recorded successfully!")
# # # # # #     # Store audio data in session state
# # # # # #     st.session_state['recorded_audio'] = recorded_audio.getvalue()
# # # # # #     logger.info("Audio recorded and stored in session state")

# # # # # # # Display translate button only if audio is recorded
# # # # # # if st.session_state['recorded_audio']:
# # # # # #     wav_path = None
# # # # # #     try:
# # # # # #         st.session_state['audio_counter'] += 1
# # # # # #         audio_name = f"History {st.session_state['audio_counter']}"
# # # # # #         file_hash = hashlib.md5(st.session_state['recorded_audio']).hexdigest()
# # # # # #         logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

# # # # # #         # Convert recorded audio to WAV
# # # # # #         from utils import convert_audio_to_wav
# # # # # #         wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
# # # # # #         logger.info(f"Converted recorded audio to WAV: {wav_path}")

# # # # # #         # Preview recorded audio
# # # # # #         st.audio(wav_path, format="audio/wav")
# # # # # #         logger.info("Displayed recorded audio preview")

# # # # # #         if st.button("Translate to English", key="translate_recorded"):
# # # # # #             st.info("Processing, please wait...")
# # # # # #             logger.info("Translate button clicked for recorded audio, Type: Clean")
# # # # # #             try:
# # # # # #                 # Process only as clean audio
# # # # # #                 logger.info("Processing clean audio")
# # # # # #                 translated_text, detected_language_code = process_clean_audio(wav_path)

# # # # # #                 logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
# # # # # #                 detected_language = get_full_language_name(detected_language_code)
# # # # # #                 st.session_state['translated_text'] = translated_text
# # # # # #                 st.session_state['detected_language'] = detected_language
# # # # # #                 st.session_state['last_uploaded_file_hash'] = file_hash
# # # # # #                 st.session_state['typewriter_displayed'] = False

# # # # # #                 # Add to history
# # # # # #                 add_to_history(audio_name, detected_language_code, translated_text)
# # # # # #                 logger.info(f"Added to history: {audio_name}")

# # # # # #                 # Remove previous audio file
# # # # # #                 if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]):
# # # # # #                     os.remove(st.session_state["audio_output_path"])
# # # # # #                     logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # # # #                 st.session_state["audio_output_path"] = None
# # # # # #             except Exception as e:
# # # # # #                 st.error(f"Error processing recorded audio: {str(e)}")
# # # # # #                 logger.error(f"Processing recorded audio failed: {str(e)}")
# # # # # #                 raise  # Re-raise to log full stack trace
# # # # # #     except Exception as e:
# # # # # #         st.error(f"Error preparing recorded audio: {str(e)}")
# # # # # #         logger.error(f"Preparation of recorded audio failed: {str(e)}")
# # # # # #     finally:
# # # # # #         if wav_path and os.path.exists(wav_path):
# # # # # #             try:
# # # # # #                 os.remove(wav_path)
# # # # # #                 logger.info(f"Cleaned up temp file: {wav_path}")
# # # # # #             except Exception as e:
# # # # # #                 logger.warning(f"Failed to remove temp file {wav_path}: {e}")
# # # # # #         # Reset recorded audio only after successful processing
# # # # # #         if st.session_state.get('translated_text'):
# # # # # #             st.session_state['recorded_audio'] = None
# # # # # #             logger.info("Reset recorded audio in session state")

# # # # # # # File upload
# # # # # # st.markdown("<h4>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
# # # # # # audio_type = st.radio("Choose audio type:", ("Clean", "Noisy"), key="audio_type_upload")
# # # # # # uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
# # # # # # st.markdown("<p>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

# # # # # # if uploaded_file is not None:
# # # # # #     file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()
# # # # # #     if st.session_state.get("last_uploaded_file_hash") != file_hash:
# # # # # #         file_path = None
# # # # # #         wav_path = None
# # # # # #         try:
# # # # # #             st.session_state['audio_counter'] += 1
# # # # # #             audio_name = f"History {st.session_state['audio_counter']}"
# # # # # #             file_size = len(uploaded_file.getvalue())
# # # # # #             if file_size > 100 * 1024 * 1024:  # 100 MB
# # # # # #                 st.error("File size exceeds 100 MB limit.")
# # # # # #                 st.stop()

# # # # # #             # Save and convert file
# # # # # #             from utils import convert_to_wav_if_needed
# # # # # #             file_path = os.path.join("uploads", uploaded_file.name)
# # # # # #             with open(file_path, "wb") as f:
# # # # # #                 f.write(uploaded_file.read())
# # # # # #             wav_path = convert_to_wav_if_needed(file_path)
# # # # # #             st.audio(wav_path)
# # # # # #             logger.info(f"Uploaded file saved and converted: {wav_path}")

# # # # # #             if st.button("Translate to English", key="translate_upload"):
# # # # # #                 st.info("Processing, please wait...")
# # # # # #                 logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
# # # # # #                 try:
# # # # # #                     if audio_type == "Clean":
# # # # # #                         translated_text, detected_language_code = process_clean_audio(wav_path)
# # # # # #                     else:
# # # # # #                         from denoise_translate import denoise_audio
# # # # # #                         denoised_path = denoise_audio(wav_path)
# # # # # #                         if os.path.exists(denoised_path):
# # # # # #                             st.subheader("Denoised Audio Preview")
# # # # # #                             st.audio(denoised_path)
# # # # # #                         else:
# # # # # #                             st.warning("Denoised audio file not found.")
# # # # # #                         translated_text, detected_language_code = process_noisy_audio(wav_path)

# # # # # #                     detected_language = get_full_language_name(detected_language_code)
# # # # # #                     st.session_state['translated_text'] = translated_text
# # # # # #                     st.session_state['detected_language'] = detected_language
# # # # # #                     st.session_state['last_uploaded_file_hash'] = file_hash
# # # # # #                     st.session_state['typewriter_displayed'] = False

# # # # # #                     # Add to history
# # # # # #                     add_to_history(audio_name, detected_language_code, translated_text)

# # # # # #                     # Remove previous audio file
# # # # # #                     if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]):
# # # # # #                         os.remove(st.session_state["audio_output_path"])
# # # # # #                     st.session_state["audio_output_path"] = None
# # # # # #                 except Exception as e:
# # # # # #                     st.error(f"Error: {str(e)}")
# # # # # #                     logger.error(f"Processing uploaded file failed: {str(e)}")
# # # # # #         finally:
# # # # # #             if file_path and os.path.exists(file_path):
# # # # # #                 try:
# # # # # #                     os.remove(file_path)
# # # # # #                     logger.info(f"Cleaned up temp file: {file_path}")
# # # # # #                 except Exception as e:
# # # # # #                     logger.warning(f"Failed to remove temp file {file_path}: {e}")
# # # # # #             if wav_path and os.path.exists(wav_path):
# # # # # #                 try:
# # # # # #                     os.remove(wav_path)
# # # # # #                     logger.info(f"Cleaned up temp file: {wav_path}")
# # # # # #                 except Exception as e:
# # # # # #                     logger.warning(f"Failed to remove temp file {wav_path}: {e}")

# # # # # # # Display results
# # # # # # if st.session_state.get("translated_text"):
# # # # # #     translated_text = st.session_state["translated_text"]
# # # # # #     detected_language = st.session_state["detected_language"]
# # # # # #     file_hash = st.session_state["last_uploaded_file_hash"]

# # # # # #     # Display detected language
# # # # # #     st.markdown(
# # # # # #         f"""
# # # # # #         <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # # #             <h4 style="color: black;">Detected Language</h4>
# # # # # #             <p style="color: black;">{detected_language}</p>
# # # # # #         </div>
# # # # # #         """,
# # # # # #         unsafe_allow_html=True
# # # # # #     )

# # # # # #     # Typewriter effect
# # # # # #     text_placeholder = st.empty()
# # # # # #     if not st.session_state["typewriter_displayed"]:
# # # # # #         typewriter_effect(translated_text, text_placeholder)
# # # # # #         st.session_state["typewriter_displayed"] = True
# # # # # #     else:
# # # # # #         text_placeholder.markdown(
# # # # # #             f"""
# # # # # #             <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # # #                 <h4 style="color: black;">Translated Text</h4>
# # # # # #                 <p style="color: black;">{translated_text}</p>
# # # # # #             </div>
# # # # # #             """,
# # # # # #             unsafe_allow_html=True
# # # # # #         )

# # # # # #     # Generate audio
# # # # # #     if st.session_state.get("audio_output_path") is None or not os.path.exists(st.session_state["audio_output_path"]):
# # # # # #         audio_output_path = f"output_{file_hash}.wav"
# # # # # #         with st.spinner("Generating speech..."):
# # # # # #             if text_to_speech(translated_text, audio_output_path):
# # # # # #                 st.session_state["audio_output_path"] = audio_output_path

# # # # # #     # Display audio
# # # # # #     if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
# # # # # #         try:
# # # # # #             st.audio(st.session_state["audio_output_path"], format="audio/wav")
# # # # # #         except Exception as e:
# # # # # #             st.error(f"Failed to load audio: {e}")
# # # # # #             logger.error(f"Audio playback failed: {e}")

# # # # # #     # Prepare download file
# # # # # #     text_file_name = f"translated_text_{file_hash}.txt"
# # # # # #     if st.session_state.get("download_file_path") != text_file_name:
# # # # # #         if not os.path.exists(text_file_name):
# # # # # #             with open(text_file_name, "w", encoding="utf-8") as f:
# # # # # #                 f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
# # # # # #         st.session_state["download_file_path"] = text_file_name

# # # # # #     # Download button
# # # # # #     if st.session_state["download_file_path"]:
# # # # # #         with open(st.session_state["download_file_path"], "rb") as f:
# # # # # #             st.download_button(
# # # # # #                 label="Download Translated Text",
# # # # # #                 data=f,
# # # # # #                 file_name="translated_text.txt",
# # # # # #                 mime="text/plain",
# # # # # #                 key=f"download_{file_hash}_static"
# # # # # #             )

# # # # # #     # Display debug logs
# # # # # #     log_file = "denoise.log"
# # # # # #     if os.path.exists(log_file):
# # # # # #         with open(log_file, 'r') as f:
# # # # # #             st.text_area("Debug Logs", f.read(), height=200)
# # # # # #     else:
# # # # # #         st.warning("No debug logs available.")

# # # # # # display_footer_logo()
# # # # # # st.markdown('</div>', unsafe_allow_html=True)






# # # # # # import streamlit as st
# # # # # # from translate_clean import process_clean_audio
# # # # # # from denoise_translate import process_noisy_audio
# # # # # # import os
# # # # # # import logging
# # # # # # import hashlib
# # # # # # import json
# # # # # # import pyttsx3
# # # # # # import time
# # # # # # from tempfile import NamedTemporaryFile
# # # # # # import base64
# # # # # # from user_management import user_management_page
# # # # # # import pandas as pd
# # # # # # import uuid
# # # # # # from datetime import datetime

# # # # # # # Setup logging
# # # # # # logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
# # # # # #     logging.FileHandler('app.log'),
# # # # # #     logging.StreamHandler()
# # # # # # ])
# # # # # # logger = logging.getLogger(__name__)

# # # # # # # Path to store user data
# # # # # # USER_DATA_FILE = "user_data.json"

# # # # # # # Language code to full name mapping
# # # # # # LANGUAGE_MAP = {
# # # # # #     "ur": "Urdu",
# # # # # #     "pa": "Punjabi",
# # # # # #     "hi": "Hindi",
# # # # # #     "hn": "Hindi",
# # # # # #     "te": "Telugu",
# # # # # #     "ta": "Tamil",
# # # # # #     "kn": "Kannada",
# # # # # #     "ml": "Malayalam",
# # # # # #     "bn": "Bengali",
# # # # # #     "gu": "Gujarati",
# # # # # #     "mr": "Marathi",
# # # # # #     "si": "Sinhala",
# # # # # #     "or": "Odia",
# # # # # #     "as": "Assamese",
# # # # # #     "kok": "Konkani",
# # # # # #     "dv": "Mahl",
# # # # # #     "jes": "Jeseri",
# # # # # #     "nic": "Nicobarese",
# # # # # #     "Unknown": "Unknown"
# # # # # # }

# # # # # # # Initialize session state
# # # # # # if 'logged_in' not in st.session_state:
# # # # # #     st.session_state['logged_in'] = False
# # # # # # if 'username' not in st.session_state:
# # # # # #     st.session_state['username'] = ""
# # # # # # if 'role' not in st.session_state:
# # # # # #     st.session_state['role'] = ""
# # # # # # if 'typewriter_displayed' not in st.session_state:
# # # # # #     st.session_state['typewriter_displayed'] = False
# # # # # # if 'last_uploaded_file_hash' not in st.session_state:
# # # # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # # # if 'translated_text' not in st.session_state:
# # # # # #     st.session_state['translated_text'] = None
# # # # # # if 'audio_output_path' not in st.session_state:
# # # # # #     st.session_state['audio_output_path'] = None
# # # # # # if 'detected_language' not in st.session_state:
# # # # # #     st.session_state['detected_language'] = None
# # # # # # if 'recorded_audio' not in st.session_state:
# # # # # #     st.session_state['recorded_audio'] = None
# # # # # # if 'audio_counter' not in st.session_state:
# # # # # #     st.session_state['audio_counter'] = 0
# # # # # # if 'download_file_path' not in st.session_state:
# # # # # #     st.session_state['download_file_path'] = None
# # # # # # if 'page' not in st.session_state:
# # # # # #     st.session_state['page'] = "login"

# # # # # # def apply_background():
# # # # # #     """Apply a background using CSS."""
# # # # # #     background_image_path = "image.png"
# # # # # #     try:
# # # # # #         with open(background_image_path, "rb") as image_file:
# # # # # #             encoded_string = base64.b64encode(image_file.read()).decode()
# # # # # #         st.markdown(
# # # # # #             f"""
# # # # # #             <style>
# # # # # #             .stApp {{
# # # # # #                 background-image: url("data:image/png;base64,{encoded_string}");
# # # # # #                 background-size: cover;
# # # # # #                 background-position: center;
# # # # # #                 background-repeat: no-repeat;
# # # # # #                 background-attachment: fixed;
# # # # # #                 position: fixed;
# # # # # #                 top: 0;
# # # # # #                 left: 0;
# # # # # #                 width: 100%;
# # # # # #                 height: 100%;
# # # # # #                 z-index: -1;
# # # # # #             }}
# # # # # #             </style>
# # # # # #             """,
# # # # # #             unsafe_allow_html=True
# # # # # #         )
# # # # # #     except FileNotFoundError:
# # # # # #         st.error("Background image 'image.png' not found.")

# # # # # # def display_logos():
# # # # # #     """Display three logos at the top."""
# # # # # #     logo_files = ["navy1.png", "navy2.png", "mii.png"]
# # # # # #     for logo in logo_files:
# # # # # #         if not os.path.exists(logo):
# # # # # #             st.error(f"Logo file '{logo}' not found.")
# # # # # #             return
# # # # # #     col1, col2, col3 = st.columns(3)
# # # # # #     with col1:
# # # # # #         st.image("navy1.png", width=110)
# # # # # #     with col2:
# # # # # #         st.image("navy2.png", width=95)
# # # # # #     with col3:
# # # # # #         st.image("mii.png", width=200)

# # # # # # def display_footer_logo():
# # # # # #     """Display logo at the bottom."""
# # # # # #     logo_path = "iema.png"
# # # # # #     if not os.path.exists(logo_path):
# # # # # #         st.error(f"Logo file 'iema.png' not found.")
# # # # # #         return
# # # # # #     st.markdown("<br><br>", unsafe_allow_html=True)
# # # # # #     st.image(logo_path, width=100, caption="")

# # # # # # def load_user_data():
# # # # # #     """Load user data from JSON file."""
# # # # # #     if os.path.exists(USER_DATA_FILE):
# # # # # #         try:
# # # # # #             with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
# # # # # #                 return json.load(f).get('users', {})
# # # # # #         except Exception as e:
# # # # # #             logger.error(f"Failed to load user data: {e}")
# # # # # #             return {"admin": {"password": "admin", "role": "admin", "history": []}}
# # # # # #     else:
# # # # # #         return {"admin": {"password": "admin", "role": "admin", "history": []}}

# # # # # # def save_user_data(users):
# # # # # #     """Save user data to JSON file."""
# # # # # #     try:
# # # # # #         with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
# # # # # #             json.dump({"users": users}, f, ensure_ascii=False, indent=2)
# # # # # #     except Exception as e:
# # # # # #         logger.error(f"Failed to save user data: {e}")
# # # # # #         st.error(f"Failed to save user data: {e}")

# # # # # # def login():
# # # # # #     """Display login form."""
# # # # # #     apply_background()
# # # # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # # # #     display_logos()
# # # # # #     st.markdown("<h1 style='text-align: center; color: orange;'>HimTatva Intercept</h1>", unsafe_allow_html=True)
# # # # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # # # #     with st.form("login_form"):
# # # # # #         username = st.text_input("Username")
# # # # # #         password = st.text_input("Password", type="password")
# # # # # #         login_btn = st.form_submit_button("Login")
# # # # # #     if login_btn:
# # # # # #         users = load_user_data()
# # # # # #         if username in users and users[username]["password"] == password:
# # # # # #             st.session_state['logged_in'] = True
# # # # # #             st.session_state['username'] = username
# # # # # #             st.session_state['role'] = users[username]["role"]
# # # # # #             st.session_state['page'] = "translator"
# # # # # #             st.session_state['audio_counter'] = len(users[username]["history"])
# # # # # #             st.success(f"Welcome, {username}!")
# # # # # #             st.rerun()
# # # # # #         else:
# # # # # #             st.error("Invalid username or password")
# # # # # #     display_footer_logo()
# # # # # #     st.markdown('</div>', unsafe_allow_html=True)

# # # # # # def logout():
# # # # # #     """Log out and clear session state."""
# # # # # #     st.session_state['logged_in'] = False
# # # # # #     st.session_state['username'] = ""
# # # # # #     st.session_state['role'] = ""
# # # # # #     st.session_state['typewriter_displayed'] = False
# # # # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # # #     st.session_state['translated_text'] = None
# # # # # #     st.session_state['audio_output_path'] = None
# # # # # #     st.session_state['detected_language'] = None
# # # # # #     st.session_state['recorded_audio'] = None
# # # # # #     st.session_state['download_file_path'] = None
# # # # # #     st.session_state['page'] = "login"
# # # # # #     st.info("Logged out successfully")
# # # # # #     st.rerun()

# # # # # # def get_full_language_name(lang_code):
# # # # # #     """Convert language code to full name."""
# # # # # #     return LANGUAGE_MAP.get(lang_code, "Unknown")

# # # # # # def add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path):
# # # # # #     """Add translation entry to user's history."""
# # # # # #     users = load_user_data()
# # # # # #     detected_language = get_full_language_name(detected_language_code)
# # # # # #     users[st.session_state['username']]["history"].append({
# # # # # #         "audio_name": audio_name,
# # # # # #         "detected_language": detected_language,
# # # # # #         "translated_text": translated_text,
# # # # # #         "tts_audio_path": tts_audio_path
# # # # # #     })
# # # # # #     save_user_data(users)
# # # # # #     logger.info(f"Added to history for user {st.session_state['username']}: {audio_name}")

# # # # # # def delete_history_entry(index):
# # # # # #     """Delete a history entry and its associated TTS audio."""
# # # # # #     users = load_user_data()
# # # # # #     history = users[st.session_state['username']]["history"]
# # # # # #     if 0 <= index < len(history):
# # # # # #         tts_audio_path = history[index]["tts_audio_path"]
# # # # # #         if tts_audio_path and os.path.exists(tts_audio_path):
# # # # # #             try:
# # # # # #                 os.remove(tts_audio_path)
# # # # # #                 logger.info(f"Removed TTS audio: {tts_audio_path}")
# # # # # #             except Exception as e:
# # # # # #                 logger.warning(f"Failed to remove TTS audio {tts_audio_path}: {e}")
# # # # # #         history.pop(index)
# # # # # #         st.session_state['audio_counter'] = len(history)
# # # # # #         save_user_data(users)
# # # # # #         st.rerun()

# # # # # # def display_history():
# # # # # #     """Display user's translation history in sidebar, most recent first."""
# # # # # #     st.sidebar.title("Translation History")
# # # # # #     users = load_user_data()
# # # # # #     history = users.get(st.session_state['username'], {}).get('history', [])
# # # # # #     if not history:
# # # # # #         st.sidebar.write("No translations yet.")
# # # # # #         return
# # # # # #     for idx, entry in enumerate(history[::-1]):  # Reverse the history list
# # # # # #         with st.sidebar.expander(f"{entry['audio_name']}"):
# # # # # #             if entry.get("tts_audio_path") and os.path.exists(entry["tts_audio_path"]):
# # # # # #                 st.audio(entry["tts_audio_path"], format="audio/wav")
# # # # # #             else:
# # # # # #                 st.warning("TTS audio not available.")
# # # # # #             st.write(f"**Detected Language:** {entry['detected_language']}")
# # # # # #             st.write(f"**Translated Text:** {entry['translated_text']}")
# # # # # #             # Map displayed index to original list index for deletion
# # # # # #             original_idx = len(history) - 1 - idx
# # # # # #             if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
# # # # # #                 delete_history_entry(original_idx)

# # # # # # def typewriter_effect(text, placeholder, delay=0.05):
# # # # # #     """Display text with typewriter effect."""
# # # # # #     lines = text.split('\n')
# # # # # #     current_text = ""
# # # # # #     for line in lines:
# # # # # #         for char in line:
# # # # # #             current_text += char
# # # # # #             placeholder.markdown(
# # # # # #                 f"""
# # # # # #                 <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # # #                     <h4 style="color: black;">Translated Text</h4>
# # # # # #                     <p style="color: black;">{current_text}</p>
# # # # # #                 </div>
# # # # # #                 """,
# # # # # #                 unsafe_allow_html=True
# # # # # #             )
# # # # # #             time.sleep(delay)
# # # # # #         current_text += "\n"
# # # # # #     return current_text

# # # # # # def text_to_speech(text, output_path):
# # # # # #     """Convert text to speech."""
# # # # # #     try:
# # # # # #         engine = pyttsx3.init()
# # # # # #         engine.setProperty('rate', 160)
# # # # # #         engine.save_to_file(text, output_path)
# # # # # #         engine.runAndWait()
# # # # # #         if not os.path.exists(output_path):
# # # # # #             raise FileNotFoundError(f"Audio file {output_path} was not created")
# # # # # #         logger.info(f"Audio file generated: {output_path}")
# # # # # #         return True
# # # # # #     except Exception as e:
# # # # # #         logger.error(f"Text-to-speech failed: {e}")
# # # # # #         st.error(f"Text-to-speech failed: {e}")
# # # # # #         return False

# # # # # # # Page navigation
# # # # # # if st.session_state['page'] == "login":
# # # # # #     login()
# # # # # # elif st.session_state['page'] == "user_management" and st.session_state.get('role') == "admin":
# # # # # #     user_management_page()
# # # # # # elif st.session_state['page'] == "translator" and st.session_state['logged_in']:
# # # # # #     # Main UI
# # # # # #     apply_background()
# # # # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # # # #     display_logos()
# # # # # #     st.markdown("<h1 style='text-align: center; color: orange;'>HimTatva Intercept</h1>", unsafe_allow_html=True)
# # # # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # # # #     st.markdown("""
# # # # # #         ### **_A Private Audio Translator_**
# # # # # #         ##### Developed for the Indian Navy to support secure, offline intelligence operations.
# # # # # #         *Ensures confidentiality* while translating **Urdu & Punjabi** to English — without internet.
# # # # # #     """)

# # # # # #     # Sidebar navigation
# # # # # #     st.sidebar.title(f"Welcome, {st.session_state['username']}")
# # # # # #     if st.session_state['role'] == "admin":
# # # # # #         if st.sidebar.button("User Management"):
# # # # # #             st.session_state['page'] = "user_management"
# # # # # #             st.rerun()
# # # # # #     if st.sidebar.button("Logout"):
# # # # # #         logout()

# # # # # #     # Display history
# # # # # #     display_history()

# # # # # #     # Ensure uploads directory exists
# # # # # #     os.makedirs("uploads", exist_ok=True)
# # # # # #     os.makedirs("tts_audio", exist_ok=True)

# # # # # #     # Audio input
# # # # # #     st.markdown("<h4>Record Audio</h4>", unsafe_allow_html=True)
# # # # # #     recorded_audio = st.audio_input("Click to record audio", key="audio_input")

# # # # # #     # Process recorded audio
# # # # # #     if recorded_audio is not None:
# # # # # #         st.success("Audio recorded successfully!")
# # # # # #         st.session_state['recorded_audio'] = recorded_audio.getvalue()
# # # # # #         logger.info("Audio recorded and stored in session state")

# # # # # #     # Display translate button only if audio is recorded
# # # # # #     if st.session_state['recorded_audio']:
# # # # # #         wav_path = None
# # # # # #         try:
# # # # # #             st.session_state['audio_counter'] += 1
# # # # # #             audio_name = f"recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
# # # # # #             file_hash = hashlib.md5(st.session_state['recorded_audio']).hexdigest()
# # # # # #             logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

# # # # # #             # Convert recorded audio to WAV
# # # # # #             from utils import convert_audio_to_wav
# # # # # #             wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
# # # # # #             logger.info(f"Converted recorded audio to WAV: {wav_path}")

# # # # # #             # Preview recorded audio
# # # # # #             st.audio(wav_path, format="audio/wav")
# # # # # #             logger.info("Displayed recorded audio preview")

# # # # # #             if st.button("Translate to English", key="translate_recorded"):
# # # # # #                 st.info("Processing, please wait...")
# # # # # #                 logger.info("Translate button clicked for recorded audio, Type: Clean")
# # # # # #                 try:
# # # # # #                     logger.info("Processing clean audio")
# # # # # #                     translated_text, detected_language_code = process_clean_audio(wav_path)
# # # # # #                     logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
# # # # # #                     detected_language = get_full_language_name(detected_language_code)
# # # # # #                     st.session_state['translated_text'] = translated_text
# # # # # #                     st.session_state['detected_language'] = detected_language
# # # # # #                     st.session_state['last_uploaded_file_hash'] = file_hash
# # # # # #                     st.session_state['typewriter_displayed'] = False

# # # # # #                     # Generate TTS audio
# # # # # #                     tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# # # # # #                     if text_to_speech(translated_text, tts_audio_path):
# # # # # #                         st.session_state['audio_output_path'] = tts_audio_path

# # # # # #                     # Add to history
# # # # # #                     add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)
# # # # # #                     logger.info(f"Added to history: {audio_name}")

# # # # # #                     # Remove previous audio file
# # # # # #                     if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# # # # # #                         os.remove(st.session_state["audio_output_path"])
# # # # # #                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # # # #                 except Exception as e:
# # # # # #                     st.error(f"Error processing recorded audio: {str(e)}")
# # # # # #                     logger.error(f"Processing recorded audio failed: {str(e)}")
# # # # # #                     raise
# # # # # #         except Exception as e:
# # # # # #             st.error(f"Error preparing recorded audio: {str(e)}")
# # # # # #             logger.error(f"Preparation of recorded audio failed: {str(e)}")
# # # # # #         finally:
# # # # # #             if wav_path and os.path.exists(wav_path):
# # # # # #                 try:
# # # # # #                     os.remove(wav_path)
# # # # # #                     logger.info(f"Cleaned up temp file: {wav_path}")
# # # # # #                 except Exception as e:
# # # # # #                     logger.warning(f"Failed to remove temp file {wav_path}: {e}")
# # # # # #             if st.session_state.get('translated_text'):
# # # # # #                 st.session_state['recorded_audio'] = None
# # # # # #                 logger.info("Reset recorded audio in session state")

# # # # # #     # File upload
# # # # # #     st.markdown("<h4>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
# # # # # #     audio_type = st.radio("Choose audio type:", ("Clean", "Noisy"), key="audio_type_upload")
# # # # # #     uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
# # # # # #     st.markdown("<p>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

# # # # # #     if uploaded_file is not None:
# # # # # #         file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()
# # # # # #         if st.session_state.get("last_uploaded_file_hash") != file_hash:
# # # # # #             file_path = None
# # # # # #             wav_path = None
# # # # # #             try:
# # # # # #                 st.session_state['audio_counter'] += 1
# # # # # #                 audio_name = uploaded_file.name
# # # # # #                 file_size = len(uploaded_file.getvalue())
# # # # # #                 if file_size > 100 * 1024 * 1024:
# # # # # #                     st.error("File size exceeds 100 MB limit.")
# # # # # #                     st.stop()

# # # # # #                 # Save and convert file
# # # # # #                 from utils import convert_to_wav_if_needed
# # # # # #                 file_path = os.path.join("uploads", uploaded_file.name)
# # # # # #                 with open(file_path, "wb") as f:
# # # # # #                     f.write(uploaded_file.read())
# # # # # #                 wav_path = convert_to_wav_if_needed(file_path)
# # # # # #                 st.audio(wav_path)
# # # # # #                 logger.info(f"Uploaded file saved and converted: {wav_path}")

# # # # # #                 if st.button("Translate to English", key="translate_upload"):
# # # # # #                     st.info("Processing, please wait...")
# # # # # #                     logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
# # # # # #                     try:
# # # # # #                         if audio_type == "Clean":
# # # # # #                             translated_text, detected_language_code = process_clean_audio(wav_path)
# # # # # #                         else:
# # # # # #                             from denoise_translate import denoise_audio
# # # # # #                             denoised_path = denoise_audio(wav_path)
# # # # # #                             if os.path.exists(denoised_path):
# # # # # #                                 st.subheader("Denoised Audio Preview")
# # # # # #                                 st.audio(denoised_path)
# # # # # #                             else:
# # # # # #                                 st.warning("Denoised audio file not found.")
# # # # # #                             translated_text, detected_language_code = process_noisy_audio(wav_path)

# # # # # #                         detected_language = get_full_language_name(detected_language_code)
# # # # # #                         st.session_state['translated_text'] = translated_text
# # # # # #                         st.session_state['detected_language'] = detected_language
# # # # # #                         st.session_state['last_uploaded_file_hash'] = file_hash
# # # # # #                         st.session_state['typewriter_displayed'] = False

# # # # # #                         # Generate TTS audio
# # # # # #                         tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# # # # # #                         if text_to_speech(translated_text, tts_audio_path):
# # # # # #                             st.session_state['audio_output_path'] = tts_audio_path

# # # # # #                         # Add to history
# # # # # #                         add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)

# # # # # #                         # Remove previous audio file
# # # # # #                         if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# # # # # #                             os.remove(st.session_state["audio_output_path"])
# # # # # #                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # # # #                     except Exception as e:
# # # # # #                         st.error(f"Error: {str(e)}")
# # # # # #                         logger.error(f"Processing uploaded file failed: {str(e)}")
# # # # # #             finally:
# # # # # #                 if file_path and os.path.exists(file_path):
# # # # # #                     try:
# # # # # #                         os.remove(file_path)
# # # # # #                         logger.info(f"Cleaned up temp file: {file_path}")
# # # # # #                     except Exception as e:
# # # # # #                         logger.warning(f"Failed to remove temp file {file_path}: {e}")
# # # # # #                 if wav_path and os.path.exists(wav_path):
# # # # # #                     try:
# # # # # #                         os.remove(wav_path)
# # # # # #                         logger.info(f"Cleaned up temp file: {wav_path}")
# # # # # #                     except Exception as e:
# # # # # #                         logger.warning(f"Failed to remove temp file {wav_path}: {e}")

# # # # # #     # Display results
# # # # # #     if st.session_state.get("translated_text"):
# # # # # #         translated_text = st.session_state["translated_text"]
# # # # # #         detected_language = st.session_state["detected_language"]
# # # # # #         file_hash = st.session_state["last_uploaded_file_hash"]

# # # # # #         # Display detected language
# # # # # #         st.markdown(
# # # # # #             f"""
# # # # # #             <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # # #                 <h4 style="color: black;">Detected Language</h4>
# # # # # #                 <p style="color: black;">{detected_language}</p>
# # # # # #             </div>
# # # # # #             """,
# # # # # #             unsafe_allow_html=True
# # # # # #         )

# # # # # #         # Typewriter effect
# # # # # #         text_placeholder = st.empty()
# # # # # #         if not st.session_state["typewriter_displayed"]:
# # # # # #             typewriter_effect(translated_text, text_placeholder)
# # # # # #             st.session_state["typewriter_displayed"] = True
# # # # # #         else:
# # # # # #             text_placeholder.markdown(
# # # # # #                 f"""
# # # # # #                 <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # # #                     <h4 style="color: black;">Translated Text</h4>
# # # # # #                     <p style="color: black;">{translated_text}</p>
# # # # # #                 </div>
# # # # # #                 """,
# # # # # #                 unsafe_allow_html=True
# # # # # #             )

# # # # # #         # Display audio
# # # # # #         if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
# # # # # #             try:
# # # # # #                 st.audio(st.session_state["audio_output_path"], format="audio/wav")
# # # # # #             except Exception as e:
# # # # # #                 st.error(f"Failed to load audio: {e}")
# # # # # #                 logger.error(f"Audio playback failed: {e}")

# # # # # #         # Prepare download file
# # # # # #         text_file_name = f"translated_text_{file_hash}.txt"
# # # # # #         if st.session_state.get("download_file_path") != text_file_name:
# # # # # #             if not os.path.exists(text_file_name):
# # # # # #                 with open(text_file_name, "w", encoding="utf-8") as f:
# # # # # #                     f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
# # # # # #             st.session_state["download_file_path"] = text_file_name

# # # # # #         # Download button
# # # # # #         if st.session_state["download_file_path"]:
# # # # # #             with open(st.session_state["download_file_path"], "rb") as f:
# # # # # #                 st.download_button(
# # # # # #                     label="Download Translated Text",
# # # # # #                     data=f,
# # # # # #                     file_name="translated_text.txt",
# # # # # #                     mime="text/plain",
# # # # # #                     key=f"download_{file_hash}_static"
# # # # # #                 )

# # # # # #         # Display debug logs
# # # # # #         log_file = "denoise.log"
# # # # # #         if os.path.exists(log_file):
# # # # # #             with open(log_file, 'r') as f:
# # # # # #                 st.text_area("Debug Logs", f.read(), height=200)
# # # # # #         else:
# # # # # #             st.warning("No debug logs available.")

# # # # # #     display_footer_logo()
# # # # # #     st.markdown('</div>', unsafe_allow_html=True)
# # # # # # else:
# # # # # #     st.session_state['page'] = "login"
# # # # # #     st.rerun()







# # # # # import streamlit as st
# # # # # from translate_clean import process_clean_audio
# # # # # from denoise_translate import process_noisy_audio
# # # # # import os
# # # # # import logging
# # # # # import hashlib
# # # # # import json
# # # # # import pyttsx3
# # # # # import time
# # # # # from tempfile import NamedTemporaryFile
# # # # # import base64
# # # # # from user_management import user_management_page
# # # # # import pandas as pd
# # # # # import uuid
# # # # # from datetime import datetime

# # # # # # Setup logging
# # # # # logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
# # # # #     logging.FileHandler('app.log'),
# # # # #     logging.StreamHandler()
# # # # # ])
# # # # # logger = logging.getLogger(__name__)

# # # # # # Path to store user data
# # # # # USER_DATA_FILE = "user_data.json"

# # # # # # Language code to full name mapping
# # # # # LANGUAGE_MAP = {
# # # # #     "ur": "Urdu",
# # # # #     "pa": "Punjabi",
# # # # #     "hi": "Hindi",
# # # # #     "hn": "Hindi",
# # # # #     "te": "Telugu",
# # # # #     "ta": "Tamil",
# # # # #     "kn": "Kannada",
# # # # #     "ml": "Malayalam",
# # # # #     "bn": "Bengali",
# # # # #     "gu": "Gujarati",
# # # # #     "mr": "Marathi",
# # # # #     "si": "Sinhala",
# # # # #     "or": "Odia",
# # # # #     "as": "Assamese",
# # # # #     "kok": "Konkani",
# # # # #     "dv": "Mahl",
# # # # #     "jes": "Jeseri",
# # # # #     "nic": "Nicobarese",
# # # # #     "Unknown": "Unknown"
# # # # # }

# # # # # # Initialize session state
# # # # # if 'logged_in' not in st.session_state:
# # # # #     st.session_state['logged_in'] = False
# # # # # if 'username' not in st.session_state:
# # # # #     st.session_state['username'] = ""
# # # # # if 'role' not in st.session_state:
# # # # #     st.session_state['role'] = ""
# # # # # if 'typewriter_displayed' not in st.session_state:
# # # # #     st.session_state['typewriter_displayed'] = False
# # # # # if 'last_uploaded_file_hash' not in st.session_state:
# # # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # # if 'translated_text' not in st.session_state:
# # # # #     st.session_state['translated_text'] = None
# # # # # if 'audio_output_path' not in st.session_state:
# # # # #     st.session_state['audio_output_path'] = None
# # # # # if 'detected_language' not in st.session_state:
# # # # #     st.session_state['detected_language'] = None
# # # # # if 'recorded_audio' not in st.session_state:
# # # # #     st.session_state['recorded_audio'] = None
# # # # # if 'audio_counter' not in st.session_state:
# # # # #     st.session_state['audio_counter'] = 0
# # # # # if 'download_file_path' not in st.session_state:
# # # # #     st.session_state['download_file_path'] = None
# # # # # if 'page' not in st.session_state:
# # # # #     st.session_state['page'] = "login"

# # # # # def apply_background():
# # # # #     """Apply a background using CSS."""
# # # # #     background_image_path = "image.png"
# # # # #     try:
# # # # #         with open(background_image_path, "rb") as image_file:
# # # # #             encoded_string = base64.b64encode(image_file.read()).decode()
# # # # #         st.markdown(
# # # # #             f"""
# # # # #             <style>
# # # # #             .stApp {{
# # # # #                 background-image: url("data:image/png;base64,{encoded_string}");
# # # # #                 background-size: cover;
# # # # #                 background-position: center;
# # # # #                 background-repeat: no-repeat;
# # # # #                 background-attachment: fixed;
# # # # #                 position: fixed;
# # # # #                 top: 0;
# # # # #                 left: 0;
# # # # #                 width: 100%;
# # # # #                 height: 100%;
# # # # #                 z-index: -1;
# # # # #             }}
# # # # #             </style>
# # # # #             """,
# # # # #             unsafe_allow_html=True
# # # # #         )
# # # # #     except FileNotFoundError:
# # # # #         st.error("Background image 'image.png' not found.")

# # # # # def display_logos():
# # # # #     """Display three logos at the top."""
# # # # #     logo_files = ["navy1.png", "navy2.png", "mii.png"]
# # # # #     for logo in logo_files:
# # # # #         if not os.path.exists(logo):
# # # # #             st.error(f"Logo file '{logo}' not found.")
# # # # #             return
# # # # #     col1, col2, col3 = st.columns(3)
# # # # #     with col1:
# # # # #         st.image("navy1.png", width=110)
# # # # #     with col2:
# # # # #         st.image("navy2.png", width=95)
# # # # #     with col3:
# # # # #         st.image("mii.png", width=200)

# # # # # def display_footer_logo():
# # # # #     """Display logo at the bottom."""
# # # # #     logo_path = "iema.png"
# # # # #     if not os.path.exists(logo_path):
# # # # #         st.error(f"Logo file 'iema.png' not found.")
# # # # #         return
# # # # #     st.markdown("<br><br>", unsafe_allow_html=True)
# # # # #     st.image(logo_path, width=100, caption="")

# # # # # def load_user_data():
# # # # #     """Load user data from JSON file."""
# # # # #     if os.path.exists(USER_DATA_FILE):
# # # # #         try:
# # # # #             with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
# # # # #                 return json.load(f).get('users', {})
# # # # #         except Exception as e:
# # # # #             logger.error(f"Failed to load user data: {e}")
# # # # #             return {"admin": {"password": "admin", "role": "admin", "history": []}}
# # # # #     else:
# # # # #         return {"admin": {"password": "admin", "role": "admin", "history": []}}

# # # # # def save_user_data(users):
# # # # #     """Save user data to JSON file."""
# # # # #     try:
# # # # #         with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
# # # # #             json.dump({"users": users}, f, ensure_ascii=False, indent=2)
# # # # #     except Exception as e:
# # # # #         logger.error(f"Failed to save user data: {e}")
# # # # #         st.error(f"Failed to save user data: {e}")

# # # # # def login():
# # # # #     """Display login form."""
# # # # #     apply_background()
# # # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # # #     display_logos()
# # # # #     st.markdown("<h1 style='text-align: center; color: orange;'>HimTatva Intercept</h1>", unsafe_allow_html=True)
# # # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # # #     with st.form("login_form"):
# # # # #         username = st.text_input("Username")
# # # # #         password = st.text_input("Password", type="password")
# # # # #         login_btn = st.form_submit_button("Login")
# # # # #     if login_btn:
# # # # #         users = load_user_data()
# # # # #         if username in users and users[username]["password"] == password:
# # # # #             st.session_state['logged_in'] = True
# # # # #             st.session_state['username'] = username
# # # # #             st.session_state['role'] = users[username]["role"]
# # # # #             st.session_state['page'] = "translator"
# # # # #             st.session_state['audio_counter'] = len(users[username]["history"])
# # # # #             st.success(f"Welcome, {username}!")
# # # # #             st.rerun()
# # # # #         else:
# # # # #             st.error("Invalid username or password")
# # # # #     display_footer_logo()
# # # # #     st.markdown('</div>', unsafe_allow_html=True)

# # # # # def logout():
# # # # #     """Log out and clear session state."""
# # # # #     st.session_state['logged_in'] = False
# # # # #     st.session_state['username'] = ""
# # # # #     st.session_state['role'] = ""
# # # # #     st.session_state['typewriter_displayed'] = False
# # # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # #     st.session_state['translated_text'] = None
# # # # #     st.session_state['audio_output_path'] = None
# # # # #     st.session_state['detected_language'] = None
# # # # #     st.session_state['recorded_audio'] = None
# # # # #     st.session_state['download_file_path'] = None
# # # # #     st.session_state['page'] = "login"
# # # # #     st.info("Logged out successfully")
# # # # #     st.rerun()

# # # # # def get_full_language_name(lang_code):
# # # # #     """Convert language code to full name."""
# # # # #     return LANGUAGE_MAP.get(lang_code, "Unknown")

# # # # # def add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path):
# # # # #     """Add translation entry to user's history."""
# # # # #     users = load_user_data()
# # # # #     detected_language = get_full_language_name(detected_language_code)
# # # # #     users[st.session_state['username']]["history"].append({
# # # # #         "audio_name": audio_name,
# # # # #         "detected_language": detected_language,
# # # # #         "translated_text": translated_text,
# # # # #         "tts_audio_path": tts_audio_path
# # # # #     })
# # # # #     save_user_data(users)
# # # # #     logger.info(f"Added to history for user {st.session_state['username']}: {audio_name}")

# # # # # def delete_history_entry(index):
# # # # #     """Delete a history entry and its associated TTS audio."""
# # # # #     users = load_user_data()
# # # # #     history = users[st.session_state['username']]["history"]
# # # # #     if 0 <= index < len(history):
# # # # #         tts_audio_path = history[index]["tts_audio_path"]
# # # # #         if tts_audio_path and os.path.exists(tts_audio_path):
# # # # #             try:
# # # # #                 os.remove(tts_audio_path)
# # # # #                 logger.info(f"Removed TTS audio: {tts_audio_path}")
# # # # #             except Exception as e:
# # # # #                 logger.warning(f"Failed to remove TTS audio {tts_audio_path}: {e}")
# # # # #         history.pop(index)
# # # # #         st.session_state['audio_counter'] = len(history)
# # # # #         save_user_data(users)
# # # # #         st.rerun()

# # # # # def display_history():
# # # # #     """Display user's translation history in sidebar, most recent first."""
# # # # #     st.sidebar.title("Translation History")
# # # # #     users = load_user_data()
# # # # #     history = users.get(st.session_state['username'], {}).get('history', [])
# # # # #     if not history:
# # # # #         st.sidebar.info("No translations yet.")
# # # # #         return
# # # # #     for idx, entry in enumerate(history[::-1]):  # Reverse the history list
# # # # #         with st.sidebar.expander(f"{entry['audio_name']}"):
# # # # #             if entry.get("tts_audio_path") and os.path.exists(entry["tts_audio_path"]):
# # # # #                 st.audio(entry["tts_audio_path"], format="audio/wav")
# # # # #             else:
# # # # #                 st.warning("TTS audio not available.")
# # # # #             st.write(f"**Detected Language:** {entry['detected_language']}")
# # # # #             st.write(f"**Translated Text:** {entry['translated_text']}")
# # # # #             # Map displayed index to original list index for deletion
# # # # #             original_idx = len(history) - 1 - idx
# # # # #             if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
# # # # #                 delete_history_entry(original_idx)

# # # # # def typewriter_effect(text, placeholder, delay=0.05):
# # # # #     """Display text with typewriter effect."""
# # # # #     lines = text.split('\n')
# # # # #     current_text = ""
# # # # #     for line in lines:
# # # # #         for char in line:
# # # # #             current_text += char
# # # # #             placeholder.markdown(
# # # # #                 f"""
# # # # #                 <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # #                     <h4 style="color: black;">Translated Text</h4>
# # # # #                     <p style="color: black;">{current_text}</p>
# # # # #                 </div>
# # # # #                 """,
# # # # #                 unsafe_allow_html=True
# # # # #             )
# # # # #             time.sleep(delay)
# # # # #         current_text += "\n"
# # # # #     return current_text

# # # # # def text_to_speech(text, output_path):
# # # # #     """Convert text to speech."""
# # # # #     try:
# # # # #         engine = pyttsx3.init()
# # # # #         engine.setProperty('rate', 160)
# # # # #         engine.save_to_file(text, output_path)
# # # # #         engine.runAndWait()
# # # # #         if not os.path.exists(output_path):
# # # # #             raise FileNotFoundError(f"Audio file {output_path} was not created")
# # # # #         logger.info(f"Audio file generated: {output_path}")
# # # # #         return True
# # # # #     except Exception as e:
# # # # #         logger.error(f"Text-to-speech failed: {e}")
# # # # #         st.error(f"Text-to-speech failed: {e}")
# # # # #         return False

# # # # # # Page navigation
# # # # # if st.session_state['page'] == "login":
# # # # #     login()
# # # # # elif st.session_state['page'] == "user_management" and st.session_state.get('role') == "admin":
# # # # #     user_management_page()
# # # # # elif st.session_state['page'] == "translator" and st.session_state['logged_in']:
# # # # #     # Main UI
# # # # #     apply_background()
# # # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # # #     display_logos()
# # # # #     st.markdown("<h1 style='text-align: center; color: orange;'>HimTatva Intercept</h1>", unsafe_allow_html=True)
# # # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # # #     st.markdown("""
# # # # #         ### **_A Private Audio Translator_**
# # # # #         ##### Developed for the Indian Navy to support secure, offline intelligence operations.
# # # # #         *Ensures confidentiality* while translating **Urdu, Punjabi, and Telugu** to English — without internet.
# # # # #     """)

# # # # #     # Sidebar navigation
# # # # #     st.sidebar.title(f"Welcome, {st.session_state['username']}")
# # # # #     if st.session_state['role'] == "admin":
# # # # #         if st.sidebar.button("User Management"):
# # # # #             st.session_state['page'] = "user_management"
# # # # #             st.rerun()
# # # # #     if st.sidebar.button("Logout"):
# # # # #         logout()

# # # # #     # Display history
# # # # #     display_history()

# # # # #     # Ensure uploads directory exists
# # # # #     os.makedirs("uploads", exist_ok=True)
# # # # #     os.makedirs("tts_audio", exist_ok=True)

# # # # #     # Audio input
# # # # #     st.markdown("<h4>Record Audio</h4>", unsafe_allow_html=True)
# # # # #     recorded_audio = st.audio_input("Click to record audio", key="audio_input")

# # # # #     # Process recorded audio
# # # # #     if recorded_audio is not None:
# # # # #         st.success("Audio recorded successfully!")
# # # # #         st.session_state['recorded_audio'] = recorded_audio.getvalue()
# # # # #         logger.info("Audio recorded and stored in session state")

# # # # #     # Display translate button only if audio is recorded
# # # # #     if st.session_state['recorded_audio']:
# # # # #         wav_path = None
# # # # #         try:
# # # # #             st.session_state['audio_counter'] += 1
# # # # #             audio_name = f"recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
# # # # #             file_hash = hashlib.md5(st.session_state['recorded_audio']).hexdigest()
# # # # #             logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

# # # # #             # Convert recorded audio to WAV
# # # # #             from utils import convert_audio_to_wav
# # # # #             wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
# # # # #             logger.info(f"Converted recorded audio to WAV: {wav_path}")

# # # # #             # Preview recorded audio
# # # # #             st.audio(wav_path, format="audio/wav")
# # # # #             logger.info("Displayed recorded audio preview")

# # # # #             if st.button("Translate to English", key="translate_recorded"):
# # # # #                 st.info("Processing, please wait...")
# # # # #                 logger.info("Translate button clicked for recorded audio, Type: Clean")
# # # # #                 try:
# # # # #                     logger.info("Processing clean audio")
# # # # #                     translated_text, detected_language_code = process_clean_audio(wav_path)
# # # # #                     logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
# # # # #                     detected_language = get_full_language_name(detected_language_code)
# # # # #                     st.session_state['translated_text'] = translated_text
# # # # #                     st.session_state['detected_language'] = detected_language
# # # # #                     st.session_state['last_uploaded_file_hash'] = file_hash
# # # # #                     st.session_state['typewriter_displayed'] = False

# # # # #                     # Generate TTS audio
# # # # #                     tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# # # # #                     if text_to_speech(translated_text, tts_audio_path):
# # # # #                         st.session_state['audio_output_path'] = tts_audio_path

# # # # #                     # Add to history
# # # # #                     add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)
# # # # #                     logger.info(f"Added to history: {audio_name}")

# # # # #                     # Remove previous audio file
# # # # #                     if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["error_output_path"] != tts_audio_path:
# # # # #                         os.remove(st.session_state["audio_output_path"])
# # # # #                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # # #                 except Exception as e:
# # # # #                     st.error(f"Error processing recorded audio: {str(e)}")
# # # # #                     logger.error(f"Processing recorded audio failed: {str(e)}")
# # # # #                     raise
# # # # #         except Exception as e:
# # # # #             st.error(f"Error preparing recorded audio: {str(e)}")
# # # # #             logger.error(f"Preparation of recorded audio failed: {str(e)}")
# # # # #         finally:
# # # # #             if wav_path and os.path.exists(wav_path):
# # # # #                 try:
# # # # #                     os.remove(wav_path)
# # # # #                     logger.info(f"Cleaned up temp file: {wav_path}")
# # # # #                 except Exception as e:
# # # # #                     logger.warning(f"Failed to remove temp file {wav_path}: {e}")
# # # # #             if st.session_state.get('translated_text'):
# # # # #                 st.session_state['recorded_audio'] = None
# # # # #                 logger.info("Reset recorded audio in session state")

# # # # #     # File upload
# # # # #     st.markdown("<h4>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
# # # # #     audio_type = st.radio("Choose audio type:", ("Clean", "Noisy"), key="audio_type_upload")
# # # # #     uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
# # # # #     st.markdown("<p>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

# # # # #     if uploaded_file is not None:
# # # # #         file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()
# # # # #         if st.session_state.get("last_uploaded_file_hash") != file_hash:
# # # # #             file_path = None
# # # # #             wav_path = None
# # # # #             try:
# # # # #                 st.session_state['audio_counter'] += 1
# # # # #                 audio_name = uploaded_file.name
# # # # #                 file_size = len(uploaded_file.getvalue())
# # # # #                 if file_size > 100 * 1024 * 1024:
# # # # #                     st.error("File size exceeds 100 MB limit.")
# # # # #                     st.stop()

# # # # #                 # Save and convert file
# # # # #                 from utils import convert_to_wav_if_needed
# # # # #                 file_path = os.path.join("uploads", uploaded_file.name)
# # # # #                 with open(file_path, "wb") as f:
# # # # #                     f.write(uploaded_file.read())
# # # # #                 wav_path = convert_to_wav_if_needed(file_path)
# # # # #                 st.audio(wav_path)
# # # # #                 logger.info(f"Uploaded file saved and converted: {wav_path}")

# # # # #                 if st.button("Translate to English", key="translate_upload"):
# # # # #                     st.info("Processing, please wait...")
# # # # #                     logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
# # # # #                     try:
# # # # #                         if audio_type == "Clean":
# # # # #                             translated_text, detected_language_code = process_clean_audio(wav_path)
# # # # #                         else:
# # # # #                             from denoise_translate import denoise_audio
# # # # #                             denoised_path = denoise_audio(wav_path)
# # # # #                             if os.path.exists(denoised_path):
# # # # #                                 st.subheader("Denoised Audio Preview")
# # # # #                                 st.audio(denoised_path)
# # # # #                             else:
# # # # #                                 st.warning("Denoised audio file not found.")
# # # # #                             translated_text, detected_language_code = process_noisy_audio(wav_path)

# # # # #                         detected_language = get_full_language_name(detected_language_code)
# # # # #                         st.session_state['translated_text'] = translated_text
# # # # #                         st.session_state['detected_language'] = detected_language
# # # # #                         st.session_state['last_uploaded_file_hash'] = file_hash
# # # # #                         st.session_state['typewriter_displayed'] = False

# # # # #                         # Generate TTS audio
# # # # #                         tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# # # # #                         if text_to_speech(translated_text, tts_audio_path):
# # # # #                             st.session_state['audio_output_path'] = tts_audio_path

# # # # #                         # Add to history
# # # # #                         add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)

# # # # #                         # Remove previous audio file
# # # # #                         if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# # # # #                             os.remove(st.session_state["audio_output_path"])
# # # # #                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # # #                     except Exception as e:
# # # # #                         st.error(f"Error: {str(e)}")
# # # # #                         logger.error(f"Processing uploaded file failed: {str(e)}")
# # # # #             finally:
# # # # #                 if file_path and os.path.exists(file_path):
# # # # #                     try:
# # # # #                         os.remove(file_path)
# # # # #                         logger.info(f"Cleaned up temp file: {file_path}")
# # # # #                     except Exception as e:
# # # # #                         logger.warning(f"Failed to remove temp file {file_path}: {e}")
# # # # #                 if wav_path and os.path.exists(wav_path):
# # # # #                     try:
# # # # #                         os.remove(wav_path)
# # # # #                         logger.info(f"Cleaned up temp file: {wav_path}")
# # # # #                     except Exception as e:
# # # # #                         logger.warning(f"Failed to remove temp file {wav_path}: {e}")

# # # # #     # Display results
# # # # #     if st.session_state.get("translated_text"):
# # # # #         translated_text = st.session_state["translated_text"]
# # # # #         detected_language = st.session_state["detected_language"]
# # # # #         file_hash = st.session_state["last_uploaded_file_hash"]

# # # # #         # Display detected language
# # # # #         st.markdown(
# # # # #             f"""
# # # # #             <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # #                 <h4 style="color: black;">Detected Language</h4>
# # # # #                 <p style="color: black;">{detected_language}</p>
# # # # #             </div>
# # # # #             """,
# # # # #             unsafe_allow_html=True
# # # # #         )

# # # # #         # Typewriter effect
# # # # #         text_placeholder = st.empty()
# # # # #         if not st.session_state["typewriter_displayed"]:
# # # # #             typewriter_effect(translated_text, text_placeholder)
# # # # #             st.session_state["typewriter_displayed"] = True
# # # # #         else:
# # # # #             text_placeholder.markdown(
# # # # #                 f"""
# # # # #                 <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # # #                     <h4 style="color: black;">Translated Text</h4>
# # # # #                     <p style="color: black;">{translated_text}</p>
# # # # #                 </div>
# # # # #                 """,
# # # # #                 unsafe_allow_html=True
# # # # #             )

# # # # #         # Display audio
# # # # #         if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
# # # # #             try:
# # # # #                 st.audio(st.session_state["audio_output_path"], format="audio/wav")
# # # # #             except Exception as e:
# # # # #                 st.error(f"Failed to load audio: {e}")
# # # # #                 logger.error(f"Audio playback failed: {e}")

# # # # #         # Prepare download file
# # # # #         text_file_name = f"translated_text_{file_hash}.txt"
# # # # #         if st.session_state.get("download_file_path") != text_file_name:
# # # # #             if not os.path.exists(text_file_name):
# # # # #                 with open(text_file_name, "w", encoding="utf-8") as f:
# # # # #                     f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
# # # # #             st.session_state["download_file_path"] = text_file_name

# # # # #         # Download button
# # # # #         if st.session_state["download_file_path"]:
# # # # #             with open(st.session_state["download_file_path"], "rb") as f:
# # # # #                 st.download_button(
# # # # #                     label="Download Translated Text",
# # # # #                     data=f,
# # # # #                     file_name="translated_text.txt",
# # # # #                     mime="text/plain",
# # # # #                     key=f"download_{file_hash}_static"
# # # # #                 )

# # # # #         # Display debug logs
# # # # #         log_file = "denoise.log"
# # # # #         if os.path.exists(log_file):
# # # # #             with open(log_file, 'r') as f:
# # # # #                 st.text_area("Debug Logs", f.read(), height=200)
# # # # #         else:
# # # # #             st.warning("No debug logs available.")

# # # # #     display_footer_logo()
# # # # #     st.markdown('</div>', unsafe_allow_html=True)
# # # # # else:
# # # # #     st.session_state['page'] = "login"
# # # # #     st.rerun()






# # # # import streamlit as st
# # # # import whisper
# # # # import torch
# # # # from translate_clean import translate_clean_audio
# # # # from denoise_translate import process_noisy_audio
# # # # import os
# # # # import logging
# # # # import hashlib
# # # # import json
# # # # import pyttsx3
# # # # from tempfile import NamedTemporaryFile
# # # # import base64
# # # # from user_management import user_management_page
# # # # import pandas as pd
# # # # import uuid
# # # # from datetime import datetime
# # # # import atexit
# # # # import gc

# # # # # Setup logging
# # # # logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
# # # #     logging.FileHandler('app.log'),
# # # #     logging.StreamHandler()
# # # # ])
# # # # logger = logging.getLogger(__name__)

# # # # # Path to store user data
# # # # USER_DATA_FILE = "user_data.json"

# # # # # Language code to full name mapping
# # # # LANGUAGE_MAP = {
# # # #     "ur": "Urdu",
# # # #     "pa": "Punjabi",
# # # #     "hi": "Hindi",
# # # #     "hn": "Hindi",
# # # #     "te": "Telugu",
# # # #     "ta": "Tamil",
# # # #     "kn": "Kannada",
# # # #     "ml": "Malayalam",
# # # #     "bn": "Bengali",
# # # #     "gu": "Gujarati",
# # # #     "mr": "Marathi",
# # # #     "si": "Sinhala",
# # # #     "or": "Odia",
# # # #     "as": "Assamese",
# # # #     "kok": "Konkani",
# # # #     "dv": "Mahl",
# # # #     "jes": "Jeseri",
# # # #     "nic": "Nicobarese",
# # # #     "Unknown": "Unknown"
# # # # }

# # # # # Initialize session state
# # # # if 'logged_in' not in st.session_state:
# # # #     st.session_state['logged_in'] = False
# # # # if 'username' not in st.session_state:
# # # #     st.session_state['username'] = ""
# # # # if 'role' not in st.session_state:
# # # #     st.session_state['role'] = ""
# # # # if 'last_uploaded_file_hash' not in st.session_state:
# # # #     st.session_state['last_uploaded_file_hash'] = None
# # # # if 'translated_text' not in st.session_state:
# # # #     st.session_state['translated_text'] = None
# # # # if 'audio_output_path' not in st.session_state:
# # # #     st.session_state['audio_output_path'] = None
# # # # if 'detected_language' not in st.session_state:
# # # #     st.session_state['detected_language'] = None
# # # # if 'recorded_audio' not in st.session_state:
# # # #     st.session_state['recorded_audio'] = None
# # # # if 'audio_counter' not in st.session_state:
# # # #     st.session_state['audio_counter'] = 0
# # # # if 'download_file_path' not in st.session_state:
# # # #     st.session_state['download_file_path'] = None
# # # # if 'page' not in st.session_state:
# # # #     st.session_state['page'] = "login"
# # # # if 'whisper_model' not in st.session_state:
# # # #     logger.info("Loading Whisper model...")
# # # #     st.session_state['whisper_model'] = whisper.load_model("medium")
# # # #     logger.info("Whisper model loaded successfully")

# # # # # Cleanup function to release model and GPU memory
# # # # def cleanup():
# # # #     if 'whisper_model' in st.session_state:
# # # #         logger.info("Cleaning up Whisper model...")
# # # #         del st.session_state['whisper_model']
# # # #         torch.cuda.empty_cache()
# # # #         gc.collect()
# # # #         logger.info("Whisper model cleanup complete")

# # # # # Register cleanup at exit
# # # # atexit.register(cleanup)

# # # # def apply_background():
# # # #     """Apply a background using CSS."""
# # # #     background_image_path = "image.png"
# # # #     try:
# # # #         with open(background_image_path, "rb") as image_file:
# # # #             encoded_string = base64.b64encode(image_file.read()).decode()
# # # #         st.markdown(
# # # #             f"""
# # # #             <style>
# # # #             .stApp {{
# # # #                 background-image: url("data:image/png;base64,{encoded_string}");
# # # #                 background-size: cover;
# # # #                 background-position: center;
# # # #                 background-repeat: no-repeat;
# # # #                 background-attachment: fixed;
# # # #                 position: fixed;
# # # #                 top: 0;
# # # #                 left: 0;
# # # #                 width: 100%;
# # # #                 height: 100%;
# # # #                 z-index: -1;
# # # #             }}
# # # #             </style>
# # # #             """,
# # # #             unsafe_allow_html=True
# # # #         )
# # # #     except FileNotFoundError:
# # # #         st.error("Background image 'image.png' not found.")

# # # # def display_logos():
# # # #     """Display three logos at the top."""
# # # #     logo_files = ["navy1.png", "navy2.png", "mii.png"]
# # # #     for logo in logo_files:
# # # #         if not os.path.exists(logo):
# # # #             st.error(f"Logo file '{logo}' not found.")
# # # #             return
# # # #     col1, col2, col3 = st.columns(3)
# # # #     with col1:
# # # #         st.image("navy1.png", width=110)
# # # #     with col2:
# # # #         st.image("navy2.png", width=95)
# # # #     with col3:
# # # #         st.image("mii.png", width=200)

# # # # def display_footer_logo():
# # # #     """Display logo at the bottom."""
# # # #     logo_path = "iema.png"
# # # #     if not os.path.exists(logo_path):
# # # #         st.error(f"Logo file 'iema.png' not found.")
# # # #         return
# # # #     st.markdown("<br><br>", unsafe_allow_html=True)
# # # #     st.image(logo_path, width=100, caption="")

# # # # def load_user_data():
# # # #     """Load user data from JSON file."""
# # # #     if os.path.exists(USER_DATA_FILE):
# # # #         try:
# # # #             with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
# # # #                 return json.load(f).get('users', {})
# # # #         except Exception as e:
# # # #             logger.error(f"Failed to load user data: {e}")
# # # #             return {"admin": {"password": "admin", "role": "admin", "history": []}}
# # # #     else:
# # # #         return {"admin": {"password": "admin", "role": "admin", "history": []}}

# # # # def save_user_data(users):
# # # #     """Save user data to JSON file."""
# # # #     try:
# # # #         with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
# # # #             json.dump({"users": users}, f, ensure_ascii=False, indent=2)
# # # #     except Exception as e:
# # # #         logger.error(f"Failed to save user data: {e}")
# # # #         st.error(f"Failed to save user data: {e}")

# # # # def login():
# # # #     """Display login form."""
# # # #     apply_background()
# # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # #     display_logos()
# # # #     st.markdown("<h1 style='text-align: center; color: orange;'>HimTatva Intercept</h1>", unsafe_allow_html=True)
# # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # #     with st.form("login_form"):
# # # #         username = st.text_input("Username")
# # # #         password = st.text_input("Password", type="password")
# # # #         login_btn = st.form_submit_button("Login")
# # # #     if login_btn:
# # # #         users = load_user_data()
# # # #         if username in users and users[username]["password"] == password:
# # # #             st.session_state['logged_in'] = True
# # # #             st.session_state['username'] = username
# # # #             st.session_state['role'] = users[username]["role"]
# # # #             st.session_state['page'] = "translator"
# # # #             st.session_state['audio_counter'] = len(users[username]["history"])
# # # #             st.success(f"Welcome, {username}!")
# # # #             st.rerun()
# # # #         else:
# # # #             st.error("Invalid username or password")
# # # #     display_footer_logo()
# # # #     st.markdown('</div>', unsafe_allow_html=True)

# # # # def logout():
# # # #     """Log out and clear session state."""
# # # #     st.session_state['logged_in'] = False
# # # #     st.session_state['username'] = ""
# # # #     st.session_state['role'] = ""
# # # #     st.session_state['last_uploaded_file_hash'] = None
# # # #     st.session_state['translated_text'] = None
# # # #     st.session_state['audio_output_path'] = None
# # # #     st.session_state['detected_language'] = None
# # # #     st.session_state['recorded_audio'] = None
# # # #     st.session_state['download_file_path'] = None
# # # #     st.session_state['page'] = "login"
# # # #     st.info("Logged out successfully")
# # # #     st.rerun()

# # # # def get_full_language_name(lang_code):
# # # #     """Convert language code to full name."""
# # # #     return LANGUAGE_MAP.get(lang_code, "Unknown")

# # # # def add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path):
# # # #     """Add translation entry to user's history."""
# # # #     users = load_user_data()
# # # #     detected_language = get_full_language_name(detected_language_code)
# # # #     users[st.session_state['username']]["history"].append({
# # # #         "audio_name": audio_name,
# # # #         "detected_language": detected_language,
# # # #         "translated_text": translated_text,
# # # #         "tts_audio_path": tts_audio_path
# # # #     })
# # # #     save_user_data(users)
# # # #     logger.info(f"Added to history for user {st.session_state['username']}: {audio_name}")

# # # # def delete_history_entry(index):
# # # #     """Delete a history entry and its associated TTS audio."""
# # # #     users = load_user_data()
# # # #     history = users[st.session_state['username']]["history"]
# # # #     if 0 <= index < len(history):
# # # #         tts_audio_path = history[index]["tts_audio_path"]
# # # #         if tts_audio_path and os.path.exists(tts_audio_path):
# # # #             try:
# # # #                 os.remove(tts_audio_path)
# # # #                 logger.info(f"Removed TTS audio: {tts_audio_path}")
# # # #             except Exception as e:
# # # #                 logger.warning(f"Failed to remove TTS audio {tts_audio_path}: {e}")
# # # #         history.pop(index)
# # # #         st.session_state['audio_counter'] = len(history)
# # # #         save_user_data(users)
# # # #         st.rerun()

# # # # def display_history():
# # # #     """Display user's translation history in sidebar, most recent first."""
# # # #     st.sidebar.title("Translation History")
# # # #     users = load_user_data()
# # # #     history = users.get(st.session_state['username'], {}).get('history', [])
# # # #     if not history:
# # # #         st.sidebar.info("No translations yet.")
# # # #         return
# # # #     for idx, entry in enumerate(history[::-1]):  # Reverse the history list
# # # #         with st.sidebar.expander(f"{entry['audio_name']}"):
# # # #             if entry.get("tts_audio_path") and os.path.exists(entry["tts_audio_path"]):
# # # #                 st.audio(entry["tts_audio_path"], format="audio/wav")
# # # #             else:
# # # #                 st.warning("TTS audio not available.")
# # # #             st.write(f"**Detected Language:** {entry['detected_language']}")
# # # #             st.write(f"**Translated Text:** {entry['translated_text']}")
# # # #             # Map displayed index to original list index for deletion
# # # #             original_idx = len(history) - 1 - idx
# # # #             if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
# # # #                 delete_history_entry(original_idx)

# # # # def text_to_speech(text, output_path):
# # # #     """Convert text to speech."""
# # # #     try:
# # # #         engine = pyttsx3.init()
# # # #         engine.setProperty('rate', 160)
# # # #         engine.save_to_file(text, output_path)
# # # #         engine.runAndWait()
# # # #         if not os.path.exists(output_path):
# # # #             raise FileNotFoundError(f"Audio file {output_path} was not created")
# # # #         logger.info(f"Audio file generated: {output_path}")
# # # #         return True
# # # #     except Exception as e:
# # # #         logger.error(f"Text-to-speech failed: {e}")
# # # #         st.error(f"Text-to-speech failed: {e}")
# # # #         return False

# # # # # Page navigation
# # # # if st.session_state['page'] == "login":
# # # #     login()
# # # # elif st.session_state['page'] == "user_management" and st.session_state.get('role') == "admin":
# # # #     user_management_page()
# # # # elif st.session_state['page'] == "translator" and st.session_state['logged_in']:
# # # #     # Main UI
# # # #     apply_background()
# # # #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# # # #     display_logos()
# # # #     st.markdown("<h1 style='text-align: center; color: orange;'>HimTatva Intercept</h1>", unsafe_allow_html=True)
# # # #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# # # #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# # # #     st.markdown("""
# # # #         ### **_A Private Audio Translator_**
# # # #         ##### Developed for the Indian Navy to support secure, offline intelligence operations.
# # # #         *Ensures confidentiality* while translating **Urdu, Punjabi, and Telugu** to English — without internet.
# # # #     """)

# # # #     # Sidebar navigation
# # # #     st.sidebar.title(f"Welcome, {st.session_state['username']}")
# # # #     if st.session_state['role'] == "admin":
# # # #         if st.sidebar.button("User Management"):
# # # #             st.session_state['page'] = "user_management"
# # # #             st.rerun()
# # # #     if st.sidebar.button("Logout"):
# # # #         logout()

# # # #     # Display history
# # # #     display_history()

# # # #     # Ensure uploads directory exists
# # # #     os.makedirs("uploads", exist_ok=True)
# # # #     os.makedirs("tts_audio", exist_ok=True)

# # # #     # Audio input
# # # #     st.markdown("<h4>Record Audio</h4>", unsafe_allow_html=True)
# # # #     recorded_audio = st.audio_input("Click to record audio", key="audio_input")

# # # #     # Process recorded audio
# # # #     if recorded_audio is not None:
# # # #         st.success("Audio recorded successfully!")
# # # #         st.session_state['recorded_audio'] = recorded_audio.getvalue()
# # # #         logger.info("Audio recorded and stored in session state")

# # # #     # Display translate button only if audio is recorded
# # # #     if st.session_state['recorded_audio']:
# # # #         wav_path = None
# # # #         try:
# # # #             st.session_state['audio_counter'] += 1
# # # #             audio_name = f"recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
# # # #             file_hash = hashlib.md5(st.session_state['recorded_audio']).hexdigest()
# # # #             logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

# # # #             # Convert recorded audio to WAV
# # # #             from utils import convert_audio_to_wav
# # # #             wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
# # # #             logger.info(f"Converted recorded audio to WAV: {wav_path}")

# # # #             # Preview recorded audio
# # # #             st.audio(wav_path, format="audio/wav")
# # # #             logger.info("Displayed recorded audio preview")

# # # #             if st.button("Translate to English", key="translate_recorded"):
# # # #                 st.info("Processing, please wait...")
# # # #                 logger.info("Translate button clicked for recorded audio, Type: Clean")
# # # #                 try:
# # # #                     logger.info("Processing clean audio")
# # # #                     translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
# # # #                     if error:
# # # #                         st.error(error)
# # # #                         logger.error(f"Clean audio processing failed: {error}")
# # # #                         raise Exception(error)
# # # #                     logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
# # # #                     detected_language = get_full_language_name(detected_language_code)
# # # #                     st.session_state['translated_text'] = translated_text
# # # #                     st.session_state['detected_language'] = detected_language
# # # #                     st.session_state['last_uploaded_file_hash'] = file_hash

# # # #                     # Generate TTS audio
# # # #                     tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# # # #                     if text_to_speech(translated_text, tts_audio_path):
# # # #                         st.session_state['audio_output_path'] = tts_audio_path

# # # #                     # Add to history
# # # #                     add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)
# # # #                     logger.info(f"Added to history: {audio_name}")

# # # #                     # Remove previous audio file
# # # #                     if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# # # #                         os.remove(st.session_state["audio_output_path"])
# # # #                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # #                 except Exception as e:
# # # #                     st.error(f"Error processing recorded audio: {str(e)}")
# # # #                     logger.error(f"Processing recorded audio failed: {str(e)}")
# # # #                     raise
# # # #         except Exception as e:
# # # #             st.error(f"Error preparing recorded audio: {str(e)}")
# # # #             logger.error(f"Preparation of recorded audio failed: {str(e)}")
# # # #         finally:
# # # #             if wav_path and os.path.exists(wav_path):
# # # #                 try:
# # # #                     os.remove(wav_path)
# # # #                     logger.info(f"Cleaned up temp file: {wav_path}")
# # # #                 except Exception as e:
# # # #                     logger.warning(f"Failed to remove temp file {wav_path}: {e}")
# # # #             if st.session_state.get('translated_text'):
# # # #                 st.session_state['recorded_audio'] = None
# # # #                 logger.info("Reset recorded audio in session state")

# # # #     # File upload
# # # #     st.markdown("<h4>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
# # # #     audio_type = st.radio("Choose audio type:", ("Clean", "Noisy"), key="audio_type_upload")
# # # #     uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
# # # #     st.markdown("<p>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

# # # #     if uploaded_file is not None:
# # # #         file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()
# # # #         if st.session_state.get("last_uploaded_file_hash") != file_hash:
# # # #             file_path = None
# # # #             wav_path = None
# # # #             try:
# # # #                 st.session_state['audio_counter'] += 1
# # # #                 audio_name = uploaded_file.name
# # # #                 file_size = len(uploaded_file.getvalue())
# # # #                 if file_size > 100 * 1024 * 1024:
# # # #                     st.error("File size exceeds 100 MB limit.")
# # # #                     st.stop()

# # # #                 # Save and convert file
# # # #                 from utils import convert_to_wav_if_needed
# # # #                 file_path = os.path.join("uploads", uploaded_file.name)
# # # #                 with open(file_path, "wb") as f:
# # # #                     f.write(uploaded_file.read())
# # # #                 wav_path = convert_to_wav_if_needed(file_path)
# # # #                 st.audio(wav_path)
# # # #                 logger.info(f"Uploaded file saved and converted: {wav_path}")

# # # #                 if st.button("Translate to English", key="translate_upload"):
# # # #                     st.info("Processing, please wait...")
# # # #                     logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
# # # #                     try:
# # # #                         if audio_type == "Clean":
# # # #                             translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
# # # #                             if error:
# # # #                                 st.error(error)
# # # #                                 logger.error(f"Clean audio processing failed: {error}")
# # # #                                 raise Exception(error)
# # # #                         else:
# # # #                             from denoise_translate import denoise_audio
# # # #                             denoised_path = denoise_audio(wav_path)
# # # #                             if os.path.exists(denoised_path):
# # # #                                 st.subheader("Denoised Audio Preview")
# # # #                                 st.audio(denoised_path)
# # # #                             else:
# # # #                                 st.warning("Denoised audio file not found.")
# # # #                             translated_text, detected_language_code = process_noisy_audio(wav_path)

# # # #                         detected_language = get_full_language_name(detected_language_code)
# # # #                         st.session_state['translated_text'] = translated_text
# # # #                         st.session_state['detected_language'] = detected_language
# # # #                         st.session_state['last_uploaded_file_hash'] = file_hash

# # # #                         # Generate TTS audio
# # # #                         tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# # # #                         if text_to_speech(translated_text, tts_audio_path):
# # # #                             st.session_state['audio_output_path'] = tts_audio_path

# # # #                         # Add to history
# # # #                         add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)

# # # #                         # Remove previous audio file
# # # #                         if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# # # #                             os.remove(st.session_state["audio_output_path"])
# # # #                             logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# # # #                     except Exception as e:
# # # #                         st.error(f"Error: {str(e)}")
# # # #                         logger.error(f"Processing uploaded file failed: {str(e)}")
# # # #             finally:
# # # #                 if file_path and os.path.exists(file_path):
# # # #                     try:
# # # #                         os.remove(file_path)
# # # #                         logger.info(f"Cleaned up temp file: {file_path}")
# # # #                     except Exception as e:
# # # #                         logger.warning(f"Failed to remove temp file {file_path}: {e}")
# # # #                 if wav_path and os.path.exists(wav_path):
# # # #                     try:
# # # #                         os.remove(wav_path)
# # # #                         logger.info(f"Cleaned up temp file: {wav_path}")
# # # #                     except Exception as e:
# # # #                         logger.warning(f"Failed to remove temp file {wav_path}: {e}")

# # # #     # Display results
# # # #     if st.session_state.get("translated_text"):
# # # #         translated_text = st.session_state["translated_text"]
# # # #         detected_language = st.session_state["detected_language"]
# # # #         file_hash = st.session_state["last_uploaded_file_hash"]

# # # #         # Display detected language
# # # #         st.markdown(
# # # #             f"""
# # # #             <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # #                 <h4 style="color: black;">Detected Language</h4>
# # # #                 <p style="color: black;">{detected_language}</p>
# # # #             </div>
# # # #             """,
# # # #             unsafe_allow_html=True
# # # #         )

# # # #         # Display translated text
# # # #         st.markdown(
# # # #             f"""
# # # #             <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# # # #                 <h4 style="color: black;">Translated Text</h4>
# # # #                 <p style="color: black;">{translated_text}</p>
# # # #             </div>
# # # #             """,
# # # #             unsafe_allow_html=True
# # # #         )

# # # #         # Display audio
# # # #         if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
# # # #             try:
# # # #                 st.audio(st.session_state["audio_output_path"], format="audio/wav")
# # # #             except Exception as e:
# # # #                 st.error(f"Failed to load audio: {e}")
# # # #                 logger.error(f"Audio playback failed: {e}")

# # # #         # Prepare download file
# # # #         text_file_name = f"translated_text_{file_hash}.txt"
# # # #         if st.session_state.get("download_file_path") != text_file_name:
# # # #             if not os.path.exists(text_file_name):
# # # #                 with open(text_file_name, "w", encoding="utf-8") as f:
# # # #                     f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
# # # #             st.session_state["download_file_path"] = text_file_name

# # # #         # Download button
# # # #         if st.session_state["download_file_path"]:
# # # #             with open(st.session_state["download_file_path"], "rb") as f:
# # # #                 st.download_button(
# # # #                     label="Download Translated Text",
# # # #                     data=f,
# # # #                     file_name="translated_text.txt",
# # # #                     mime="text/plain",
# # # #                     key=f"download_{file_hash}_static"
# # # #                 )

# # # #         # Display debug logs
# # # #         # log_file = "denoise.log"
# # # #         # if os.path.exists(log_file):
# # # #         #     with open(log_file, 'r') as f:
# # # #         #         st.text_area("Debug Logs", f.read(), height=200)
# # # #         # else:
# # # #         #     st.warning("No debug logs available.")

# # # #     display_footer_logo()
# # # #     st.markdown('</div>', unsafe_allow_html=True)
# # # # else:
# # # #     st.session_state['page'] = "login"
# # # #     st.rerun()
















# # import streamlit as st
# # import whisper
# # import torch
# # import torchaudio
# # import torchaudio.transforms as T
# # import noisereduce as nr
# # from scipy.signal import butter, lfilter
# # import numpy as np
# # from translate_clean import translate_clean_audio
# # from denoise_hindi_urdu import process_noisy_audio as process_hindi_urdu, denoise_audio as denoise_audio_hindi_urdu
# # from denoise_english_punjabi import process_noisy_audio as process_english_punjabi
# # from denoise_tamil import process_noisy_audio as process_tamil
# # import os
# # import logging
# # import hashlib
# # import json
# # import pyttsx3
# # from tempfile import NamedTemporaryFile
# # import base64
# # from user_management import user_management_page
# # import pandas as pd
# # from datetime import datetime
# # import atexit
# # import gc

# # # Setup logging
# # logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
# #     logging.FileHandler('app.log'),
# #     logging.StreamHandler()
# # ])
# # logger = logging.getLogger(__name__)

# # # Path to store user data
# # USER_DATA_FILE = "user_data.json"

# # # Language code to full name mapping
# # LANGUAGE_MAP = {
# #     "ur": "Urdu",
# #     "pa": "Punjabi",
# #     "hi": "Hindi",
# #     "en": "English",
# #     "ta": "Tamil",
# #     "as": "Assamese",
# #     "bn": "Bengali",
# #     "Unknown": "Unknown"
# # }

# # # Initialize session state
# # if 'logged_in' not in st.session_state:
# #     st.session_state['logged_in'] = False
# # if 'username' not in st.session_state:
# #     st.session_state['username'] = ""
# # if 'role' not in st.session_state:
# #     st.session_state['role'] = ""
# # if 'last_uploaded_file_hash' not in st.session_state:
# #     st.session_state['last_uploaded_file_hash'] = None
# # if 'translated_text' not in st.session_state:
# #     st.session_state['translated_text'] = None
# # if 'audio_output_path' not in st.session_state:
# #     st.session_state['audio_output_path'] = None
# # if 'detected_language' not in st.session_state:
# #     st.session_state['detected_language'] = None
# # if 'recorded_audio' not in st.session_state:
# #     st.session_state['recorded_audio'] = None
# # if 'audio_counter' not in st.session_state:
# #     st.session_state['audio_counter'] = 0
# # if 'download_file_path' not in st.session_state:
# #     st.session_state['download_file_path'] = None
# # if 'page' not in st.session_state:
# #     st.session_state['page'] = "login"
# # if 'whisper_model' not in st.session_state:
# #     logger.info("Loading Whisper model...")
# #     st.session_state['whisper_model'] = whisper.load_model("medium")
# #     logger.info("Whisper model loaded successfully")
# # if 'processing' not in st.session_state:
# #     st.session_state['processing'] = False

# # # Cleanup function to release model and GPU memory
# # def cleanup():
# #     if 'whisper_model' in st.session_state:
# #         logger.info("Cleaning up Whisper model...")
# #         del st.session_state['whisper_model']
# #         torch.cuda.empty_cache()
# #         gc.collect()
# #         logger.info("Whisper model cleanup complete")

# # # Register cleanup at exit
# # atexit.register(cleanup)

# # def normalize_audio(wav):
# #     """Normalize audio to [-1, 1] range."""
# #     max_val = torch.max(torch.abs(wav))
# #     return wav / max_val if max_val > 0 else wav

# # def bandpass_filter(wav_np, sr, lowcut=80.0, highcut=8000.0):
# #     """Bandpass filter to isolate speech frequencies."""
# #     nyq = 0.5 * sr
# #     b, a = butter(4, [lowcut / nyq, highcut / nyq], btype='band')
# #     return lfilter(b, a, wav_np)

# # def denoise_audio(audio_path):
# #     """Denoise audio using VAD, bandpass filtering, and noisereduce."""
# #     try:
# #         logger.info(f"Loading audio from {audio_path}")
# #         wav, sr = torchaudio.load(audio_path)

# #         # Resample if needed
# #         if sr != 16000:
# #             logger.info(f"Resampling from {sr} to 16000")
# #             resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=16000)
# #             wav = resampler(wav)
# #             sr = 16000

# #         # Convert to mono
# #         if wav.shape[0] > 1:
# #             wav = wav.mean(dim=0, keepdim=True)

# #         # Apply VAD
# #         vad = T.Vad(sample_rate=sr)
# #         wav = vad(wav)

# #         # Ensure min length
# #         if wav.shape[-1] < sr * 2:
# #             padding = torch.zeros(wav.shape[0], sr * 2 - wav.shape[-1])
# #             wav = torch.cat([wav, padding], dim=-1)

# #         # Normalize and convert to numpy
# #         wav = normalize_audio(wav)
# #         wav_np = wav.numpy().squeeze()

# #         # Bandpass filter
# #         wav_np = bandpass_filter(wav_np, sr)

# #         # Noise reduction
# #         reduced = nr.reduce_noise(
# #             y=wav_np,
# #             sr=sr,
# #             stationary=True,
# #             prop_decrease=0.5,
# #             n_std_thresh_stationary=1.2
# #         )

# #         # Convert back to tensor and normalize again
# #         wav = torch.from_numpy(reduced).float().reshape(1, -1)
# #         wav = normalize_audio(wav)

# #         # Save denoised output
# #         os.makedirs("outputs", exist_ok=True)
# #         output_path = os.path.join("outputs", f"denoised_{os.path.basename(audio_path)}")
# #         torchaudio.save(output_path, wav, sr)
# #         logger.info(f"Denoised audio saved to {output_path}")
# #         return output_path

# #     except Exception as e:
# #         logger.error(f"Denoising failed: {str(e)}")
# #         return audio_path  # fallback

# # def process_noisy_audio(audio_path, model, detected_language):
# #     """
# #     Processes noisy audio for translation using Whisper model for Assamese or Bengali.
# #     Returns: (translated_text, detected_language)
# #     """
# #     try:
# #         logger.info(f"Starting processing for: {audio_path}")

# #         # Step 1: Denoise
# #         denoised_path = denoise_audio(audio_path)

# #         # Step 2: Transcribe and Translate
# #         with torch.no_grad():
# #             result = model.transcribe(
# #                 denoised_path,
# #                 task="translate",
# #                 language=None,
# #                 temperature=[0.0, 0.2, 0.4],
# #                 beam_size=5,
# #                 best_of=3,
# #                 logprob_threshold=-1.0,
# #                 condition_on_previous_text=False,
# #                 fp16=torch.cuda.is_available(),
# #                 verbose=True
# #             )

# #         translated_text = result.get("text", "").strip()
# #         detected_language = result.get("language", "unknown")

# #         if not translated_text or "no speech" in translated_text.lower():
# #             logger.warning("Fallback: reprocessing original audio")
# #             result = model.transcribe(
# #                 audio_path,
# #                 task="translate",
# #                 language=None,
# #                 temperature=[0.0, 0.2, 0.4],
# #                 beam_size=5,
# #                 best_of=3,
# #                 logprob_threshold=-1.0,
# #                 condition_on_previous_text=False,
# #                 fp16=torch.cuda.is_available(),
# #                 verbose=True
# #             )
# #             translated_text = result.get("text", "").strip()
# #             detected_language = result.get("language", "unknown")

# #         # Memory cleanup
# #         gc.collect()
# #         if torch.cuda.is_available():
# #             torch.cuda.empty_cache()

# #         if not translated_text:
# #             logger.warning("No text returned from transcription.")
# #             return "No transcription could be generated.", detected_language

# #         logger.info(f"Transcription complete: {translated_text} (Lang: {detected_language})")
# #         return translated_text, detected_language

# #     except Exception as e:
# #         logger.error(f"Failed to process audio: {str(e)}")
# #         return f"Error: {str(e)}", "unknown"
# # def apply_background():
# #     """Apply a background using CSS."""
# #     background_image_path = "image.png"
# #     try:
# #         with open(background_image_path, "rb") as image_file:
# #             encoded_string = base64.b64encode(image_file.read()).decode()
# #         st.markdown(
# #             f"""
# #             <style>
# #             .stApp {{
# #                 background-image: url("data:image/png;base64,{encoded_string}");
# #                 background-size: cover;
# #                 background-position: center;
# #                 background-repeat: no-repeat;
# #                 background-attachment: fixed;
# #                 position: fixed;
# #                 top: 0;
# #                 left: 0;
# #                 width: 100%;
# #                 height: 100%;
# #                 z-index: -1;
# #             }}
# #             .stRadio > div > label {{
# #                 color: black !important;
# #                 background-color: white !important;
# #                 border-radius: 10px !important;
# #                 padding: 5px 15px !important;
# #                 margin: 5px !important;
# #                 display: flex !important;
# #                 align-items: center !important;
# #                 gap: 10px !important;
# #                 box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.1) !important;
# #                 cursor: pointer !important;
# #             }}
# #             .stRadio > label > span {{
# #                 color: black !important;
# #             }}
# #             </style>
# #             """,
# #             unsafe_allow_html=True
# #         )
# #     except FileNotFoundError:
# #         st.error("Background image 'image.png' not found.")
        
# # def display_footer_logo():
# #     """Display logo at the bottom."""
# #     logo_path = "iema.png"
# #     if not os.path.exists(logo_path):
# #         st.error(f"Logo file 'iema.png' not found.")
# #         return
# #     st.markdown("<br><br>", unsafe_allow_html=True)
# #     st.image(logo_path, width=100, caption="")

# # def load_user_data():
# #     """Load user data from JSON file."""
# #     if os.path.exists(USER_DATA_FILE):
# #         try:
# #             with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
# #                 return json.load(f).get('users', {})
# #         except Exception as e:
# #             logger.error(f"Failed to load user data: {e}")
# #             return {"admin": {"password": "admin", "role": "admin", "history": []}}
# #     else:
# #         return {"admin": {"password": "admin", "role": "admin", "history": []}}

# # def save_user_data(users):
# #     """Save user data to JSON file."""
# #     try:
# #         with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
# #             json.dump({"users": users}, f, ensure_ascii=False, indent=2)
# #     except Exception as e:
# #         logger.error(f"Failed to save user data: {e}")
# #         st.error(f"Failed to save user data: {e}")

# # def login():
# #     """Display login form."""
# #     apply_background()
# #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# #     st.markdown("<h1 style='text-align: center; color: orange;'>IEMA Intercept</h1>", unsafe_allow_html=True)
# #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# #     with st.form("login_form"):
# #         username = st.text_input("Username")
# #         password = st.text_input("Password", type="password")
# #         login_btn = st.form_submit_button("Login")
# #     if login_btn:
# #         users = load_user_data()
# #         if username in users and users[username]["password"] == password:
# #             st.session_state['logged_in'] = True
# #             st.session_state['username'] = username
# #             st.session_state['role'] = users[username]["role"]
# #             st.session_state['page'] = "translator"
# #             st.session_state['audio_counter'] = len(users[username]["history"])
# #             st.success(f"Welcome, {username}!")
# #             st.rerun()
# #         else:
# #             st.error("Invalid username or password")
# #     display_footer_logo()
# #     st.markdown('</div>', unsafe_allow_html=True)

# # def logout():
# #     """Log out and clear session state."""
# #     st.session_state['logged_in'] = False
# #     st.session_state['username'] = ""
# #     st.session_state['role'] = ""
# #     st.session_state['last_uploaded_file_hash'] = None
# #     st.session_state['translated_text'] = None
# #     st.session_state['audio_output_path'] = None
# #     st.session_state['detected_language'] = None
# #     st.session_state['recorded_audio'] = None
# #     st.session_state['download_file_path'] = None
# #     st.session_state['page'] = "login"
# #     st.session_state['processing'] = False
# #     st.info("Logged out successfully")
# #     st.rerun()

# # def get_full_language_name(lang_code):
# #     """Convert language code to full name."""
# #     return LANGUAGE_MAP.get(lang_code, "Unknown")

# # def add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path):
# #     """Add translation entry to user's history."""
# #     users = load_user_data()
# #     detected_language = get_full_language_name(detected_language_code)
# #     users[st.session_state['username']]["history"].append({
# #         "audio_name": audio_name,
# #         "detected_language": detected_language,
# #         "translated_text": translated_text,
# #         "tts_audio_path": tts_audio_path
# #     })
# #     save_user_data(users)
# #     logger.info(f"Added to history for user {st.session_state['username']}: {audio_name}")

# # def delete_history_entry(index):
# #     """Delete a history entry and its associated TTS audio."""
# #     users = load_user_data()
# #     history = users[st.session_state['username']]["history"]
# #     if 0 <= index < len(history):
# #         tts_audio_path = history[index]["tts_audio_path"]
# #         if tts_audio_path and os.path.exists(tts_audio_path):
# #             try:
# #                 os.remove(tts_audio_path)
# #                 logger.info(f"Removed TTS audio: {tts_audio_path}")
# #             except Exception as e:
# #                 logger.warning(f"Failed to remove TTS audio {tts_audio_path}: {e}")
# #         history.pop(index)
# #         st.session_state['audio_counter'] = len(history)
# #         save_user_data(users)
# #         st.rerun()

# # def display_history():
# #     """Display user's translation history in sidebar, most recent first."""
# #     st.sidebar.title("Translation History")
# #     users = load_user_data()
# #     history = users.get(st.session_state['username'], {}).get('history', [])
# #     if not history:
# #         st.sidebar.info("No translations yet.")
# #         return
# #     for idx, entry in enumerate(history[::-1]):  # Reverse the history list
# #         with st.sidebar.expander(f"{entry['audio_name']}"):
# #             if entry.get("tts_audio_path") and os.path.exists(entry["tts_audio_path"]):
# #                 st.audio(entry["tts_audio_path"], format="audio/wav")
# #             else:
# #                 st.warning("TTS audio not available.")
# #             st.write(f"**Detected Language:** {entry['detected_language']}")
# #             st.write(f"**Translated Text:** {entry['translated_text']}")
# #             original_idx = len(history) - 1 - idx
# #             if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
# #                 delete_history_entry(original_idx)

# # def text_to_speech(text, output_path):
# #     """Convert text to speech."""
# #     try:
# #         engine = pyttsx3.init()
# #         engine.setProperty('rate', 160)
# #         engine.save_to_file(text, output_path)
# #         engine.runAndWait()
# #         if not os.path.exists(output_path):
# #             raise FileNotFoundError(f"Audio file {output_path} was not created")
# #         logger.info(f"Audio file generated: {output_path}")
# #         return True
# #     except Exception as e:
# #         logger.error(f"Text-to-speech failed: {e}")
# #         st.error(f"Text-to-speech failed: {e}")
# #         return False

# # # Page navigation
# # if st.session_state['page'] == "login":
# #     login()
# # elif st.session_state['page'] == "user_management" and st.session_state.get('role') == "admin":
# #     user_management_page()
# # elif st.session_state['page'] == "translator" and st.session_state['logged_in']:
# #     apply_background()
# #     st.markdown('<div class="main-content">', unsafe_allow_html=True)
# #     st.markdown("<h1 style='text-align: center; color: orange;'>IEMA Intercept</h1>", unsafe_allow_html=True)
# #     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
# #     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
# #     st.markdown("""
# #         ### <span style='color: white;'>A Private Audio Translator</span>
# #         ##### <span style='color: white;'>Developed by IEMA to support secure, offline intelligence operations.</span>
# #         ##### <span style='color: white;'>Ensures confidentiality while translating Urdu, Punjabi, Hindi, English, Tamil, Assamese, and Bengali to English — without internet.</span>
# #     """, unsafe_allow_html=True)

# #     st.sidebar.title(f"Welcome, {st.session_state['username']}")
# #     if st.session_state['role'] == "admin":
# #         if st.sidebar.button("User Management"):
# #             st.session_state['page'] = "user_management"
# #             st.rerun()
# #     if st.sidebar.button("Logout"):
# #         logout()

# #     display_history()
# #     os.makedirs("uploads", exist_ok=True)
# #     os.makedirs("tts_audio", exist_ok=True)
# #     os.makedirs("outputs", exist_ok=True)

# #     st.markdown("<h4 style='color: white;'>Record Audio</h4>", unsafe_allow_html=True)
# #     recorded_audio = st.audio_input("Click to record audio", key="audio_input")

# #     if recorded_audio is not None:
# #         st.success("Audio recorded successfully!")
# #         st.session_state['recorded_audio'] = recorded_audio.getvalue()
# #         logger.info("Audio recorded and stored in session state")

# #     if st.session_state['recorded_audio']:
# #         wav_path = None
# #         try:
# #             st.session_state['audio_counter'] += 1
# #             audio_name = f"recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
# #             file_hash = hashlib.md5(st.session_state['recorded_audio']).hexdigest()
# #             logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

# #             from utils import convert_audio_to_wav
# #             wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
# #             logger.info(f"Converted recorded audio to WAV: {wav_path}")

# #             st.audio(wav_path, format="audio/wav")
# #             logger.info("Displayed recorded audio preview")

# #             if st.button("Translate to English", key="translate_recorded", disabled=st.session_state['processing']):
# #                 st.session_state['processing'] = True
# #                 st.info("Processing, please wait...")
# #                 logger.info("Translate button clicked for recorded audio, Type: Clean")
# #                 try:
# #                     logger.info("Processing clean audio")
# #                     translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
# #                     if error:
# #                         st.error(error)
# #                         logger.error(f"Clean audio processing failed: {error}")
# #                         raise Exception(error)
# #                     logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
# #                     detected_language = get_full_language_name(detected_language_code)
# #                     st.session_state['translated_text'] = translated_text
# #                     st.session_state['detected_language'] = detected_language
# #                     st.session_state['last_uploaded_file_hash'] = file_hash

# #                     tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# #                     if text_to_speech(translated_text, tts_audio_path):
# #                         st.session_state['audio_output_path'] = tts_audio_path

# #                     add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)
# #                     logger.info(f"Added to history: {audio_name}")

# #                     if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# #                         os.remove(st.session_state["audio_output_path"])
# #                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# #                 except Exception as e:
# #                     st.error(f"Error processing recorded audio: {str(e)}")
# #                     logger.error(f"Processing recorded audio failed: {str(e)}")
# #                 finally:
# #                     st.session_state['processing'] = False
# #                     st.session_state['recorded_audio'] = None
# #                     logger.info("Reset recorded audio in session state")
# #         except Exception as e:
# #             st.error(f"Error preparing recorded audio: {str(e)}")
# #             logger.error(f"Preparation of recorded audio failed: {str(e)}")
# #             st.session_state['processing'] = False
# #         finally:
# #             if wav_path and os.path.exists(wav_path):
# #                 try:
# #                     os.remove(wav_path)
# #                     logger.info(f"Cleaned up temp file: {wav_path}")
# #                 except Exception as e:
# #                     logger.warning(f"Failed to remove temp file {wav_path}: {e}")

# #     st.markdown("<h4 style='color: white;'>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
# #     st.markdown("<p style='color: white;'>Choose audio type:</p>", unsafe_allow_html=True)
# #     audio_type = st.radio("", ("Clean", "Noisy"), key="audio_type_upload")
# #     uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
# #     st.markdown("<p style='color: white;'>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

# #     if uploaded_file is not None:
# #         file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()
# #         if st.session_state.get("last_uploaded_file_hash") != file_hash:
# #             file_path = None
# #             wav_path = None
# #             try:
# #                 st.session_state['audio_counter'] += 1
# #                 audio_name = uploaded_file.name
# #                 file_size = len(uploaded_file.getvalue())
# #                 if file_size > 100 * 1024 * 1024:
# #                     st.error("File size exceeds 100 MB limit.")
# #                     st.stop()

# #                 from utils import convert_to_wav_if_needed
# #                 file_path = os.path.join("uploads", uploaded_file.name)
# #                 with open(file_path, "wb") as f:
# #                     f.write(uploaded_file.read())
# #                 wav_path = convert_to_wav_if_needed(file_path)
# #                 st.audio(wav_path)
# #                 logger.info(f"Uploaded file saved and converted: {wav_path}")

# #                 if st.button("Translate to English", key="translate_upload", disabled=st.session_state['processing']):
# #                     st.session_state['processing'] = True
# #                     st.info("Processing, please wait...")
# #                     logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
# #                     try:
# #                         if audio_type == "Clean":
# #                             translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
# #                             if error:
# #                                 st.error(error)
# #                                 logger.error(f"Clean audio processing failed: {error}")
# #                                 raise Exception(error)
# #                         else:
# #                             denoised_path = denoise_audio(wav_path)
# #                             with torch.no_grad():
# #                                 initial_result = st.session_state['whisper_model'].transcribe(
# #                                     denoised_path,
# #                                     task="transcribe",
# #                                     language=None,
# #                                     fp16=torch.cuda.is_available(),
# #                                     verbose=True
# #                                 )
# #                             detected_language = initial_result.get("language", "Unknown")
# #                             logger.info(f"Initial detected language: {detected_language}")

# #                             if detected_language in {"hi", "ur"}:
# #                                 translated_text, detected_language_code = process_hindi_urdu(wav_path, st.session_state['whisper_model'], detected_language)
# #                             elif detected_language in {"en", "pa"}:
# #                                 translated_text, detected_language_code = process_english_punjabi(wav_path, st.session_state['whisper_model'], detected_language)
# #                             elif detected_language == "ta":
# #                                 translated_text, detected_language_code = process_tamil(wav_path, st.session_state['whisper_model'], detected_language)
# #                             elif detected_language in {"as", "bn"}:
# #                                 translated_text, detected_language_code = process_noisy_audio(wav_path, st.session_state['whisper_model'], detected_language)
# #                             else:
# #                                 translated_text = f"Error: This audio is in {detected_language}, which is not supported. Only Hindi, Urdu, English, Tamil, Punjabi, Assamese, and Bengali are supported."
# #                                 detected_language_code = detected_language

# #                             if os.path.exists(denoised_path):
# #                                 st.subheader("Denoised Audio Preview")
# #                                 st.audio(denoised_path)
# #                             else:
# #                                 st.warning("Denoised audio file not found.")

# #                         detected_language = get_full_language_name(detected_language_code)
# #                         st.session_state['translated_text'] = translated_text
# #                         st.session_state['detected_language'] = detected_language
# #                         st.session_state['last_uploaded_file_hash'] = file_hash

# #                         tts_audio_path = f"tts_audio/output_{file_hash}.wav"
# #                         if text_to_speech(translated_text, tts_audio_path):
# #                             st.session_state['audio_output_path'] = tts_audio_path

# #                         add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)

# #                         if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
# #                             os.remove(st.session_state["audio_output_path"])
# #                             logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
# #                     except Exception as e:
# #                         st.error(f"Error: {str(e)}")
# #                         logger.error(f"Processing uploaded file failed: {str(e)}")
# #                     finally:
# #                         st.session_state['processing'] = False
# #             finally:
# #                 if os.path.isfile(file_path):
# #                     try:
# #                         os.remove(file_path)
# #                         logger.info(f"Cleaned up temp file: {file_path}")
# #                     except Exception as e:
# #                         logger.warning(f"Failed to remove temp file {file_path}: {e}")
# #                 if os.path.isfile(wav_path):
# #                     try:
# #                         os.remove(wav_path)
# #                         logger.info(f"Cleaned up temp file: {wav_path}")
# #                     except Exception as e:
# #                         logger.warning(f"Failed to remove temp file {wav_path}: {e}")

# #     if st.session_state.get("translated_text"):
# #         translated_text = st.session_state["translated_text"]
# #         detected_language = st.session_state["detected_language"]
# #         file_hash = st.session_state["last_uploaded_file_hash"]

# #         st.markdown(
# #             f"""
# #             <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# #                 <h4 style="color: black;">Detected Language</h4>
# #                 <p style="color: black;">{detected_language}</p>
# #             </div>
# #             """,
# #             unsafe_allow_html=True
# #         )

# #         st.markdown(
# #             f"""
# #             <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
# #                 <h4 style="color: black;">Translated Text</h4>
# #                 <p style="color: black;">{translated_text}</p>
# #             </div>
# #             """,
# #             unsafe_allow_html=True
# #         )

# #         if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
# #             try:
# #                 st.audio(st.session_state["audio_output_path"], format="audio/wav")
# #             except Exception as e:
# #                 st.error(f"Failed to load audio: {e}")
# #                 logger.error(f"Audio playback failed: {e}")

# #         text_file_name = f"translated_text_{file_hash}.txt"
# #         if st.session_state.get("download_file_path") != text_file_name:
# #             if not os.path.exists(text_file_name):
# #                 with open(text_file_name, "w", encoding="utf-8") as f:
# #                     f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
# #             st.session_state["download_file_path"] = text_file_name

# #         if st.session_state["download_file_path"]:
# #             with open(st.session_state["download_file_path"], "rb") as f:
# #                 st.download_button(
# #                     label="Download Translated Text",
# #                     data=f,
# #                     file_name="translated_text.txt",
# #                     mime="text/plain",
# #                     key=f"download_{file_hash}_static"
# #                 )

# #     display_footer_logo()
# #     st.markdown('</div>', unsafe_allow_html=True)
# # else:
# #     st.session_state['page'] = "login"
# #     st.rerun()











# import streamlit as st
# import whisper
# import torch
# import torchaudio
# import noisereduce as nr
# from scipy.signal import butter, lfilter
# import numpy as np
# from translate_clean import translate_clean_audio
# from denoise_hindi_urdu import process_noisy_audio as process_hindi_urdu, denoise_audio as denoise_audio_hindi_urdu
# from denoise_english_punjabi import process_noisy_audio as process_english_punjabi
# from denoise_tamil import process_noisy_audio as process_tamil
# from denoise_bengali import process_noisy_audio as process_assamese_bengali, denoise_audio
# import os
# import logging
# import hashlib
# import json
# import pyttsx3
# from tempfile import NamedTemporaryFile
# import base64
# from user_management import user_management_page
# import pandas as pd
# from datetime import datetime
# import atexit
# import gc

# # Setup logging
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
#     logging.FileHandler('app.log'),
#     logging.StreamHandler()
# ])
# logger = logging.getLogger(__name__)

# # Path to store user data
# USER_DATA_FILE = "user_data.json"

# # Language code to full name mapping
# LANGUAGE_MAP = {
#     "ur": "Urdu",
#     "pa": "Punjabi",
#     "hi": "Hindi",
#     "en": "English",
#     "ta": "Tamil",
#     "as": "Assamese",
#     "bn": "Bengali",
#     "Unknown": "Unknown"
# }

# # Initialize session state
# if 'logged_in' not in st.session_state:
#     st.session_state['logged_in'] = False
# if 'username' not in st.session_state:
#     st.session_state['username'] = ""
# if 'role' not in st.session_state:
#     st.session_state['role'] = ""
# if 'last_uploaded_file_hash' not in st.session_state:
#     st.session_state['last_uploaded_file_hash'] = None
# if 'translated_text' not in st.session_state:
#     st.session_state['translated_text'] = None
# if 'audio_output_path' not in st.session_state:
#     st.session_state['audio_output_path'] = None
# if 'detected_language' not in st.session_state:
#     st.session_state['detected_language'] = None
# if 'recorded_audio' not in st.session_state:
#     st.session_state['recorded_audio'] = None
# if 'audio_counter' not in st.session_state:
#     st.session_state['audio_counter'] = 0
# if 'download_file_path' not in st.session_state:
#     st.session_state['download_file_path'] = None
# if 'page' not in st.session_state:
#     st.session_state['page'] = "login"
# if 'whisper_model' not in st.session_state:
#     logger.info("Loading Whisper model...")
#     st.session_state['whisper_model'] = whisper.load_model("medium")
#     logger.info("Whisper model loaded successfully")
# if 'processing' not in st.session_state:
#     st.session_state['processing'] = False

# # Cleanup function to release model and GPU memory
# def cleanup():
#     if 'whisper_model' in st.session_state:
#         logger.info("Cleaning up Whisper model...")
#         del st.session_state['whisper_model']
#         torch.cuda.empty_cache()
#         gc.collect()
#         logger.info("Whisper model cleanup complete")

# # Register cleanup at exit
# atexit.register(cleanup)

# def apply_background():
#     """Apply a background using CSS."""
#     background_image_path = "image.png"
#     try:
#         with open(background_image_path, "rb") as image_file:
#             encoded_string = base64.b64encode(image_file.read()).decode()
#         st.markdown(
#             f"""
#             <style>
#             .stApp {{
#                 background-image: url("data:image/png;base64,{encoded_string}");
#                 background-size: cover;
#                 background-position: center;
#                 background-repeat: no-repeat;
#                 background-attachment: fixed;
#                 position: fixed;
#                 top: 0;
#                 left: 0;
#                 width: 100%;
#                 height: 100%;
#                 z-index: -1;
#             }}
#             .stRadio > div > label {{
#                 color: black !important;
#                 background-color: white !important;
#                 border-radius: 10px !important;
#                 padding: 5px 15px !important;
#                 margin: 5px !important;
#                 display: flex !important;
#                 align-items: center !important;
#                 gap: 10px !important;
#                 box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.1) !important;
#                 cursor: pointer !important;
#             }}
#             .stRadio > label > span {{
#                 color: black !important;
#             }}
#             </style>
#             """,
#             unsafe_allow_html=True
#         )
#     except FileNotFoundError:
#         st.error("Background image 'image.png' not found.")

# def display_footer_logo():
#     """Display logo at the bottom."""
#     logo_path = "iema.png"
#     if not os.path.exists(logo_path):
#         st.error(f"Logo file 'iema.png' not found.")
#         return
#     st.markdown("<br><br>", unsafe_allow_html=True)
#     st.image(logo_path, width=100, caption="")

# def load_user_data():
#     """Load user data from JSON file."""
#     if os.path.exists(USER_DATA_FILE):
#         try:
#             with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
#                 return json.load(f).get('users', {})
#         except Exception as e:
#             logger.error(f"Failed to load user data: {e}")
#             return {"admin": {"password": "admin", "role": "admin", "history": []}}
#     else:
#         return {"admin": {"password": "admin", "role": "admin", "history": []}}

# def save_user_data(users):
#     """Save user data to JSON file."""
#     try:
#         with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
#             json.dump({"users": users}, f, ensure_ascii=False, indent=2)
#     except Exception as e:
#         logger.error(f"Failed to save user data: {e}")
#         st.error(f"Failed to save user data: {e}")

# def login():
#     """Display login form."""
#     apply_background()
#     st.markdown('<div class="main-content">', unsafe_allow_html=True)
#     st.markdown("<h1 style='text-align: center; color: orange;'>IEMA Intercept</h1>", unsafe_allow_html=True)
#     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
#     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
#     with st.form("login_form"):
#         username = st.text_input("Username")
#         password = st.text_input("Password", type="password")
#         login_btn = st.form_submit_button("Login")
#     if login_btn:
#         users = load_user_data()
#         if username in users and users[username]["password"] == password:
#             st.session_state['logged_in'] = True
#             st.session_state['username'] = username
#             st.session_state['role'] = users[username]["role"]
#             st.session_state['page'] = "translator"
#             st.session_state['audio_counter'] = len(users[username]["history"])
#             st.success(f"Welcome, {username}!")
#             st.rerun()
#         else:
#             st.error("Invalid username or password")
#     display_footer_logo()
#     st.markdown('</div>', unsafe_allow_html=True)

# def logout():
#     """Log out and clear session state."""
#     st.session_state['logged_in'] = False
#     st.session_state['username'] = ""
#     st.session_state['role'] = ""
#     st.session_state['last_uploaded_file_hash'] = None
#     st.session_state['translated_text'] = None
#     st.session_state['audio_output_path'] = None
#     st.session_state['detected_language'] = None
#     st.session_state['recorded_audio'] = None
#     st.session_state['download_file_path'] = None
#     st.session_state['page'] = "login"
#     st.session_state['processing'] = False
#     st.info("Logged out successfully")
#     st.rerun()

# def get_full_language_name(lang_code):
#     """Convert language code to full name."""
#     return LANGUAGE_MAP.get(lang_code, "Unknown")

# def add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path):
#     """Add translation entry to user's history."""
#     users = load_user_data()
#     detected_language = get_full_language_name(detected_language_code)
#     users[st.session_state['username']]["history"].append({
#         "audio_name": audio_name,
#         "detected_language": detected_language,
#         "translated_text": translated_text,
#         "tts_audio_path": tts_audio_path
#     })
#     save_user_data(users)
#     logger.info(f"Added to history for user {st.session_state['username']}: {audio_name}")

# def delete_history_entry(index):
#     """Delete a history entry and its associated TTS audio."""
#     users = load_user_data()
#     history = users[st.session_state['username']]["history"]
#     if 0 <= index < len(history):
#         tts_audio_path = history[index]["tts_audio_path"]
#         if tts_audio_path and os.path.exists(tts_audio_path):
#             try:
#                 os.remove(tts_audio_path)
#                 logger.info(f"Removed TTS audio: {tts_audio_path}")
#             except Exception as e:
#                 logger.warning(f"Failed to remove TTS audio {tts_audio_path}: {e}")
#         history.pop(index)
#         st.session_state['audio_counter'] = len(history)
#         save_user_data(users)
#         st.rerun()

# def display_history():
#     """Display user's translation history in sidebar, most recent first."""
#     st.sidebar.title("Translation History")
#     users = load_user_data()
#     history = users.get(st.session_state['username'], {}).get('history', [])
#     if not history:
#         st.sidebar.info("No translations yet.")
#         return
#     for idx, entry in enumerate(history[::-1]):  # Reverse the history list
#         with st.sidebar.expander(f"{entry['audio_name']}"):
#             if entry.get("tts_audio_path") and os.path.exists(entry["tts_audio_path"]):
#                 st.audio(entry["tts_audio_path"], format="audio/wav")
#             else:
#                 st.warning("TTS audio not available.")
#             st.write(f"**Detected Language:** {entry['detected_language']}")
#             st.write(f"**Translated Text:** {entry['translated_text']}")
#             original_idx = len(history) - 1 - idx
#             if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
#                 delete_history_entry(original_idx)

# def text_to_speech(text, output_path):
#     """Convert text to speech."""
#     try:
#         engine = pyttsx3.init()
#         engine.setProperty('rate', 160)
#         engine.save_to_file(text, output_path)
#         engine.runAndWait()
#         if not os.path.exists(output_path):
#             raise FileNotFoundError(f"Audio file {output_path} was not created")
#         logger.info(f"Audio file generated: {output_path}")
#         return True
#     except Exception as e:
#         logger.error(f"Text-to-speech failed: {e}")
#         st.error(f"Text-to-speech failed: {e}")
#         return False

# # Page navigation
# if st.session_state['page'] == "login":
#     login()
# elif st.session_state['page'] == "user_management" and st.session_state.get('role') == "admin":
#     user_management_page()
# elif st.session_state['page'] == "translator" and st.session_state['logged_in']:
#     apply_background()
#     st.markdown('<div class="main-content">', unsafe_allow_html=True)
#     st.markdown("<h1 style='text-align: center; color: orange;'>IEMA Intercept</h1>", unsafe_allow_html=True)
#     st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
#     st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
#     st.markdown("""
#         ### <span style='color: white;'>A Private Audio Translator</span>
#         ##### <span style='color: white;'>Developed by IEMA to support secure, offline intelligence operations.</span>
#         ##### <span style='color: white;'>Ensures confidentiality while translating Urdu, Punjabi, Hindi, English, Tamil, Assamese, and Bengali to English — without internet.</span>
#     """, unsafe_allow_html=True)

#     st.sidebar.title(f"Welcome, {st.session_state['username']}")
#     if st.session_state['role'] == "admin":
#         if st.sidebar.button("User Management"):
#             st.session_state['page'] = "user_management"
#             st.rerun()
#     if st.sidebar.button("Logout"):
#         logout()

#     display_history()
#     os.makedirs("uploads", exist_ok=True)
#     os.makedirs("tts_audio", exist_ok=True)
#     os.makedirs("outputs", exist_ok=True)

#     st.markdown("<h4 style='color: white;'>Record Audio</h4>", unsafe_allow_html=True)
#     recorded_audio = st.audio_input("Click to record audio", key="audio_input")

#     if recorded_audio is not None:
#         st.success("Audio recorded successfully!")
#         st.session_state['recorded_audio'] = recorded_audio.getvalue()
#         logger.info("Audio recorded and stored in session state")

#     if st.session_state['recorded_audio']:
#         wav_path = None
#         try:
#             st.session_state['audio_counter'] += 1
#             audio_name = f"recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
#             file_hash = hashlib.md5(st.session_state['recorded_audio']).hexdigest()
#             logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

#             from utils import convert_audio_to_wav
#             wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
#             logger.info(f"Converted recorded audio to WAV: {wav_path}")

#             st.audio(wav_path, format="audio/wav")
#             logger.info("Displayed recorded audio preview")

#             if st.button("Translate to English", key="translate_recorded", disabled=st.session_state['processing']):
#                 st.session_state['processing'] = True
#                 st.info("Processing, please wait...")
#                 logger.info("Translate button clicked for recorded audio, Type: Clean")
#                 try:
#                     logger.info("Processing clean audio")
#                     translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
#                     if error:
#                         st.error(error)
#                         logger.error(f"Clean audio processing failed: {error}")
#                         raise Exception(error)
#                     logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
#                     detected_language = get_full_language_name(detected_language_code)
#                     st.session_state['translated_text'] = translated_text
#                     st.session_state['detected_language'] = detected_language
#                     st.session_state['last_uploaded_file_hash'] = file_hash

#                     tts_audio_path = f"tts_audio/output_{file_hash}.wav"
#                     if text_to_speech(translated_text, tts_audio_path):
#                         st.session_state['audio_output_path'] = tts_audio_path

#                     add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)
#                     logger.info(f"Added to history: {audio_name}")

#                     if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
#                         os.remove(st.session_state["audio_output_path"])
#                         logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
#                 except Exception as e:
#                     st.error(f"Error processing recorded audio: {str(e)}")
#                     logger.error(f"Processing recorded audio failed: {str(e)}")
#                 finally:
#                     st.session_state['processing'] = False
#                     st.session_state['recorded_audio'] = None
#                     logger.info("Reset recorded audio in session state")
#         except Exception as e:
#             st.error(f"Error preparing recorded audio: {str(e)}")
#             logger.error(f"Preparation of recorded audio failed: {str(e)}")
#             st.session_state['processing'] = False
#         finally:
#             if wav_path and os.path.exists(wav_path):
#                 try:
#                     os.remove(wav_path)
#                     logger.info(f"Cleaned up temp file: {wav_path}")
#                 except Exception as e:
#                     logger.warning(f"Failed to remove temp file {wav_path}: {e}")

#     st.markdown("<h4 style='color: white;'>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
#     st.markdown("<p style='color: white;'>Choose audio type:</p>", unsafe_allow_html=True)
#     audio_type = st.radio("", ("Clean", "Noisy"), key="audio_type_upload")
#     uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
#     st.markdown("<p style='color: white;'>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

#     if uploaded_file is not None:
#         file_hash = hashlib.md5(uploaded_file.getvalue()).hexdigest()
#         if st.session_state.get("last_uploaded_file_hash") != file_hash:
#             file_path = None
#             wav_path = None
#             try:
#                 st.session_state['audio_counter'] += 1
#                 audio_name = uploaded_file.name
#                 file_size = len(uploaded_file.getvalue())
#                 if file_size > 100 * 1024 * 1024:
#                     st.error("File size exceeds 100 MB limit.")
#                     st.stop()

#                 from utils import convert_to_wav_if_needed
#                 file_path = os.path.join("uploads", uploaded_file.name)
#                 with open(file_path, "wb") as f:
#                     f.write(uploaded_file.read())
#                 wav_path = convert_to_wav_if_needed(file_path)
#                 st.audio(wav_path)
#                 logger.info(f"Uploaded file saved and converted: {wav_path}")

#                 if st.button("Translate to English", key="translate_upload", disabled=st.session_state['processing']):
#                     st.session_state['processing'] = True
#                     st.info("Processing, please wait...")
#                     logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
#                     try:
#                         if audio_type == "Clean":
#                             translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
#                             if error:
#                                 st.error(error)
#                                 logger.error(f"Clean audio processing failed: {error}")
#                                 raise Exception(error)
#                         else:
#                             denoised_path = denoise_audio(wav_path)
#                             with torch.no_grad():
#                                 initial_result = st.session_state['whisper_model'].transcribe(
#                                     denoised_path,
#                                     task="transcribe",
#                                     language=None,
#                                     fp16=torch.cuda.is_available(),
#                                     verbose=True
#                                 )
#                             detected_language = initial_result.get("language", "Unknown")
#                             logger.info(f"Initial detected language: {detected_language}")

#                             if detected_language in {"hi", "ur"}:
#                                 translated_text, detected_language_code = process_hindi_urdu(wav_path, st.session_state['whisper_model'], detected_language)
#                             elif detected_language in {"en", "pa"}:
#                                 translated_text, detected_language_code = process_english_punjabi(wav_path, st.session_state['whisper_model'], detected_language)
#                             elif detected_language == "ta":
#                                 translated_text, detected_language_code = process_tamil(wav_path, st.session_state['whisper_model'], detected_language)
#                             elif detected_language in {"as", "bn"}:
#                                 translated_text, detected_language_code = process_assamese_bengali(wav_path, st.session_state['whisper_model'], detected_language)
#                             else:
#                                 translated_text = f"Error: This audio is in {detected_language}, which is not supported. Only Hindi, Urdu, English, Tamil, Punjabi, Assamese, and Bengali are supported."
#                                 detected_language_code = detected_language

#                             if os.path.exists(denoised_path):
#                                 st.subheader("Denoised Audio Preview")
#                                 st.audio(denoised_path)
#                             else:
#                                 st.warning("Denoised audio file not found.")

#                         detected_language = get_full_language_name(detected_language_code)
#                         st.session_state['translated_text'] = translated_text
#                         st.session_state['detected_language'] = detected_language
#                         st.session_state['last_uploaded_file_hash'] = file_hash

#                         tts_audio_path = f"tts_audio/output_{file_hash}.wav"
#                         if text_to_speech(translated_text, tts_audio_path):
#                             st.session_state['audio_output_path'] = tts_audio_path

#                         add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)

#                         if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
#                             os.remove(st.session_state["audio_output_path"])
#                             logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
#                     except Exception as e:
#                         st.error(f"Error: {str(e)}")
#                         logger.error(f"Processing uploaded file failed: {str(e)}")
#                     finally:
#                         st.session_state['processing'] = False
#             finally:
#                 if os.path.isfile(file_path):
#                     try:
#                         os.remove(file_path)
#                         logger.info(f"Cleaned up temp file: {file_path}")
#                     except Exception as e:
#                         logger.warning(f"Failed to remove temp file {file_path}: {e}")
#                 if os.path.isfile(wav_path):
#                     try:
#                         os.remove(wav_path)
#                         logger.info(f"Cleaned up temp file: {wav_path}")
#                     except Exception as e:
#                         logger.warning(f"Failed to remove temp file {wav_path}: {e}")

#     if st.session_state.get("translated_text"):
#         translated_text = st.session_state["translated_text"]
#         detected_language = st.session_state["detected_language"]
#         file_hash = st.session_state["last_uploaded_file_hash"]

#         st.markdown(
#             f"""
#             <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
#                 <h4 style="color: black;">Detected Language</h4>
#                 <p style="color: black;">{detected_language}</p>
#             </div>
#             """,
#             unsafe_allow_html=True
#         )

#         st.markdown(
#             f"""
#             <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
#                 <h4 style="color: black;">Translated Text</h4>
#                 <p style="color: black;">{translated_text}</p>
#             </div>
#             """,
#             unsafe_allow_html=True
#         )

#         if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
#             try:
#                 st.audio(st.session_state["audio_output_path"], format="audio/wav")
#             except Exception as e:
#                 st.error(f"Failed to load audio: {e}")
#                 logger.error(f"Audio playback failed: {e}")

#         text_file_name = f"translated_text_{file_hash}.txt"
#         if st.session_state.get("download_file_path") != text_file_name:
#             if not os.path.exists(text_file_name):
#                 with open(text_file_name, "w", encoding="utf-8") as f:
#                     f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
#             st.session_state["download_file_path"] = text_file_name

#         if st.session_state["download_file_path"]:
#             with open(st.session_state["download_file_path"], "rb") as f:
#                 st.download_button(
#                     label="Download Translated Text",
#                     data=f,
#                     file_name="translated_text.txt",
#                     mime="text/plain",
#                     key=f"download_{file_hash}_static"
#                 )

#     display_footer_logo()
#     st.markdown('</div>', unsafe_allow_html=True)
# else:
#     st.session_state['page'] = "login"
#     st.rerun()























import streamlit as st
import whisper
import torch
import torchaudio
import noisereduce as nr
from scipy.signal import butter, lfilter
import numpy as np
from translate_clean import translate_clean_audio
from denoise_hindi_urdu import process_noisy_audio as process_hindi_urdu, denoise_audio as denoise_audio_hindi_urdu
from denoise_english_punjabi import process_noisy_audio as process_english_punjabi
from denoise_tamil import process_noisy_audio as process_tamil
from denoise_bengali import process_noisy_audio as process_assamese_bengali, denoise_audio
import os
import logging
import hashlib
import json
import pyttsx3
from tempfile import NamedTemporaryFile
import base64
from user_management import user_management_page
import pandas as pd
from datetime import datetime
import atexit
import gc

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
    logging.FileHandler('app.log'),
    logging.StreamHandler()
])
logger = logging.getLogger(__name__)

# Path to store user data
USER_DATA_FILE = "user_data.json"

# Language code to full name mapping
LANGUAGE_MAP = {
    "ur": "Urdu",
    "pa": "Punjabi",
    "hi": "Hindi",
    "en": "English",
    "ta": "Tamil",
    "as": "Assamese",
    "bn": "Bengali",
    "Unknown": "Unknown"
}

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = ""
if 'role' not in st.session_state:
    st.session_state['role'] = ""
if 'last_uploaded_file_hash' not in st.session_state:
    st.session_state['last_uploaded_file_hash'] = None
if 'translated_text' not in st.session_state:
    st.session_state['translated_text'] = None
if 'audio_output_path' not in st.session_state:
    st.session_state['audio_output_path'] = None
if 'detected_language' not in st.session_state:
    st.session_state['detected_language'] = None
if 'recorded_audio' not in st.session_state:
    st.session_state['recorded_audio'] = None
if 'audio_counter' not in st.session_state:
    st.session_state['audio_counter'] = 0
if 'download_file_path' not in st.session_state:
    st.session_state['download_file_path'] = None
if 'page' not in st.session_state:
    st.session_state['page'] = "login"
if 'whisper_model' not in st.session_state:
    logger.info("Loading Whisper model...")
    st.session_state['whisper_model'] = whisper.load_model("medium")
    logger.info("Whisper model loaded successfully")
if 'processing' not in st.session_state:
    st.session_state['processing'] = False

# Cleanup function to release model and GPU memory
def cleanup():
    if 'whisper_model' in st.session_state:
        logger.info("Cleaning up Whisper model...")
        del st.session_state['whisper_model']
        torch.cuda.empty_cache()
        gc.collect()
        logger.info("Whisper model cleanup complete")

# Register cleanup at exit
atexit.register(cleanup)

def apply_background():
    """Apply a background using CSS."""
    background_image_path = "image.png"
    try:
        with open(background_image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url("data:image/png;base64,{encoded_string}");
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                background-attachment: fixed;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                z-index: -1;
            }}
            .stRadio > div > label {{
                color: black !important;
                background-color: white !important;
                border-radius: 10px !important;
                padding: 5px 15px !important;
                margin: 5px !important;
                display: flex !important;
                align-items: center !important;
                gap: 10px !important;
                box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.1) !important;
                cursor: pointer !important;
            }}
            .stRadio > label > span {{
                color: black !important;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
    except FileNotFoundError:
        logger.warning("Background image not found, using default style")
        st.markdown(
            """
            <style>
            .stApp {
                background-color: #f0f2f6;
            }
            </style>
            """,
            unsafe_allow_html=True
        )

def display_footer_logo():
    """Display logo at the bottom."""
    logo_path = "iema.png"
    if not os.path.exists(logo_path):
        logger.warning("Logo file 'iema.png' not found")
        return
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.image(logo_path, width=100, caption="")

def load_user_data():
    """Load user data from JSON file."""
    if os.path.exists(USER_DATA_FILE):
        try:
            with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get('users', {})
        except Exception as e:
            logger.error(f"Failed to load user data: {e}")
            return {"admin": {"password": "admin", "role": "admin", "history": []}}
    else:
        return {"admin": {"password": "admin", "role": "admin", "history": []}}

def save_user_data(users):
    """Save user data to JSON file."""
    try:
        with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"users": users}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save user data: {e}")
        st.error(f"Failed to save user data: {e}")

def login():
    """Display login form."""
    apply_background()
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center; color: orange;'>IEMA Intercept</h1>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        login_btn = st.form_submit_button("Login")
    if login_btn:
        users = load_user_data()
        if username in users and users[username]["password"] == password:
            st.session_state['logged_in'] = True
            st.session_state['username'] = username
            st.session_state['role'] = users[username]["role"]
            st.session_state['page'] = "translator"
            st.session_state['audio_counter'] = len(users[username]["history"])
            st.success(f"Welcome, {username}!")
            st.rerun()
        else:
            st.error("Invalid username or password")
    display_footer_logo()
    st.markdown('</div>', unsafe_allow_html=True)

def logout():
    """Log out and clear session state."""
    st.session_state['logged_in'] = False
    st.session_state['username'] = ""
    st.session_state['role'] = ""
    st.session_state['last_uploaded_file_hash'] = None
    st.session_state['translated_text'] = None
    st.session_state['audio_output_path'] = None
    st.session_state['detected_language'] = None
    st.session_state['recorded_audio'] = None
    st.session_state['download_file_path'] = None
    st.session_state['page'] = "login"
    st.session_state['processing'] = False
    st.info("Logged out successfully")
    st.rerun()

def get_full_language_name(lang_code):
    """Convert language code to full name."""
    return LANGUAGE_MAP.get(lang_code, "Unknown")

def add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path):
    """Add translation entry to user's history."""
    users = load_user_data()
    detected_language = get_full_language_name(detected_language_code)
    users[st.session_state['username']]["history"].append({
        "audio_name": audio_name,
        "detected_language": detected_language,
        "translated_text": translated_text,
        "tts_audio_path": tts_audio_path
    })
    save_user_data(users)
    logger.info(f"Added to history for user {st.session_state['username']}: {audio_name}")

def delete_history_entry(index):
    """Delete a history entry and its associated TTS audio."""
    users = load_user_data()
    history = users[st.session_state['username']]["history"]
    if 0 <= index < len(history):
        tts_audio_path = history[index]["tts_audio_path"]
        if tts_audio_path and os.path.exists(tts_audio_path):
            try:
                os.remove(tts_audio_path)
                logger.info(f"Removed TTS audio: {tts_audio_path}")
            except Exception as e:
                logger.warning(f"Failed to remove TTS audio {tts_audio_path}: {e}")
        history.pop(index)
        st.session_state['audio_counter'] = len(history)
        save_user_data(users)
        st.rerun()

def display_history():
    """Display user's translation history in sidebar, most recent first."""
    st.sidebar.title("Translation History")
    users = load_user_data()
    history = users.get(st.session_state['username'], {}).get('history', [])
    if not history:
        st.sidebar.info("No translations yet.")
        return
    for idx, entry in enumerate(history[::-1]):  # Reverse the history list
        with st.sidebar.expander(f"{entry['audio_name']}"):
            if entry.get("tts_audio_path") and os.path.exists(entry["tts_audio_path"]):
                st.audio(entry["tts_audio_path"], format="audio/wav")
            else:
                st.warning("TTS audio not available.")
            st.write(f"**Detected Language:** {entry['detected_language']}")
            st.write(f"**Translated Text:** {entry['translated_text']}")
            original_idx = len(history) - 1 - idx
            if st.button(f"Delete {entry['audio_name']}", key=f"delete_{idx}"):
                delete_history_entry(original_idx)

def text_to_speech(text, output_path):
    """Convert text to speech."""
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 160)
        engine.save_to_file(text, output_path)
        engine.runAndWait()
        if not os.path.exists(output_path):
            raise FileNotFoundError(f"Audio file {output_path} was not created")
        logger.info(f"Audio file generated: {output_path}")
        return True
    except Exception as e:
        logger.error(f"Text-to-speech failed: {e}")
        st.error(f"Text-to-speech failed: {e}")
        return False

# Page navigation
if st.session_state['page'] == "login":
    login()
elif st.session_state['page'] == "user_management" and st.session_state.get('role') == "admin":
    user_management_page()
elif st.session_state['page'] == "translator" and st.session_state['logged_in']:
    apply_background()
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center; color: orange;'>IEMA Intercept</h1>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)
    st.markdown("""
        ### <span style='color: white;'>A Private Audio Translator</span>
        ##### <span style='color: white;'>Developed by IEMA to support secure, offline intelligence operations.</span>
        ##### <span style='color: white;'>Ensures confidentiality while translating Urdu, Punjabi, Hindi, English, Tamil, Assamese, and Bengali to English — without internet.</span>
    """, unsafe_allow_html=True)

    st.sidebar.title(f"Welcome, {st.session_state['username']}")
    if st.session_state['role'] == "admin":
        if st.sidebar.button("User Management"):
            st.session_state['page'] = "user_management"
            st.rerun()
    if st.sidebar.button("Logout"):
        logout()

    display_history()
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("tts_audio", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)

    st.markdown("<h4 style='color: white;'>Record Audio</h4>", unsafe_allow_html=True)
    recorded_audio = st.audio_input("Click to record audio", key="audio_input")

    if recorded_audio is not None:
        st.success("Audio recorded successfully!")
        st.session_state['recorded_audio'] = recorded_audio.getvalue()
        logger.info("Audio recorded and stored in session state")

    if st.session_state['recorded_audio']:
        wav_path = None
        try:
            st.session_state['audio_counter'] += 1
            audio_name = f"recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            file_hash = hashlib.sha256(st.session_state['recorded_audio']).hexdigest()
            logger.info(f"Processing recorded audio: {audio_name}, Hash: {file_hash}")

            from utils import convert_audio_to_wav
            wav_path = convert_audio_to_wav(st.session_state['recorded_audio'], input_format="wav")
            logger.info(f"Converted recorded audio to WAV: {wav_path}")

            st.audio(wav_path, format="audio/wav")
            logger.info("Displayed recorded audio preview")

            if st.button("Translate to English", key="translate_recorded", disabled=st.session_state['processing']):
                st.session_state['processing'] = True
                st.info("Processing, please wait...")
                logger.info("Translate button clicked for recorded audio, Type: Clean")
                try:
                    translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
                    if error:
                        st.error(error)
                        logger.error(f"Clean audio processing failed: {error}")
                        raise ValueError(error)
                    logger.info(f"Transcription complete: Text={translated_text}, Language={detected_language_code}")
                    detected_language = get_full_language_name(detected_language_code)
                    st.session_state['translated_text'] = translated_text
                    st.session_state['detected_language'] = detected_language
                    st.session_state['last_uploaded_file_hash'] = file_hash

                    tts_audio_path = f"tts_audio/output_{file_hash}.wav"
                    if text_to_speech(translated_text, tts_audio_path):
                        st.session_state['audio_output_path'] = tts_audio_path

                    add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)
                    logger.info(f"Added to history: {audio_name}")

                    if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
                        os.remove(st.session_state["audio_output_path"])
                        logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
                except ValueError as ve:
                    st.error(f"Error processing recorded audio: {str(ve)}")
                    logger.error(f"Processing recorded audio failed: {str(ve)}")
                except Exception as e:
                    st.error(f"Unexpected error: {str(e)}")
                    logger.error(f"Unexpected error in recorded audio processing: {str(e)}")
                finally:
                    st.session_state['processing'] = False
                    st.session_state['recorded_audio'] = None
                    logger.info("Reset recorded audio in session state")
        except Exception as e:
            st.error(f"Error preparing recorded audio: {str(e)}")
            logger.error(f"Preparation of recorded audio failed: {str(e)}")
            st.session_state['processing'] = False
        finally:
            if wav_path and os.path.exists(wav_path):
                try:
                    os.remove(wav_path)
                    logger.info(f"Cleaned up temp file: {wav_path}")
                except Exception as e:
                    logger.warning(f"Failed to remove temp file {wav_path}: {e}")

    st.markdown("<h4 style='color: white;'>Upload an MP3 or WAV file</h4>", unsafe_allow_html=True)
    st.markdown("<p style='color: white;'>Choose audio type:</p>", unsafe_allow_html=True)
    audio_type = st.radio("", ("Clean", "Noisy"), key="audio_type_upload")
    uploaded_file = st.file_uploader("Drag and drop file here", type=["mp3", "wav"], label_visibility="collapsed")
    st.markdown("<p style='color: white;'>Limit 100MB per file • MP3/WAV</p>", unsafe_allow_html=True)

    if uploaded_file is not None:
        file_hash = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
        if st.session_state.get("last_uploaded_file_hash") != file_hash:
            file_path = None
            wav_path = None
            try:
                st.session_state['audio_counter'] += 1
                audio_name = uploaded_file.name
                file_size = len(uploaded_file.getvalue())
                if file_size > 100 * 1024 * 1024:
                    st.error("File size exceeds 100 MB limit.")
                    st.stop()

                from utils import convert_to_wav_if_needed
                file_path = os.path.join("uploads", uploaded_file.name)
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.read())
                wav_path = convert_to_wav_if_needed(file_path)
                st.audio(wav_path)
                logger.info(f"Uploaded file saved and converted: {wav_path}")

                if st.button("Translate to English", key="translate_upload", disabled=st.session_state['processing']):
                    st.session_state['processing'] = True
                    st.info("Processing, please wait...")
                    logger.info(f"Translate button clicked for uploaded file: {wav_path}, Type: {audio_type}")
                    try:
                        if audio_type == "Clean":
                            translated_text, detected_language_code, error = translate_clean_audio(wav_path, st.session_state['whisper_model'])
                            if error:
                                st.error(error)
                                logger.error(f"Clean audio processing failed: {error}")
                                raise ValueError(error)
                        else:
                            denoised_path = denoise_audio(wav_path)
                            with torch.no_grad():
                                initial_result = st.session_state['whisper_model'].transcribe(
                                    denoised_path,
                                    task="transcribe",
                                    language=None,
                                    fp16=torch.cuda.is_available(),
                                    verbose=True
                                )
                            detected_language = initial_result.get("language", "Unknown")
                            logger.info(f"Initial detected language: {detected_language}")

                            if detected_language in {"hi", "ur"}:
                                translated_text, detected_language_code = process_hindi_urdu(wav_path, st.session_state['whisper_model'], detected_language)
                            elif detected_language in {"en", "pa"}:
                                translated_text, detected_language_code = process_english_punjabi(wav_path, st.session_state['whisper_model'], detected_language)
                            elif detected_language == "ta":
                                translated_text, detected_language_code = process_tamil(wav_path, st.session_state['whisper_model'], detected_language)
                            elif detected_language in {"as", "bn"}:
                                translated_text, detected_language_code = process_assamese_bengali(wav_path, st.session_state['whisper_model'], detected_language)
                            else:
                                translated_text = f"Error: This audio is in {get_full_language_name(detected_language)}, which is not supported. Only Hindi, Urdu, English, Tamil, Punjabi, Assamese, and Bengali are supported."
                                detected_language_code = detected_language
                                logger.warning(f"Unsupported language detected: {detected_language}")

                            if os.path.exists(denoised_path):
                                st.subheader("Denoised Audio Preview")
                                st.audio(denoised_path)
                                try:
                                    os.remove(denoised_path)
                                    logger.info(f"Cleaned up denoised file: {denoised_path}")
                                except Exception as e:
                                    logger.warning(f"Failed to remove denoised file {denoised_path}: {e}")

                        detected_language = get_full_language_name(detected_language_code)
                        st.session_state['translated_text'] = translated_text
                        st.session_state['detected_language'] = detected_language
                        st.session_state['last_uploaded_file_hash'] = file_hash

                        tts_audio_path = f"tts_audio/output_{file_hash}.wav"
                        if text_to_speech(translated_text, tts_audio_path):
                            st.session_state['audio_output_path'] = tts_audio_path

                        add_to_history(audio_name, detected_language_code, translated_text, tts_audio_path)

                        if st.session_state.get("audio_output_path") and os.path.exists(st.session_state["audio_output_path"]) and st.session_state["audio_output_path"] != tts_audio_path:
                            os.remove(st.session_state["audio_output_path"])
                            logger.info(f"Removed previous TTS audio: {st.session_state['audio_output_path']}")
                    except ValueError as ve:
                        st.error(f"Error: {str(ve)}")
                        logger.error(f"Processing uploaded file failed: {str(ve)}")
                    except Exception as e:
                        st.error(f"Unexpected error: {str(e)}")
                        logger.error(f"Unexpected error in uploaded file processing: {str(e)}")
                    finally:
                        st.session_state['processing'] = False
            finally:
                if os.path.isfile(file_path):
                    try:
                        os.remove(file_path)
                        logger.info(f"Cleaned up temp file: {file_path}")
                    except Exception as e:
                        logger.warning(f"Failed to remove temp file {file_path}: {e}")
                if os.path.isfile(wav_path):
                    try:
                        os.remove(wav_path)
                        logger.info(f"Cleaned up temp file: {wav_path}")
                    except Exception as e:
                        logger.warning(f"Failed to remove temp file {wav_path}: {e}")

    if st.session_state.get("translated_text"):
        translated_text = st.session_state["translated_text"]
        detected_language = st.session_state["detected_language"]
        file_hash = st.session_state["last_uploaded_file_hash"]

        st.markdown(
            f"""
            <div style="background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
                <h4 style="color: black;">Detected Language</h4>
                <p style="color: black;">{detected_language}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div style="background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0px 0px 10px rgba(0,0,0,0.1);">
                <h4 style="color: black;">Translated Text</h4>
                <p style="color: black;">{translated_text}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.session_state["audio_output_path"] and os.path.exists(st.session_state["audio_output_path"]):
            try:
                st.audio(st.session_state["audio_output_path"], format="audio/wav")
            except Exception as e:
                st.error(f"Failed to load audio: {e}")
                logger.error(f"Audio playback failed: {e}")

        text_file_name = f"translated_text_{file_hash}.txt"
        if st.session_state.get("download_file_path") != text_file_name:
            if not os.path.exists(text_file_name):
                with open(text_file_name, "w", encoding="utf-8") as f:
                    f.write(f"Detected Language: {detected_language}\n\nTranslated Text:\n{translated_text}")
            st.session_state["download_file_path"] = text_file_name

        if st.session_state["download_file_path"]:
            with open(st.session_state["download_file_path"], "rb") as f:
                st.download_button(
                    label="Download Translated Text",
                    data=f,
                    file_name="translated_text.txt",
                    mime="text/plain",
                    key=f"download_{file_hash}_static"
                )

    display_footer_logo()
    st.markdown('</div>', unsafe_allow_html=True)
else:
    st.session_state['page'] = "login"
    st.rerun()