"""MeetAI flow: transcript -> tasks -> CSV -> email -> Google Calendar."""

import csv
from datetime import date
from pathlib import Path

from crewai.flow.flow import Flow, listen, start
from dotenv import load_dotenv
from pydantic import BaseModel

from meetai.crews.meeting_assistant_crew.meeting_assistant_crew import MeetingAssistantCrew
from meetai.models import MeetingTaskList
from meetai.tools.calendar_tool import create_calendar_events
from meetai.tools.email_tool import send_email

load_dotenv()

NOTES_PATH = Path("meeting_notes.txt")
CSV_PATH = Path("new_tasks.csv")


class MeetingState(BaseModel):
    transcript: str = ""
    tasks: MeetingTaskList = MeetingTaskList()
    calendar_links: list[str] = []


class MeetingFlow(Flow[MeetingState]):

    @start()
    def load_meeting_notes(self):
        self.state.transcript = NOTES_PATH.read_text(encoding="utf-8")
        print(f"Loaded transcript ({len(self.state.transcript)} chars).")

    @listen(load_meeting_notes)
    def generate_tasks(self):
        result = MeetingAssistantCrew().crew().kickoff(
            inputs={
                "transcript": self.state.transcript,
                "today": date.today().isoformat(),
            }
        )
        self.state.tasks = result.pydantic
        print(f"Generated {len(self.state.tasks.tasks)} task(s).")

    @listen(generate_tasks)
    def save_tasks_to_csv(self):
        with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "description", "assignee", "due_date"])
            for t in self.state.tasks.tasks:
                writer.writerow([t.name, t.description, t.assignee or "", t.due_date or ""])
        print(f"Saved tasks to {CSV_PATH}.")

    @listen(save_tasks_to_csv)
    def send_email_notification(self):
        tasks = self.state.tasks.tasks
        lines = ["New tasks generated from the latest meeting:\n"]
        for i, t in enumerate(tasks, 1):
            who = f" — {t.assignee}" if t.assignee else ""
            when = f" (due {t.due_date})" if t.due_date else ""
            lines.append(f"{i}. {t.name}{who}{when}\n   {t.description}")
        body = "\n".join(lines)
        send_email(subject=f"Meeting action items ({len(tasks)})", body=body)
        print("Email notification sent.")

    @listen(send_email_notification)
    def add_to_calendar(self):
        links = create_calendar_events(self.state.tasks.tasks)
        self.state.calendar_links = links
        print(f"Created {len(links)} calendar event(s).")
        for link in links:
            print(f"  {link}")


def kickoff():
    MeetingFlow().kickoff()


def plot():
    """Render the flow diagram to meetai_flow.html."""
    MeetingFlow().plot()


if __name__ == "__main__":
    kickoff()
