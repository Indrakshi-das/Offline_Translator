import streamlit as st
import pandas as pd
import json
import logging
import os
import base64
import uuid

# Configure logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[
    logging.FileHandler('app.log'),
    logging.StreamHandler()
])

# Paths
USER_DATA_FILE = "user_data.json"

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
            </style>
            """,
            unsafe_allow_html=True
        )
    except FileNotFoundError:
        logger.warning(f"Background image 'image.png' not found.")

def display_logos():
    """Display three logos at the top."""
    logo_files = ["navy1.png", "navy2.png", "mii.png"]
    for logo in logo_files:
        if not os.path.exists(logo):
            st.error(f"Logo file '{logo}' not found.")
            return
    col1, col2, col3 = st.columns(3)
    with col1:
        st.image("navy1.png", width=110)
    with col2:
        st.image("navy2.png", width=95)
    with col3:
        st.image("mii.png", width=200)

def display_footer_logo():
    """Display logo at the bottom."""
    logo_path = "iema.png"
    if not os.path.exists(logo_path):
        st.error(f"Logo file 'iema.png' not found.")
        return
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.image(logo_path, width=100, caption="")

def user_management_page():
    """Display user management page for admins."""
    apply_background()
    st.markdown('<div class="main-content">', unsafe_allow_html=True)
    display_logos()
    st.markdown("<h1 style='text-align: center; color: orange;'>User Management</h1>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; color: white;'>Powered by IEMA AI</h2>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: green;'>A product of IEMA Research & Development Pvt. Ltd.</h3>", unsafe_allow_html=True)

    # Load user data
    if os.path.exists(USER_DATA_FILE):
        try:
            with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
                USERS = json.load(f).get('users', {})
        except Exception as e:
            logger.error(f"Failed to load user data: {e}")
            USERS = {"admin": {"password": "admin", "role": "admin", "history": []}}
    else:
        USERS = {"admin": {"password": "admin", "role": "admin", "history": []}}

    def save_user_data():
        """Save user data to JSON file."""
        try:
            with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump({"users": USERS}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save user data: {e}")
            st.error(f"Failed to save user data: {e}")

    st.subheader("Add New User")
    with st.form("add_user_form"):
        new_username = st.text_input("New Username")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        role = st.selectbox("Role", ["user", "admin"])
        add_btn = st.form_submit_button("Add User")
        if add_btn:
            try:
                if not new_username or not new_password or not confirm_password:
                    st.error("Username, password, and confirm password cannot be empty.")
                elif new_password != confirm_password:
                    st.error("New password and confirm password do not match.")
                elif new_username in USERS:
                    st.error("Username already exists.")
                else:
                    USERS[new_username] = {
                        "password": new_password,
                        "role": role,
                        "history": []
                    }
                    save_user_data()
                    st.success(f"User {new_username} added successfully with role {role}!")
            except Exception as e:
                logger.error(f"User addition failed: {e}")
                st.error("An error occurred while adding the user.")

    st.subheader("Existing Users")
    try:
        user_data = [{"Username": username, "Role": user_info["role"]} for username, user_info in USERS.items()]
        user_df = pd.DataFrame(user_data)
        st.table(user_df)
    except Exception as e:
        logger.error(f"Failed to display user table: {e}")
        st.error("Failed to display user list.")

    st.subheader("Delete User")
    with st.form("delete_user_form"):
        usernames = [u for u in USERS.keys() if u != "admin" and u != st.session_state.get('username', '')]
        user_to_delete = st.selectbox("Select User to Delete", usernames if usernames else ["No users available"])
        delete_btn = st.form_submit_button("Delete User")
        if delete_btn and user_to_delete != "No users available":
            try:
                del USERS[user_to_delete]
                save_user_data()
                st.success(f"User {user_to_delete} deleted successfully!")
                st.rerun()
            except Exception as e:
                logger.error(f"User deletion failed: {e}")
                st.error("An error occurred while deleting the user.")

    if st.button("Back to Audio Translator"):
        st.session_state['page'] = "translator"
        st.session_state['audio_input_key'] = str(uuid.uuid4())
        st.session_state['file_uploader_key'] = str(uuid.uuid4())
        st.session_state['viewing_history'] = False
        st.rerun()

    display_footer_logo()
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    user_management_page()