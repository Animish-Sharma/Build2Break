import subprocess
import re

def call_ollama_model(prompt, model_name):
    process = subprocess.Popen(
        ["ollama", "run", model_name],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )
    output, error = process.communicate(input=prompt)
    if process.returncode != 0:
        print("Ollama error:", error)
        return ""
    print("LLM output:", output)
    return output.strip()

def clean_code(raw_code):
    # Remove markdown triple backticks and language specifier at start
    code = raw_code.strip()
    code = re.sub(r"^```\w*\n", "", code)
    # Remove trailing triple backticks
    code = re.sub(r"\n?```$", "", code)
    # Remove extra description lines before actual code
    lines = code.splitlines()
    start_idx = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if (
            stripped.startswith("from ")
            or stripped.startswith("import ")
            or stripped.startswith("class ")
            or stripped.startswith("def ")
        ):
            start_idx = i
            break
    code = "\n".join(lines[start_idx:])
    return code
