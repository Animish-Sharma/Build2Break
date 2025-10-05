import subprocess
import json
import torch
from diffusers import DiffusionPipeline
import imageio
import os

# Path to your local GGUF model file named "wan.gguf" in the same directory as this script
LOCAL_GGUF_PATH = os.path.join(os.path.dirname(__file__), "wan.gguf")

MODEL_ID = "Wan-AI/Wan2.2-T2V-A14B-Diffusers"

pipe = None

def load_pipeline():
    global pipe
    if pipe is None:
        pipe = DiffusionPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
        )
        pipe.to("cuda" if torch.cuda.is_available() else "cpu")

def ollama_generate_scene_description(summary_text):
    """
    Use Ollama with a local GGUF model file (wan.gguf) to generate a doodle scene description.
    """
    prompt = f"""
Create a freestyle doodle video description for explaining this topic:

{summary_text}

Describe the visuals narratively, e.g., "A doodle hand draws a cloud labeled 'Data', then arrows connect to 'AI', while a stick figure points at a chart."
Return the response as a single paragraph.
"""

    # Run the locally saved GGUF file with Ollama CLI
    result = subprocess.run(
        ["ollama", "run", "--model", LOCAL_GGUF_PATH, "--json"],
        input=prompt.encode("utf-8"),
        capture_output=True
    )

    output = result.stdout.decode("utf-8").strip()
    try:
        response_json = json.loads(output)
        return response_json.get("response", "")
    except json.JSONDecodeError:
        return output

def generate_video_from_text(prompt, output_path="uploads/wan2_video.mp4", num_inference_steps=30):
    if pipe is None:
        load_pipeline()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    result = pipe(prompt, num_inference_steps=num_inference_steps)

    if hasattr(result, "videos"):
        video = result.videos
    elif isinstance(result, dict) and "videos" in result:
        video = result["videos"]
    else:
        raise RuntimeError("Unexpected model output format; 'videos' not found.")

    video_np = (video * 255).permute(0, 2, 3, 1).cpu().numpy().astype("uint8")

    with imageio.get_writer(output_path, fps=10) as writer:
        for frame in video_np:
            writer.append_data(frame)

    return output_path

