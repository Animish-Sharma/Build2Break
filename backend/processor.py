import os
import subprocess
import shutil
import json
import re
from datetime import datetime

# ------------------- Ollama interface -------------------
def call_ollama_model(prompt, model_name):
    process = subprocess.Popen(
        ["ollama", "run", model_name],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output, error = process.communicate(input=prompt)
    if process.returncode != 0:
        print("Ollama Error Output:", error)
        return ""
    print("LLM output:", output)
    return output.strip()


# ------------------- Utilities -------------------
def fix_json(raw):
    fixed = raw.replace("'", '"')
    fixed = re.sub(r",([}\]])", r"\1", fixed)
    first = fixed.find('{')
    last = fixed.rfind('}')
    if first != -1 and last != -1:
        fixed = fixed[first : last + 1]
    return fixed


def extract_python_code(raw):
    """Extract only Python code from LLM output, removing fences and extra text."""
    if not raw:
        return ""
    # remove markdown fences and leading English
    raw = re.sub(r"^.*?(```python|```|~{3,})\s*python?\s*\n?", "", raw, flags=re.DOTALL)
    raw = re.sub(r"\n?(```|~{3,})\s*$", "", raw)
    # split lines and find first import/class/def
    lines = raw.splitlines()
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip().startswith(("from ", "import ", "class ", "def ")):
            start_idx = i
            break
    code = "\n".join(lines[start_idx:]).strip()
    return code


def extract_scene_names(code_str):
    """Find all Scene classes defined in the code."""
    return re.findall(r"class\s+(\w+)\s*\(\s*Scene\s*\)", code_str)


# ------------------- Document processing -------------------
def get_document_category(text, model_name):
    prompt = (
        "Categorize this document into one of the following types: Mathematics, Research Paper, Literature, Novel, Poetry, "
        "Programming, Algorithm, Physics, Chemistry, Biology, Engineering, Economics, Geography, History, Law, Comic, Manga, Finance, "
        "Psychology, Philosophy, Art, Architecture, Design, Political Science, Data Science, Machine Learning, Statistics, Healthcare, "
        "Medicine, Environmental Science, Social Science, Technical Manual, Tutorial, Recipe, Legal Contract, Business Report, Patent, "
        "News, Doodle, Other.\n"
        f"Document text:\n{text[:2000]}\n"
        "Return ONLY the category name."
    )
    return call_ollama_model(prompt, model_name).strip()


def is_manim_category(category):
    return category.lower() in [
        "mathematics",
        "physics",
        "chemistry",
        "engineering",
        "data science",
        "statistics",
        "machine learning",
        "programming",
        "algorithm",
        "economics",
    ]


def summarize_by_category(text, category, model_name):
    prompt = (
        f"This is a {category} document. Extract the most important keywords (as a Python list), "
        f"and provide a detailed, self-contained summary (14-20 sentences, minimal jargon):\n\n{text}\n\n"
        "Return JSON with keys \"keywords\" and \"summary\"."
    )
    response = call_ollama_model(prompt, model_name)
    if not response.strip():
        return {"keywords": [], "summary": ""}
    if not re.match(r"\s*[\{$$]", response):
        return {"keywords": [], "summary": response}
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        fixed = fix_json(response)
        try:
            return json.loads(fixed)
        except Exception:
            print("LLM output parse error:", response)
            return {"keywords": [], "summary": response}


# ------------------- Manim code generation -------------------
def get_llm_video_code(summary, category, model_name):
    prompt = f"""Generate a SINGLE complete Manim Community v0.19+ Python scene that explains this {category} topic.

CRITICAL REQUIREMENTS:
1. Create EXACTLY ONE scene class (inherit from Scene)
2. Video must be 50-60 seconds long
3. Use ONLY FadeIn to introduce objects and FadeOut to remove them
4. NO overlapping animations - wait for previous animations to complete
5. Include clear text explanations with proper timing
6. Use self.wait() between animations (0.5-1 second waits)
7. Start scene with title, end with conclusion
8. Use proper Manim v0.19+ syntax (NO deprecated methods)
9. All imports must be correct (from manim import *)
10. No voiceover or external dependencies
11. Make sure no text or shapes go out of screen bounds
12. Keep it visually engaging
11. Two Contents should never overlap - use self.wait() between animations
12. Make sure no text or shapes go out of screen bounds
13. Use only built-in colors: BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE (NOT strings)
14. Make it Visually Engaging - use proper timing and positioning
15. Use graphs, make explanations clear
16. Break long text into multiple shorter Text objects, make sure no text goes out of screen
17. Use your creativity to make it visually appealing
18. Use your knowledge of the topic to include important concepts
19. If any text went out of screen, fix it
20. If a text is too long or big for the screen, break it into multiple smaller texts

CORRECT SYNTAX FOR TEXT (v0.19+):
- For regular text: Text("Your text here").scale(0.7)
- For LaTeX math ONLY: MathTex(r"x^2 + y^2 = r^2").scale(0.8)
- For regular text (NO LaTeX): Tex(r"Plain text here").scale(0.7)
- NEVER mix regular text with LaTeX special characters
- NEVER use font, font_size parameters
- Use .scale() to resize text
- Use .move_to() for positioning

LATEX RULES (CRITICAL):
- Use MathTex ONLY for mathematical formulas
- Use Text for ALL regular English text (NOT Tex or MathTex)
- In LaTeX strings, escape special characters: \\%, \\$, \\&, \\_, \\{{, \\}}
- NEVER use raw special characters in LaTeX: %, $, &, _, {{, }}
- Use double backslash for LaTeX commands: r"\\alpha", r"\\sum"
- Always use raw strings: r"..." for any LaTeX content
- Keep LaTeX simple - avoid complex formatting

TEXT GUIDELINES:
- Use Text() for titles, descriptions, explanations
- Use MathTex() ONLY for actual math equations
- If unsure, use Text() - it's safer than Tex/MathTex
- Break long text into multiple shorter Text objects

CORRECT EXAMPLES:
✓ title = Text("Probability Distribution").scale(0.8)
✓ equation = MathTex(r"f(x) = \\frac{{1}}{{\\sigma \\sqrt{{2\\pi}}}}").scale(0.7)
✓ description = Text("This shows the normal distribution").scale(0.6)
✓ label = Text("Mean = 0, Variance = 1").scale(0.5)

WRONG EXAMPLES (WILL CAUSE ERRORS):
✗ Tex(r"A continuous random variable X is characterized...")  # Use Text() instead
✗ MathTex("x^2")  # Missing r prefix
✗ MathTex(r"The value is $x^2$")  # $ symbols not allowed
✗ Text("Probability", font="Arial")  # No font parameter

CORRECT COLOR USAGE:
- Use built-in colors: BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE
- Apply colors: obj.set_color(BLUE)
- NEVER use string colors like "blue" or "#0000FF"

STRUCTURE:
- Title using Text() (FadeIn, wait 2s, FadeOut)
- Introduction using Text() (FadeIn, wait 2s, FadeOut)
- Main content (3-4 concepts with visuals, each: FadeIn, wait 2-3s, FadeOut)
- Use MathTex only for actual equations
- Conclusion using Text() (FadeIn, wait 2s, FadeOut)

Return ONLY pure Python code with NO markdown, NO explanations, NO comments outside code.

SUMMARY:
{summary}

Generate the code now:"""
    
    raw = call_ollama_model(prompt, model_name)
    return extract_python_code(raw)




# ------------------- Manim execution -------------------
def save_and_run_manim(code_str, uploads_base_dir="uploads/manim"):
    """Execute Manim code and return the path to the generated video."""
    import tempfile
    
    # Create timestamped directory for final video output only
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_dir = os.path.join(uploads_base_dir, timestamp)
    os.makedirs(output_dir, exist_ok=True)

    # Extract clean Python code
    code_str = extract_python_code(code_str)
    
    # Extract scene name
    scene_names = extract_scene_names(code_str)
    if not scene_names:
        raise ValueError("No Scene class found in generated code")
    
    scene_name = scene_names[0]  # Use only the first scene

    # Use system temp directory (outside FastAPI monitoring)
    with tempfile.TemporaryDirectory(prefix="manim_") as temp_dir:
        # Write Python script to temp location
        py_path = os.path.join(temp_dir, "manim_script.py")
        with open(py_path, "w", encoding="utf-8") as f:
            f.write(code_str)

        # Run Manim with temp directory for all intermediate files
        cmd = [
            "manim",
            "-qh",               # High quality (1080p) rendering preset
            "--format=mp4",       # Output format
            "--fps", "60",        # 60 frames per second
            "--media_dir", temp_dir,
            py_path,
            scene_name
            ]
        
        print(f"Running Manim command: {' '.join(cmd)}")
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        print("Manim stdout:", proc.stdout)
        if proc.stderr:
            print("Manim stderr:", proc.stderr)
        
        if proc.returncode != 0:
            raise RuntimeError(f"Manim failed with code {proc.returncode}:\n{proc.stderr}")

        # Find the generated video file in temp directory
        video_file = None
        for root, _, files in os.walk(temp_dir):
            for file in files:
                if file.endswith(".mp4"):
                    video_file = os.path.join(root, file)
                    break
            if video_file:
                break

        if not video_file:
            raise FileNotFoundError("No video file was generated by Manim")

        # Copy video to final output directory with clean name
        final_video_name = f"manim_video_{timestamp}.mp4"
        final_video_path = os.path.join(output_dir, final_video_name)
        shutil.copy2(video_file, final_video_path)
        
        # Temp directory and all files automatically deleted when exiting context
    
    print(f"Video successfully generated: {final_video_path}")
    return final_video_path


def run_manim_code_loop(code, model_name="llama3", max_attempts=5):
    """Attempt to run Manim code with automatic error fixing."""
    attempts = max_attempts
    
    while attempts > 0:
        try:
            video_path = save_and_run_manim(code)
            if video_path and os.path.exists(video_path):
                print(f"✓ Success! Video generated at: {video_path}")
                return video_path, code
        except Exception as e:
            error_msg = str(e)
            print(f"✗ Attempt {max_attempts - attempts + 1} failed: {error_msg}")

            # Extract specific error type for better fixes
            if "latex error" in error_msg.lower() or "converting to dvi" in error_msg.lower():
                error_hint = """
⚠️ LATEX ERROR: This is caused by invalid LaTeX syntax.
FIXES:
- Use Text() for ALL regular text (NOT Tex or MathTex)
- Use MathTex() ONLY for mathematical equations
- In LaTeX, escape special chars: \\%, \\$, \\&, \\_, \\{{, \\}}
- Use double backslash in commands: r"\\alpha", r"\\frac{{a}}{{b}}"
- NO dollar signs ($) in LaTeX strings
- Always use raw strings: r"..." for LaTeX"""
            elif "unexpected keyword argument 'font'" in error_msg:
                error_hint = "\n⚠️ FONT ERROR: Remove ALL font/font_size parameters. Use .scale() instead."
            elif "TextMobject" in error_msg or "TexMobject" in error_msg:
                error_hint = "\n⚠️ DEPRECATED: Replace TextMobject with Text, TexMobject with MathTex."
            elif "module 'manim' has no attribute" in error_msg:
                error_hint = "\n⚠️ IMPORT ERROR: Check that all classes are imported from manim correctly."
            else:
                error_hint = ""

            # Create detailed fix prompt
            fix_prompt = f"""The following Manim code has CRITICAL ERRORS. Fix it to work perfectly with Manim Community v0.19+.

ERROR MESSAGE:
{error_msg}{error_hint}

MANDATORY FIXES FOR v0.19+:

TEXT AND LATEX RULES (MOST IMPORTANT):
1. Use Text() for ALL regular English text and descriptions
2. Use MathTex() ONLY for actual mathematical equations
3. NEVER use Tex() for regular text - it expects LaTeX format
4. In MathTex, escape special characters: \\%, \\$, \\&, \\_, \\{{, \\}}
5. Use double backslash for LaTeX commands: r"\\alpha", r"\\sum", r"\\frac{{a}}{{b}}"
6. NO dollar signs ($) allowed in LaTeX strings
7. Always use raw strings (r"...") for any LaTeX content
8. NEVER use font, font_size parameters - use .scale() instead
9. Two Contents should never overlap - use self.wait() between animations
10. Make sure no text or shapes go out of screen bounds
11. Use only built-in colors: BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE (NOT strings)
12. Make it Visually Engaging - use proper timing and positioning
13. Dont use graphs
14. Break long text into multiple shorter Text objects
15. Use your creativity to make it visually appealing
16. Use your knowledge of the topic to include important concepts
20. If a text is too long or big for the screen, break it into multiple smaller texts

CORRECT TEXT EXAMPLES:
✓ title = Text("Probability Distribution").scale(0.8)
✓ description = Text("A continuous random variable").scale(0.6)
✓ label = Text("This represents the mean").scale(0.5)
✓ equation = MathTex(r"f(x) = \\frac{{1}}{{\\sigma \\sqrt{{2\\pi}}}}").scale(0.7)
✓ formula = MathTex(r"P(a < X < b) = \\int_a^b f(x)dx").scale(0.6)

WRONG EXAMPLES (CAUSE LATEX ERRORS):
✗ Tex(r"A continuous random variable X...")  # Use Text() instead!
✗ MathTex("x^2")  # Missing r prefix
✗ MathTex(r"The probability is $x^2$")  # No $ signs!
✗ MathTex(r"Value = x")  # Should be \\{{x\\}}
✗ Text("Title", font="Arial")  # No font parameter
✗ Tex("Normal text")  # Use Text(), not Tex()

OTHER MANDATORY RULES:
- NEVER use TextMobject or TexMobject (use Text or MathTex)
- Colors must be constants: BLUE, RED, GREEN (NOT strings)
- Use .set_color(COLOR) to apply colors
- Position with .move_to(position) or .shift(direction)
- SINGLE Scene class only
- 50-60 seconds duration
- ONLY FadeIn and FadeOut animations
- Use self.wait() between animations

STRATEGY TO FIX LATEX ERRORS:
1. Find all Tex() calls with regular text → Replace with Text()
2. Find all MathTex() without r prefix → Add r prefix
3. Find special characters in MathTex → Escape with backslash
4. Find $ symbols in LaTeX → Remove them
5. Find single backslashes → Make them double backslashes
6. Keep MathTex ONLY for actual math equations

REQUIREMENTS:
1. Create EXACTLY ONE scene class (inherit from Scene)
2. Video must be 50-60 seconds long and should not be less that 20 seconds, if it is use your knowledge to increase the size
3. Use ONLY FadeIn to introduce objects and FadeOut to remove them
4. NO overlapping animations - wait for previous animations to complete
5. Include clear text explanations with proper timing
6. Use self.wait() between animations (0.5-1 second waits)
7. Start scene with title, end with conclusion
8. Use proper Manim v0.19+ syntax (NO deprecated methods)
9. All imports must be correct (from manim import *)
10. No voiceover or external dependencies
11. Make sure no text or shapes go out of screen bounds
12. Keep it visually engaging
11. Two Contents should never overlap - use self.wait() between animations
12. Make sure no text or shapes go out of screen bounds
13. Use only built-in colors: BLUE, RED, GREEN, YELLOW, PURPLE, ORANGE, WHITE (NOT strings)
14. Make it Visually Engaging - use proper timing and positioning
15. Use graphs, make explanations clear
16. Break long text into multiple shorter Text objects, make sure no text goes out of screen
17. Use your creativity to make it visually appealing
18. Use your knowledge of the topic to include important concepts
19. If any text went out of screen, fix it
20. If a text is too long or big for the screen, break it into multiple smaller texts

Return ONLY the corrected Python code with NO markdown, NO explanations.

BROKEN CODE:
{code}

FIXED CODE:"""
            
            fixed_code = call_ollama_model(fix_prompt, model_name)
            code = extract_python_code(fixed_code)
            
            if not code or len(code) < 50:
                print("✗ LLM returned invalid code, retrying...")
                attempts -= 1
                continue

        attempts -= 1

    print(f"✗ Failed to generate valid video after {max_attempts} attempts")
    return None, code


# ------------------- Doodle script generation -------------------
def get_doodle_script(summary, category, model_name):
    prompt = (
        f"Write a step-by-step doodle video script explaining this {category} topic "
        f"with camera directions, major objects, and narration.\n"
        f"SUMMARY:\n{summary}\nReply only with plain script, no markdown."
    )
    return call_ollama_model(prompt, model_name).strip()