
import streamlit as st
import json
import os
import html
from datetime import datetime
from groq import Groq

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="LinguaTranslate",
    page_icon="🌍",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #101c35, #172c4d);
    color: white;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: bold;
    color: #55c7ff;
}

.subtitle {
    text-align: center;
    font-size: 18px;
    color: #d0e5ff;
}

.result-box {
    background-color: #203b60;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #3989c9;
    font-size: 20px;
    color: white;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.stButton button {
    border-radius: 10px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LANGUAGE OPTIONS
# ==========================================

LANGUAGES = {
    "English": "English",
    "Kannada": "Kannada",
    "Hindi": "Hindi",
    "Tamil": "Tamil",
    "Telugu": "Telugu",
    "Malayalam": "Malayalam",
    "Marathi": "Marathi",
    "Bengali": "Bengali",
    "Gujarati": "Gujarati",
    "Punjabi": "Punjabi",
    "Urdu": "Urdu",
    "French": "French",
    "German": "German",
    "Spanish": "Spanish",
    "Japanese": "Japanese",
    "Chinese (Simplified)": "Simplified Chinese",
    "Arabic": "Arabic",
    "Russian": "Russian",
    "Korean": "Korean",
    "Italian": "Italian",
    "Portuguese": "Portuguese"
}


# ==========================================
# HISTORY DATABASE
# ==========================================

HISTORY_FILE = "translation_history.json"


def load_history():

    if os.path.exists(HISTORY_FILE):

        try:
            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

                if isinstance(data, list):
                    return data

                return []

        except (json.JSONDecodeError, OSError):
            return []

    return []


def save_history(history):

    try:
        with open(
            HISTORY_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                history,
                file,
                ensure_ascii=False,
                indent=4
            )

        return True

    except OSError:
        return False


# ==========================================
# GROQ AI TRANSLATION FUNCTION
# ==========================================

def translate_text(text, source, target):

    try:

        if not text.strip():
            return None, "Please enter some text."

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            return None, (
                "Groq API key not found. "
                "Please set your GROQ_API_KEY."
            )

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(

            model="openai/gpt-oss-120b",

            messages=[
                {
                    "role": "system",

                    "content": (
                        "You are a professional multilingual translator. "
                        "Translate the user's text accurately from "
                        "the specified source language into the "
                        "specified target language. "
                        "Preserve the original meaning, tone and formatting. "
                        "For Kannada, use natural Kannada script. "
                        "Return only the translated text. "
                        "Do not include explanations, introductions "
                        "or quotation marks around the translation."
                    )
                },

                {
                    "role": "user",

                    "content": (
                        f"Source language: {source}\n"
                        f"Target language: {target}\n\n"
                        f"Text to translate:\n{text}"
                    )
                }
            ],

            temperature=0.2,
            max_tokens=2000
        )

        translated_text = (
            response.choices[0].message.content
        )

        if not translated_text:
            return None, "No translation received from Groq."

        return translated_text.strip(), None

    except Exception as error:

        return None, f"Groq API Error: {str(error)}"


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🌍 LinguaTranslate</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Break language barriers with smart translation'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🌍 LinguaTranslate")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Translator",
        "Translation History",
        "About"
    ]
)

st.sidebar.markdown("---")

st.sidebar.info(
    "Python College Project\n\n"
    "Powered by Groq AI"
)


# ==========================================
# TRANSLATOR PAGE
# ==========================================

if menu == "Translator":

    st.header("🌐 Language Translator")

    col1, col2 = st.columns(2)

    with col1:

        source_language = st.selectbox(
            "Translate from",
            list(LANGUAGES.keys()),
            index=0
        )

    with col2:

        target_language = st.selectbox(
            "Translate to",
            list(LANGUAGES.keys()),
            index=1
        )

    source_code = LANGUAGES[source_language]
    target_code = LANGUAGES[target_language]

    st.markdown("### ✍️ Enter your text")

    source_text = st.text_area(
        "Source text",
        height=150,
        placeholder="Type something to translate..."
    )

    # TRANSLATE BUTTON

    if st.button(
        "🌐 Translate Now",
        use_container_width=True
    ):

        if not source_text.strip():

            st.warning(
                "Please enter text before translating."
            )

        elif source_language == target_language:

            st.warning(
                "Please select two different languages."
            )

        else:

            with st.spinner(
                "🤖 Groq AI is translating your text..."
            ):

                translated_text, error = translate_text(
                    source_text,
                    source_code,
                    target_code
                )

            if error:

                st.error(error)

            else:

                st.success("Translation completed!")

                st.markdown("### 🌐 Translation")

                safe_translation = html.escape(
                    translated_text
                )

                st.markdown(
                    f'<div class="result-box">'
                    f'{safe_translation}'
                    f'</div>',
                    unsafe_allow_html=True
                )

                # SAVE TRANSLATION HISTORY

                history = load_history()

                history.insert(
                    0,
                    {
                        "source_language": source_language,
                        "target_language": target_language,
                        "source_text": source_text,
                        "translated_text": translated_text,
                        "date": datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    }
                )

                history = history[:100]

                if save_history(history):

                    st.session_state[
                        "last_translation"
                    ] = translated_text

                    st.session_state[
                        "last_source"
                    ] = source_text

                else:

                    st.warning(
                        "Translation succeeded, but history "
                        "could not be saved."
                    )

    # DISPLAY LAST TRANSLATION

    if "last_translation" in st.session_state:

        st.markdown("### 📋 Copy Translation")

        st.text_area(
            "Translated text",
            value=st.session_state["last_translation"],
            height=100,
            key="copy_translation_area"
        )

        st.caption(
            "Select the translated text above and copy it."
        )


# ==========================================
# TRANSLATION HISTORY PAGE
# ==========================================

elif menu == "Translation History":

    st.header("📚 Translation History")

    history = load_history()

    if history:

        st.write(
            f"Total translations: {len(history)}"
        )

        for index, item in enumerate(history):

            with st.expander(
                f"{item.get('source_language', 'Unknown')} "
                f"→ {item.get('target_language', 'Unknown')} "
                f"| {item.get('date', '')}"
            ):

                st.markdown("**Original Text:**")

                st.write(
                    item.get("source_text", "")
                )

                st.markdown("**Translated Text:**")

                st.write(
                    item.get("translated_text", "")
                )

        st.markdown("---")

        if st.button("🗑️ Clear History"):

            if save_history([]):

                st.success(
                    "Translation history cleared!"
                )

                st.rerun()

            else:

                st.error(
                    "Unable to clear translation history."
                )

    else:

        st.info(
            "No translation history available yet. "
            "Start translating to see your history here."
        )


# ==========================================
# ABOUT PAGE
# ==========================================

elif menu == "About":

    st.header("ℹ️ About LinguaTranslate")

    st.write("""
    LinguaTranslate is a Python-based AI language
    translation application developed using Streamlit
    and the Groq AI API.

    ### Features

    - AI-powered text translation
    - Multiple Indian languages
    - International language support
    - Translation history
    - Clear translation history
    - Modern user interface
    - Error handling

    ### Technologies Used

    - Python
    - Streamlit
    - Groq AI API
    - JSON Database
    """)

    st.success(
        "LinguaTranslate | Python College Project"
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <center>
        🌍 LinguaTranslate |
        Developed using Python and Groq AI
    </center>
    """,
    unsafe_allow_html=True
)
