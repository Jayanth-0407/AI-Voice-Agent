import os
import tempfile
from faster_whisper import WhisperModel

MODEL_SIZE = "small.en"  # "small.en" is faster.


print(f"Loading Whisper model '{MODEL_SIZE}' into memory...")
whisper_model = WhisperModel(
    model_size_or_path=MODEL_SIZE, 
    device="cpu", 
    compute_type="int8"
)
print("Whisper model loaded successfully.")

def transcribe_audio(audio_bytes: bytes):

    if not audio_bytes:
        return ""

    #Creating a temporary file that deletes itself automatically when closed
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
        temp_audio.write(audio_bytes)
        temp_audio_path = temp_audio.name

    try:
        #Running inference on the temporary file
        segments, info = whisper_model.transcribe(
            audio=temp_audio_path,
            beam_size=5,
            language="en",
            condition_on_previous_text=False
        )
        
        #Segments is a generator, so we must iterate through it to get the text
        transcription = []
        for segment in segments:
            transcription.append(segment.text)
            
        final_text = "".join(transcription).strip()
        return final_text

    finally:
        #Guarantees that temporary file is deleted even if the model crashes
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)