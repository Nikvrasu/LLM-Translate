import streamlit as st
import requests

st.set_page_config(layout="wide")
st.markdown("<style>textarea { font-size: 14px !important; }</style>", unsafe_allow_html=True)

if "style" not in st.session_state:
    st.session_state["style"] = "neutral"
if "output_text" not in st.session_state:
    st.session_state["output_text"] = ""

BACKEND_URL = "http://localhost:8000/api"

def call_assist_api(text, mode, weight=0.8, style="neutral"):
    endpoint = f"{BACKEND_URL}/assist"
    payload = {
        "original_text": text,
        "mode": mode,
        "weight": weight,
        "style": style
    }
    try:
        response = requests.post(endpoint, json=payload)
        response.raise_for_status()
        return response.json().get("revised_text", "")
    except requests.exceptions.HTTPError as e:
        st.error(f"HTTP Error: {e.response.status_code} - {e.response.text}")
        return f"Error: {e}"
    except Exception as e:
        st.error(f"Error contacting backend: {e}")
        return f"Error: {e}"

def save_chat_to_backend(username, title, input_text, output_text, mode, style, weight):
    endpoint = f"{BACKEND_URL}/user/saveChat"
    payload = {
        "username": username,
        "title": title,
        "input_text": input_text,
        "output_text": output_text,
        "mode": mode,
        "style": style,
        "weight": weight
    }
    try:
        response = requests.post(endpoint, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"HTTP Error saving chat: {e.response.status_code} - {e.response.text}")
        return None
    except Exception as e:
        st.error(f"Error saving chat: {e}")
        return None

def get_user_info(username, password):
    endpoint = f"{BACKEND_URL}/user/getUserInfo"
    try:
        response = requests.post(endpoint, json={"username": username, "password" : password})
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"HTTP Error fetching user info: {e.response.status_code} - {e.response.text}")
        return None
    except Exception as e:
        st.error(f"Error contacting backend for user info: {e}")
        return None

def generate_full_revision(text, style):
    return call_assist_api(text, "full", weight=0.8, style=style)

def grammar_check(text):
    return call_assist_api(text, "grammar", weight=0.8)

col_input, col_options = st.columns([3, 1])

with col_input:
    st.subheader("Input")
    tab_choice = st.radio("Choose Mode", ["Full Revision", "Grammar Check-Up"], horizontal=True)

if tab_choice == "Full Revision":
    st.session_state["active_tab"] = "Full Revision"
    input_text = st.text_area("Enter text for full revision:", height=300, value=st.session_state.get("current_input", ""))
    if st.button("Generate Full Revision"):
        if input_text:
            with st.spinner("Generating full revision..."):
                current_style = st.session_state.get("style", "neutral")
                output = call_assist_api(input_text, "full", 0.8, current_style)
                st.session_state["output_text"] = output
                st.session_state["current_input"] = input_text
                if st.session_state.get("registered_user"):
                    save_chat_to_backend(
                        st.session_state["registered_user"],
                        f"Full Revision - {input_text[:30]}...",
                        input_text, output, "full", current_style, 0.8
                    )
        else:
            st.warning("Please enter some text.")
elif tab_choice == "Grammar Check-Up":
    st.session_state["active_tab"] = "Grammar Check-Up"
    grammar_input_text = st.text_area("Enter text for grammar check:", height=300, value=st.session_state.get("current_grammar_input", ""))
    if st.button("Check Grammar"):
        if grammar_input_text:
            with st.spinner("Checking grammar..."):
                output = call_assist_api(grammar_input_text, "grammar", 0.8)
                st.session_state["output_text"] = output
                st.session_state["current_grammar_input"] = grammar_input_text
                if st.session_state.get("registered_user"):
                    save_chat_to_backend(
                        st.session_state["registered_user"],
                        f"Grammar Check - {grammar_input_text[:30]}...",
                        grammar_input_text, output, "grammar", "neutral", 0.8
                    )
        else:
            st.warning("Please enter some text.")

st.subheader("Output")
st.text_area("Generated output:", value=st.session_state["output_text"], height=300, key="output")

with col_options:
    # Only show style options when in Full Revision tab
    if st.session_state.get("active_tab") == "Full Revision":
        st.markdown("### Writing Style")
        styles = ["Academic", "Casual", "Formal", "Stylized", "Neutral"]

        for style in styles:
            if st.button(style):
                st.session_state["style"] = style.lower()

        if st.session_state.get("style"):
            st.markdown(f"**Selected:** {st.session_state['style'].capitalize()}")



# --- Sidebar: Registration/Login/Chats ---
def show_registration_form():
    st.sidebar.markdown("---\n### Register")
    reg_username = st.sidebar.text_input("New Username", key="reg_username")
    reg_password = st.sidebar.text_input("New Password", type="password", key="reg_password")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        submit_reg = st.button("Register", key="submit_reg_btn")
    with col2:
        cancel_reg = st.button("Cancel", key="cancel_reg_btn")
    
    if submit_reg and reg_username and reg_password:
        try:
            resp = requests.post(
                BACKEND_URL+"/user/register",
                json={"username": reg_username, "password": reg_password},
            )
            if resp.status_code == 200:
                st.sidebar.success("Registration successful! Please log in.")
                st.session_state["show_register"] = False
                st.session_state["show_login"] = True
                st.rerun()
            else:
                st.sidebar.error(f"Registration failed: {resp.text}")
        except Exception as e:
            st.sidebar.error(f"Error: {e}")
    elif submit_reg:
        st.sidebar.error("Please fill in both username and password")
    
    if cancel_reg:
        st.session_state["show_register"] = False
        st.session_state["show_login"] = True
        st.rerun()

def show_login_form():
    st.sidebar.markdown("---\n### Login")
    login_username = st.sidebar.text_input("Username", key="login_username")
    login_password = st.sidebar.text_input("Password", type="password", key="login_password")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        submit_login = st.button("Login", key="submit_login_btn")
    with col2:
        show_register = st.button("Register", key="show_register_btn")

    if submit_login and login_username and login_password:
        try:
            resp = requests.post(
                BACKEND_URL+"/user/login",
                json={"username": login_username, "password": login_password},
            )
            if resp.status_code == 200:
                st.sidebar.success("Login successful!")
                st.session_state["registered_user"] = login_username
                st.session_state["show_login"] = False
                st.session_state["show_register"] = False
                st.rerun()
            else:
                st.sidebar.error(f"Login failed: {resp.text}")
        except Exception as e:
            st.sidebar.error(f"Error: {e}")
    elif submit_login:
        st.sidebar.error("Please fill in both username and password")
    
    if show_register:
        st.session_state["show_register"] = True
        st.session_state["show_login"] = False
        st.rerun()

def show_saved_chats():
    st.sidebar.markdown("---")
    username = st.session_state.get("registered_user")
    st.sidebar.markdown(f"### Welcome, {username}!")
    
    if st.sidebar.button("Logout", key="logout_btn"):
        st.session_state["registered_user"] = None
        st.session_state["show_login"] = True
        st.session_state["current_input"] = ""
        st.session_state["current_grammar_input"] = ""
        st.session_state["output_text"] = ""
        st.rerun()
    
    st.sidebar.markdown("### Saved Chats")
    
    if username:
        user_info = get_user_info(username, st.session_state.get("login_password", ""))
        if user_info and "saved_chats" in user_info:
            chats = user_info["saved_chats"]
            if chats:
                sorted_chats = sorted(chats, key=lambda x: x.get("created_at", ""), reverse=True)
                
                for i, chat in enumerate(sorted_chats):
                    chat_id = chat.get("id", f"chat_{i}")
                    chat_title = chat.get("title", f"Chat {chat_id}")
                    
                    if st.sidebar.button(f"📝 {chat_title}", key=f"chat_btn_{chat_id}"):
                        if chat.get("mode") == "full":
                            st.session_state["current_input"] = chat.get("input_text", "")
                            st.session_state["current_grammar_input"] = ""
                        else:
                            st.session_state["current_grammar_input"] = chat.get("input_text", "")
                            st.session_state["current_input"] = ""
                        
                        st.session_state["output_text"] = chat.get("output_text", "")
                        st.session_state["style"] = chat.get("style", "neutral")
                        st.rerun()
            else:
                st.sidebar.info("No saved chats yet.")
        else:
            st.sidebar.info("Could not retrieve saved chats.")

# Main sidebar logic
if st.session_state.get("registered_user"):
    show_saved_chats()
elif st.session_state.get("show_register"):
    show_registration_form()
else:
    # Default to showing login form
    show_login_form()

