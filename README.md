# 🎙️ Voice-Controlled Local AI Agent

A fully local, privacy-first AI agent that accepts voice commands, intelligently parses them into structured intents using a local LLM, and safely executes system-level operations like file creation and code generation.

## 🌟 Key Features
* **100% Local Inference:** No external APIs are used for transcription or intelligence, ensuring complete data privacy.
* **Compound Commands:** Capable of parsing and executing multiple instructions from a single voice prompt (e.g., "Write a python script and save it to a file").
* **Human-in-the-Loop (HITL):** Pauses execution and requires explicit user confirmation via the UI before any local file operations occur.
* **Graceful Degradation:** Safely falls back to a conversational chat agent if the user provides a prompt that doesn't match a specific tool intent.
* **Sandboxed Execution:** All file and code generation is strictly contained within a dedicated `output/` directory to prevent accidental system overwrites.

## 🏗️ Architecture & Tech Stack
1. **Frontend & State Management:** [Streamlit](https://streamlit.io/) handles the UI, audio capture, and stateful chat memory.
2. **Speech-to-Text (STT):** [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) (`small.en` model) for better accuracy and CPU-optimized local transcription.
3. **Intent Routing (LLM):** [Ollama](https://ollama.com/) running **Llama 3.2 (1B)**. Chosen for its incredibly lightweight footprint and superior ability to consistently output strict JSON structures.
4. **Tool Execution:** Pure Python with robust error handling and path sanitization.

### Project Structure
```text
.
├── app.py                # Streamlit UI and state machine
├── audio_processor.py    # Faster-Whisper transcription engine
├── ollama_llm.py         # Llama 3.2 system prompts and JSON routing
├── executor.py           # Python tool execution and file safety logic
├── requirements.txt      # Dependency list
├── .gitignore            # Git ignore rules
└── output/               # Sandboxed directory for agent-generated files
