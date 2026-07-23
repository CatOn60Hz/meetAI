"""Structured data models shared across the flow."""

from typing import Optional

from pydantic import BaseModel, Field


class MeetingTask(BaseModel):
    """A single action item extracted from the meeting."""

    name: str = Field(..., description="Short title of the task.")
    description: str = Field(..., description="What needs to be done, in one or two sentences.")
    assignee: Optional[str] = Field(None, description="Person responsible, if named.")
    due_date: Optional[str] = Field(
        None,
        description="Due date as an ISO date string (YYYY-MM-DD), or null if none was given.",
    )


class MeetingTaskList(BaseModel):
    """The full set of tasks generated from a transcript."""

    tasks: list[MeetingTask] = Field(default_factory=list)
