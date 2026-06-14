import streamlit as st
from google.cloud import texttospeech
import json
import os

st.title("🗣️ My TTS Web App")
st.write("Turn your text into an MP3 file using Google Cloud!")

# --- GOOGLE CREDENTIALS SETUP ---
# This block handles credentials locally AND safely prepares it for the cloud later.
if "GOOGLE_APPLICATION_CREDENTIALS_JSON" in st.secrets:
    # When running on the web, read the secret JSON string
    secret_dict = json.loads(st.secrets["GOOGLE_APPLICATION_CREDENTIALS_JSON"])
    with open("google_creds.json", "w") as f:
        json.dump(secret_dict, f)
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "google_creds.json"
else:
    # When running locally on your computer, look for your local file
    # Replace 'your-local-key.json' with your actual downloaded Google JSON key filename if testing locally
    if os.path.exists("your-local-key.json"):
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "your-local-key.json"

# --- USER INTERFACE ---
user_text = st.text_area("Enter the text you want to convert:", "Hello! I am testing my new app.")

voice_options = {
    "English (US) - Male": "en-US-Neural2-J",
    "English (US) - Female": "en-US-Neural2-F",
}
selected_voice = st.selectbox("Choose a voice style:", list(voice_options.keys()))

if st.button("Convert to MP3"):
    if not user_text.strip():
        st.warning("Please enter some text first.")
    else:
        with st.spinner("Generating audio..."):
            try:
                # Initialize the Google TTS Client
                client = texttospeech.TextToSpeechClient()

                # Set the text input to be synthesized
                synthesis_input = texttospeech.SynthesisInput(text=user_text)

                # Build the voice request
                voice = texttospeech.VoiceSelectionParams(
                    language_code="en-US", 
                    name=voice_options[selected_voice]
                )

                # Select the type of audio file you want returned
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3
                )

                # Perform the text-to-speech request
                response = client.synthesize_speech(
                    input=synthesis_input, voice=voice, audio_config=audio_config
                )

                # Save the output file
                output_filename = "output.mp3"
                with open(output_filename, "wb") as out:
                    out.write(response.audio_content)

                # Success display and audio player
                st.success("Audio generated successfully!")
                st.audio(output_filename, format="audio/mp3")

                # Download button
                with open(output_filename, "rb") as file:
                    st.download_button(
                        label="📥 Download MP3 File",
                        data=file,
                        file_name="tts_output.mp3",
                        mime="audio/mp3"
                    )
            except Exception as e:
                st.error(f"An error occurred: {e}")
                st.info("Note: If running locally, ensure your Google JSON credentials file matches the filename in the script.")