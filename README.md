# Automated Content Creation and Scheduling Agent

A Python + Streamlit project inspired by open-source content automation workflows. It combines AI writing, optional image creation, basic video assembly, SQLite content storage, and scheduled processing.

## Main features
- Topic or pasted-source input.
- AI-generated descriptions, captions, hashtags, video scripts, and scene suggestions using Groq.
- Optional AI image generation through the OpenAI Images API.
- Optional 10-second square MP4 creation from a generated still image using FFmpeg.
- Edit content before saving.
- Schedule posts by platform, date, and time.
- SQLite database and background scheduler worker.
- Demo publisher adapter that can later be replaced by official platform API integrations.

## Project structure

```text
automated_content_creation_scheduling_agent/
├── app.py
├── database.py
├── publisher.py
├── scheduler_worker.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── agents/
│   ├── __init__.py
│   └── content_agent.py
├── services/
│   ├── __init__.py
│   └── media_service.py
├── data/
└── generated_media/
```

## Windows setup (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and add your Groq API key. The default model is configurable using `GROQ_MODEL`. If that model is not enabled for your Groq account, replace it with a model shown in your Groq Console.

For image generation, optionally add an OpenAI API key. FFmpeg is separately installed software; install it and add its `bin` folder to your Windows PATH if you want to create MP4 files.

## Run

Terminal 1:
```powershell
streamlit run app.py
```

Terminal 2, in the same project folder with the virtual environment activated:
```powershell
python scheduler_worker.py
```

Keep both terminals open. The worker checks every 15 seconds for scheduled items.

## GitHub upload

Create an empty GitHub repository, then run:

```powershell
git init
git add .
git status
git commit -m "Initial automated content creation and scheduling agent"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/automated-content-creation-scheduling-agent.git
git push -u origin main
```

Replace `YOUR-USERNAME`. Verify `.env` is not staged or committed. Never publish API keys.

## Important: real social media publishing

The included `publisher.py` is intentionally a **demo adapter**. It updates the local database to `published_demo`; it does not upload to Reddit, Instagram, Facebook, LinkedIn, YouTube, or X. Real publishing requires each platform's official API, app registration/review where applicable, granted permissions, and secure access tokens. Do not automate account login with stored passwords or bypass platform restrictions.
# automated-content-creation-scheduling-agent
