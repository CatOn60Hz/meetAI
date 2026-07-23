# meetAI

A CrewAI **Flow** that turns raw meeting notes into action items, then emails a
summary and drops each dated task onto your Google Calendar.

## Flow

```
Load meeting_notes.txt
  -> Generate tasks (MeetingAssistantCrew)
  -> Save new_tasks.csv
  -> Send email summary (SMTP)
  -> Create Google Calendar events (for tasks with a due date)
```

Slack and Trello from the original tutorial are intentionally left out — the
notification goes to **email**, and tasks with due dates become **calendar events**.

## Setup

1. **Install deps** (Python 3.10+):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   pip install -e .        # optional: makes `meetai` importable; or set PYTHONPATH=src
   ```

2. **Configure secrets**: copy `.env.example` to `.env` and fill it in.
   - **LLM key** for CrewAI (e.g. `OPENAI_API_KEY`).
   - **SMTP**: for Gmail, turn on 2-Step Verification and create an
     [App Password](https://myaccount.google.com/apppasswords); use that as `SMTP_PASSWORD`.

3. **Google Calendar OAuth**:
   - In [Google Cloud Console](https://console.cloud.google.com/), enable the
     **Google Calendar API**, create an **OAuth client ID** of type *Desktop app*,
     download it, and save as `credentials.json` in the project root.
   - First run opens a browser to grant access; a `token.json` is cached after that.

4. **Add your notes**: replace `meeting_notes.txt` with a real transcript.

## Run

```powershell
$env:PYTHONPATH = "src"
python -m meetai.main
```

Outputs: `new_tasks.csv`, an email to `EMAIL_TO`, and calendar events for any task
that had a due date.

## Where to plug in an auto note-taker later

The `load_meeting_notes` step just reads a file. To make transcription automatic,
replace it with a call to a meeting-bot API (Recall.ai, Fireflies webhook, Otter,
or Whisper on a recording) that writes/returns the transcript. Nothing downstream
changes.
