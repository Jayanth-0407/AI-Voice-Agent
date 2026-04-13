import streamlit as st
import torch
from audio_processor import transcribe_audio
from executor import execute_action
from ollama_llm import determine_intent

torch.classes.__path__=[]

if "messages" not in st.session_state:
    st.session_state.messages = [] #to store chat history
if "pending_intent" not in st.session_state:
    st.session_state.pending_intent = None #to store unconfirmed actions
if "transcribed_text" not in st.session_state:
    st.session_state.transcribed_text = None


st.set_page_config(page_title="Local AI Voice Agent", page_icon="🎙️", layout="wide")
st.title("Local Voice-Controlled AI Agent")
st.markdown("Speak or upload audio to command your local machine.")

# Audio input part
with st.sidebar:
    st.header("Audio Input")
    st.info("Provide your command via microphone or file upload.")

    audio_file = st.file_uploader("Upload Audio", type=['wav', 'mp3'])

    audio_mic = st.audio_input("Or record directly")

    active_audio = audio_mic if audio_mic else audio_file

    if active_audio and st.button("Process Command", type="primary"):
        with st.spinner("Transcribing audio... [cite: 39]"):
            #Transcribe
            text = transcribe_audio(active_audio.getvalue())
            st.session_state.transcribed_text = text
            
            st.session_state.messages.append({"role": "user", "content": f"🗣️ **Heard:** {text}"})
            
        with st.spinner("Analyzing intent... [cite: 40]"):
            #Determine user intent
            intent_data = determine_intent(text)
            st.session_state.pending_intent = intent_data

        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

#Human in the loop 
if st.session_state.pending_intent:
    intent_data = st.session_state.pending_intent
    
    #extract the list of commands
    commands = intent_data.get("commands", [intent_data]) 
    
    with st.chat_message("assistant"):
        st.markdown("### Action Required: Confirm Execution")
        st.markdown("**Detected Commands:**")
        
        # Loop through the array and display each command cleanly
        for idx, cmd in enumerate(commands):
            task_intent = cmd.get('intent', 'unknown_intent')
            task_desc = cmd.get('description', 'No description provided.')
            
            st.markdown(f"**{idx + 1}. {task_intent}**: {task_desc}")
            
            #Formatted Text Display
            params = cmd.get("parameters", {})
            if params:
                with st.expander(f"View Details for Task {idx + 1}"):
                    for key, value in params.items():
                        clean_key = key.replace('_', ' ').title()
                        st.markdown(f"**{clean_key}:**\n\n{value}")
        
        st.warning("Please confirm before executing these local actions.")
        
        # The Execution Buttons
        col1, col2 = st.columns([1, 5])
        with col1:
            if st.button("✅ Execute Tool", key="confirm_btn"):
                with st.spinner("Executing action locally..."):
                    # Pass the full intent_data to your new executor
                    result = execute_action(intent_data) 
                    success_msg = f"**Execution Complete:**\n\n{result}"
                    st.session_state.messages.append({"role": "assistant", "content": success_msg})
                    st.session_state.pending_intent = None
                    st.session_state.transcribed_text = None
                    st.rerun()
                    
        with col2:
            if st.button("❌ Cancel", key="cancel_btn"):
                st.session_state.messages.append({"role": "assistant", "content": "Action cancelled by user."})
                st.session_state.pending_intent = None
                st.session_state.transcribed_text = None
                st.rerun()