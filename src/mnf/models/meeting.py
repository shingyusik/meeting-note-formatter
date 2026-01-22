"""Meeting data model for structured extraction."""

from pydantic import BaseModel, Field


class MeetingData(BaseModel):
    """Structured meeting data extracted by LLM."""

    title: str = Field(description="Meeting title or one-line summary")
    participants: list[str] = Field(
        default_factory=list,
        description="List of participant names mentioned in the meeting",
    )
    summary: list[str] = Field(
        description="Key points from the meeting (3-5 bullet points)",
        min_length=1,
    )
    action_items: list[str] = Field(
        default_factory=list,
        description="Action items or to-do tasks from the meeting",
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Meeting tags for categorization (e.g., Development, Planning, Business)",
    )
