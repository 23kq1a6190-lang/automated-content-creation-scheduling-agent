import os, base64, uuid
from pathlib import Path

def create_image(prompt):
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Image creation is optional.")
    from openai import OpenAI
    client = OpenAI(api_key=key)
    result = client.images.generate(model="gpt-image-1", prompt=f"Create a polished vertical social media visual about: {prompt}", size="1024x1536")
    data = base64.b64decode(result.data[0].b64_json)
    folder = Path(__file__).resolve().parents[1] / "generated_media"
    folder.mkdir(exist_ok=True)
    path = folder / f"cover_{uuid.uuid4().hex[:8]}.png"
    path.write_bytes(data)
    return str(path)
