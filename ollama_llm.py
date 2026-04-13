import ollama
import json

# Using llama3.2

MODEL_NAME = "llama3.2"

SYSTEM_PROMPT = SYSTEM_PROMPT = """
You are the routing brain of a local AI agent. Your sole purpose is to analyze the user's transcribed audio text and extract ALL requested actions.

You MUST respond ONLY with a valid JSON object. Do not include markdown formatting, conversational filler, or explanations. 

The JSON must follow this exact schema containing an array of commands:
{
    "commands": [
        {
            "intent": "create_file" | "write_code" | "summarize_text" | "general_chat",
            "description": "A brief 1-sentence explanation of this specific action.",
            "parameters": {
                // Depends on the intent
            }
        }
    ]
}

INTENT RULES:
1. "create_file": {"filename": "name of file with extension"}
2. "write_code": {"filename": "name of file", "code_content": "the raw code or text to be written"}
3. "summarize_text": {"text_to_summarize": "the core text extracted from the prompt"}
4. "general_chat": THE CATCH-ALL. You MUST use this for ANY questions, explanations, greetings, or conversational rambling. If the user asks "What is...", "How does...", or requests information, USE THIS INTENT.
   - parameters required: {"response": "your highly detailed conversational reply answering their question"}

CRITICAL INSTRUCTION FOR COMPOUND COMMANDS:
If the user asks to perform an action AND save it (e.g., "Summarize this and save to summary.txt"), you must generate TWO commands in the array:
1. "summarize_text" to acknowledge the summary.
2. "write_code" where the `code_content` parameter contains the actual summary you generated.
"""

def determine_intent(user_text: str) -> dict:

    if not user_text:
        return {"intent": "general_chat", "description": "No text provided.", "parameters": {"response": "I didn't catch that."}}

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': f"User Command: {user_text}"}
            ],
            format='json'
        )
        
        result_str = response['message']['content']
        intent_data = json.loads(result_str)
        return intent_data
        
    except Exception as e:
        #Graceful degradation
        return {
            "intent": "general_chat", 
            "description": "Error processing LLM intent.", 
            "parameters": {"response": f"My brain encountered an error: {str(e)}"}
        }