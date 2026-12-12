import os
from openai import OpenAI

def create_content(topic, source_text, platform, content_type, tone):
    """Generate a structured content package using Groq's OpenAI-compatible API."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    prompt = f"""
You are a social-media content creation assistant.
Create content using the details below. Do not invent facts not supported by the source.
Topic: {topic or "Use the supplied source"}
Source text: {source_text or "No source text supplied"}
Target platform: {platform}
Content type: {content_type}
Tone: {tone}

Return these headings exactly:
DESCRIPTION:
CAPTION:
HASHTAGS:
VIDEO_SCRIPT:
SCENE_SUGGESTIONS:

Make captions suitable for the selected platform. For short-video scripts, include a hook,
main message, and call to action. Suggest 3-5 simple visual scenes. Keep hashtags relevant.
"""
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=1400
    )
    return parse_sections(response.choices[0].message.content or "")

def parse_sections(text):
    keys = {
        "description": "DESCRIPTION:",
        "caption": "CAPTION:",
        "hashtags": "HASHTAGS:",
        "video_script": "VIDEO_SCRIPT:",
        "scene_suggestions": "SCENE_SUGGESTIONS:"
    }
    output = {key: "" for key in keys}
    current = None
    for line in text.splitlines():
        stripped = line.strip()
        matched = next((key for key, heading in keys.items()
                        if stripped.upper().startswith(heading)), None)
        if matched:
            current = matched
            remainder = stripped[len(keys[current]):].strip()
            if remainder:
                output[current] += remainder + "\n"
        elif current:
            output[current] += line + "\n"
    if not output["caption"].strip():
        output["caption"] = text.strip()
    return {key: value.strip() for key, value in output.items()}
