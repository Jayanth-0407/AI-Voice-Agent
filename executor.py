import os

OUTPUT_DIR = "output"

# Ensure the output directory exists when this module is loaded
os.makedirs(OUTPUT_DIR, exist_ok=True)

def _sanitize_filename(filename: str) -> str:
    return os.path.basename(filename)

def execute_create_file(parameters: dict) -> str:
    filename = _sanitize_filename(parameters.get("filename", "untitled.txt"))
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("") # Create an empty file
        
    return f"Created empty file at `{filepath}`."

def execute_write_code(parameters: dict) -> str:
    filename = _sanitize_filename(parameters.get("filename", "script.py"))
    code_content = parameters.get("code_content", "# No code generated")
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(code_content)
        
    return f"Successfully wrote code to `{filepath}`."

def execute_summarize_text(parameters: dict) -> str:
    # In a fully fleshed-out app, you might pass this back to the LLM for a dedicated summary.
    # For now, we will assume the LLM did the summarizing in the parameters, or we just echo it.
    text = parameters.get("text_to_summarize", "")
    return f"**Summary Execution:**\nThe agent processed the text. (Text length: {len(text)} characters)."

def execute_general_chat(parameters: dict) -> str:
    response = parameters.get("response", "I have nothing to say.")
    return f"**Agent:** {response}"

def execute_action(intent_data: dict) -> str:
    """
    Takes the JSON dictionary containing an array of commands and executes them sequentially.
    """
    commands = intent_data.get("commands", [])
    if "intent" in intent_data and not commands:
        commands = [intent_data]

    results = []
    
    for command in commands:
        # get the intent, default to general_chat if the LLM forgot the key entirely
        intent = command.get("intent", "general_chat")
        parameters = command.get("parameters", {})
        
        # If the intent is None or a hallucinated word, force it to general_chat
        valid_intents = ["create_file", "write_code", "summarize_text", "general_chat"]
        if intent not in valid_intents:
            intent = "general_chat" 
            if "response" not in parameters:
                parameters["response"] = "I processed your request, but I wasn't sure how to categorize it."
        
        try:
            if intent == "create_file":
                results.append(execute_create_file(parameters))
            elif intent == "write_code":
                results.append(execute_write_code(parameters))
            elif intent == "summarize_text":
                results.append(execute_summarize_text(parameters))
            elif intent == "general_chat":
                results.append(execute_general_chat(parameters))
                
        except Exception as e:
            results.append(f"Task '{intent}' failed: {str(e)}")
            
    return "\n\n".join(results)