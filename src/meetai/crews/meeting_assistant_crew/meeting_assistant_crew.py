"""The crew that turns a meeting transcript into structured tasks."""

import os

from crewai import LLM, Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from meetai.models import MeetingTaskList


def _groq_llm() -> LLM:
    """Groq via its OpenAI-compatible endpoint (CrewAI native openai provider).

    Avoids the litellm dependency. Model keeps an ``openai/`` prefix so CrewAI
    routes it through the native OpenAI client, but the base_url points at Groq.
    """
    return LLM(
        model=os.environ.get("MODEL", "openai/llama-3.3-70b-versatile"),
        base_url="https://api.groq.com/openai/v1",
        api_key=os.environ.get("GROQ_API_KEY"),
    )


@CrewBase
class MeetingAssistantCrew:
    """Extracts action items from a meeting transcript."""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def task_extractor(self) -> Agent:
        return Agent(
            config=self.agents_config["task_extractor"],
            llm=_groq_llm(),
            verbose=True,
        )

    @task
    def extract_tasks(self) -> Task:
        return Task(
            config=self.tasks_config["extract_tasks"],
            output_pydantic=MeetingTaskList,
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
