"""
Doodle Script Generation Module
Handles AI-powered doodle video script generation
"""


def get_doodle_script(summary, category, model_name, llm_call_func):
    """
    Generate a doodle video script from summary using LLM.
    
    Args:
        summary: Text summary of the content
        category: Category of the document
        model_name: Name of the Ollama model to use
        llm_call_func: Function to call LLM (e.g., call_ollama_model)
    
    Returns:
        Generated doodle script as string
    """
    prompt = (
        f"Write a detailed step-by-step doodle video script for explaining this {category} topic.\n\n"
        f"The script should include:\n"
        f"1. Scene-by-scene breakdown\n"
        f"2. Visual elements to draw (simple doodles, diagrams, text)\n"
        f"3. Camera directions (zoom in, pan, focus on)\n"
        f"4. Narration/voiceover text for each scene\n"
        f"5. Timing suggestions (duration for each scene)\n"
        f"6. Transitions between scenes\n\n"
        f"Format:\n"
        f"SCENE X: [Scene Title]\n"
        f"Duration: [X seconds]\n"
        f"Visual: [What to draw/show]\n"
        f"Camera: [Camera movement/focus]\n"
        f"Narration: [What to say]\n"
        f"Transition: [How to move to next scene]\n\n"
        f"Make it engaging, clear, and easy to follow. Keep total video length around 60-90 seconds.\n\n"
        f"SUMMARY:\n{summary}\n\n"
        f"Reply only with the plain script format above, no markdown or extra formatting."
    )
    return llm_call_func(prompt, model_name).strip()


def get_doodle_storyboard(summary, category, model_name, llm_call_func):
    """
    Generate a visual storyboard description for doodle video.
    
    Args:
        summary: Text summary of the content
        category: Category of the document
        model_name: Name of the Ollama model to use
        llm_call_func: Function to call LLM
    
    Returns:
        Storyboard description as string
    """
    prompt = (
        f"Create a visual storyboard for a doodle-style explainer video about this {category} topic.\n\n"
        f"For each frame, describe:\n"
        f"- Frame number and title\n"
        f"- Key visual elements (simple drawings, icons, text)\n"
        f"- Hand movements (what's being drawn)\n"
        f"- Main message/concept\n\n"
        f"Keep it to 6-8 frames, each 10-15 seconds.\n\n"
        f"SUMMARY:\n{summary}\n\n"
        f"Reply with a clear frame-by-frame breakdown."
    )
    return llm_call_func(prompt, model_name).strip()


def get_doodle_narration(summary, category, model_name, llm_call_func):
    """
    Generate narration script only for doodle video.
    
    Args:
        summary: Text summary of the content
        category: Category of the document
        model_name: Name of the Ollama model to use
        llm_call_func: Function to call LLM
    
    Returns:
        Narration script as string
    """
    prompt = (
        f"Write a clear, engaging narration script for a 60-90 second doodle explainer video about this {category} topic.\n\n"
        f"Requirements:\n"
        f"- Conversational and friendly tone\n"
        f"- Break into short segments (10-15 seconds each)\n"
        f"- Include natural pauses for visuals\n"
        f"- Start with a hook, end with a conclusion\n"
        f"- Avoid jargon, keep it simple\n\n"
        f"SUMMARY:\n{summary}\n\n"
        f"Reply with just the narration text, segmented by [PAUSE] markers."
    )
    return llm_call_func(prompt, model_name).strip()


def get_doodle_drawing_instructions(summary, category, model_name, llm_call_func):
    """
    Generate specific drawing instructions for doodle video.
    
    Args:
        summary: Text summary of the content
        category: Category of the document
        model_name: Name of the Ollama model to use
        llm_call_func: Function to call LLM
    
    Returns:
        Drawing instructions as string
    """
    prompt = (
        f"Create detailed drawing instructions for a whiteboard/doodle style video explaining this {category} topic.\n\n"
        f"For each drawing element, specify:\n"
        f"1. What to draw (simple shapes, icons, text)\n"
        f"2. When to draw it (timestamp)\n"
        f"3. Where on the canvas (position)\n"
        f"4. Color/style suggestions\n"
        f"5. Drawing order/sequence\n\n"
        f"Keep drawings simple - stick figures, basic shapes, arrows, text.\n\n"
        f"SUMMARY:\n{summary}\n\n"
        f"Reply with numbered drawing instructions in order."
    )
    return llm_call_func(prompt, model_name).strip()