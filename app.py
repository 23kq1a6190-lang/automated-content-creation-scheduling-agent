import streamlit as st
from datetime import datetime, date, time
from dotenv import load_dotenv
from database import init_db, save_post, list_posts, get_post, set_post_status
from agents.content_agent import create_content
from services.media_service import create_image, create_video_from_image

load_dotenv()
init_db()
st.set_page_config(page_title="Automated Content Creation & Scheduling Agent", page_icon="🤖", layout="wide")

st.title("🤖 Automated Content Creation and Scheduling Agent")
st.write("Create AI-powered social media content, prepare media, and schedule posts from one dashboard.")

with st.sidebar:
    st.header("Project workflow")
    st.markdown("1. Enter a topic or source text\n2. Generate content with AI\n3. Review and edit\n4. Prepare image/video media\n5. Schedule the post\n6. Run the scheduler worker")
    st.info("Social publishing is in demo mode until an official platform API is connected.")

create_tab, manage_tab, about_tab = st.tabs(["✍️ Create Content", "📅 Manage Schedule", "ℹ️ Project Guide"])

with create_tab:
    st.subheader("Step 1 — Content input")
    topic = st.text_input("Enter your topic", placeholder="Example: Benefits of eating healthy food")
    source_text = st.text_area("Optional: paste a story, article, or source text", height=100)
    platform = st.selectbox("Target platform", ["Instagram", "Facebook", "LinkedIn", "X", "YouTube Shorts"])
    content_type = st.selectbox("Content type", ["Social media post", "Short-video script", "Promotional content", "Educational content"])
    tone = st.selectbox("Tone", ["Friendly", "Professional", "Informative", "Creative", "Persuasive"])

    if st.button("✨ Generate Content", type="primary"):
        if not topic.strip() and not source_text.strip():
            st.warning("Enter a topic or paste source text.")
        else:
            with st.spinner("Content Agent is preparing your content..."):
                try:
                    result = create_content(topic=topic, source_text=source_text, platform=platform,
                                            content_type=content_type, tone=tone)
                    st.session_state["result"] = result
                    st.session_state["topic"] = topic or "Source-based content"
                    st.session_state["platform"] = platform
                    st.success("Content generated. Review and edit it before scheduling.")
                except Exception as exc:
                    st.error(str(exc))

    if "result" in st.session_state:
        result = st.session_state["result"]
        st.subheader("Step 2 — Review generated content")
        caption = st.text_area("Caption / post text", result.get("caption", ""), height=180)
        hashtags = st.text_input("Hashtags", result.get("hashtags", ""))
        description = st.text_area("Description", result.get("description", ""), height=90)
        script = st.text_area("Video script / narration", result.get("video_script", ""), height=160)
        scenes = st.text_area("Scene suggestions", result.get("scene_suggestions", ""), height=120)

        st.subheader("Step 3 — Media preparation")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🖼️ Generate image (optional)"):
                try:
                    with st.spinner("Generating image..."):
                        path = create_image(st.session_state["topic"])
                    st.session_state["image_path"] = path
                    st.success("Image generated.")
                except Exception as exc:
                    st.error(str(exc))
        with col2:
            if st.button("🎬 Create simple video from image"):
                image_path = st.session_state.get("image_path")
                if not image_path:
                    st.warning("Generate an image first.")
                else:
                    try:
                        with st.spinner("Creating video with FFmpeg..."):
                            video_path = create_video_from_image(image_path, caption)
                        st.session_state["video_path"] = video_path
                        st.success("Video created.")
                    except Exception as exc:
                        st.error(str(exc))
        if st.session_state.get("image_path"):
            st.image(st.session_state["image_path"], width=360)
        if st.session_state.get("video_path"):
            st.video(st.session_state["video_path"])

        st.subheader("Step 4 — Schedule content")
        left, right = st.columns(2)
        with left:
            publish_date = st.date_input("Publish date", date.today())
        with right:
            publish_time = st.time_input("Publish time", time(18, 0))
        if st.button("💾 Save and Schedule", type="primary"):
            scheduled_at = datetime.combine(publish_date, publish_time)
            if scheduled_at <= datetime.now():
                st.error("Select a future date and time.")
            else:
                post_id = save_post(
                    topic=st.session_state["topic"], platform=st.session_state["platform"],
                    content_type=content_type, caption=caption, hashtags=hashtags,
                    description=description, video_script=script, scene_suggestions=scenes,
                    scheduled_at=scheduled_at.isoformat(timespec="seconds"),
                    media_path=st.session_state.get("video_path") or st.session_state.get("image_path") or ""
                )
                st.success(f"Post #{post_id} scheduled for {scheduled_at:%d-%m-%Y %I:%M %p}.")

with manage_tab:
    st.subheader("Scheduled and generated posts")
    posts = list_posts()
    if not posts:
        st.info("No saved posts yet. Generate content and schedule your first post.")
    else:
        for post in posts:
            with st.expander(f"#{post['id']} | {post['platform']} | {post['status']} | {post['scheduled_at']}"):
                st.write("**Topic:**", post["topic"])
                st.write(post["caption"])
                st.write(post["hashtags"])
                st.caption(f"Type: {post['content_type']} · Media: {post['media_path'] or 'None'}")
                if post["media_path"]:
                    if post["media_path"].lower().endswith((".mp4", ".mov")):
                        st.video(post["media_path"])
                    else:
                        st.image(post["media_path"], width=260)
                if post["status"] == "scheduled":
                    if st.button(f"Cancel post #{post['id']}", key=f"cancel_{post['id']}"):
                        set_post_status(post["id"], "cancelled", "Cancelled by user")
                        st.rerun()

with about_tab:
    st.markdown("""
### Project modules
- `agents/content_agent.py` — AI content generation.
- `services/media_service.py` — optional image and video preparation.
- `database.py` — SQLite storage for posts and schedules.
- `scheduler_worker.py` — background scheduling process.
- `publisher.py` — publishing adapter (demo mode).

### Run the project
```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```
Open a second terminal and run:
```powershell
python scheduler_worker.py
```
""")
    st.warning("The included publisher only marks due posts as demo-published locally. Real posting requires approved official APIs and access tokens for each platform.")
