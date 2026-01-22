"""LLM Service for parsing meeting notes using OpenAI Structured Output."""

import logging

from openai import OpenAI

from mnf.config import Settings
from mnf.models.meeting import MeetingData

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert meeting assistant that extracts structured information from meeting notes.

Your task is to parse raw meeting text and convert it into a well-structured format. Follow these guidelines:

1. **Title**: Create a clear, descriptive title (e.g., "Weekly Team Standup - Product Team")
2. **Participants**: List all names mentioned as attendees or speakers
3. **Summary**: Write 3-5 key bullet points capturing the main discussion topics and decisions
4. **Action Items**: Extract explicit action items (tasks with "need to", "will", "should", assignee mentions, etc.)
5. **Tags**: Generate 1-3 relevant tags for categorization (e.g., Development, Planning, Business, Design, Marketing)

Rules:
- If information is not clearly stated, leave fields empty (empty list or generic title)
- DO NOT hallucinate or invent information not present in the source
- Be concise but capture all essential information
- For Korean text, maintain the original language in extracted content"""


class LLMService:
    """Service for LLM-based meeting note parsing."""

    def __init__(self, settings: Settings) -> None:
        """Initialize LLM service with settings."""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    async def parse_meeting_text(self, content: str) -> MeetingData:
        """
        Parse raw meeting text into structured MeetingData.

        Args:
            content: Raw meeting notes text

        Returns:
            Structured MeetingData extracted from the content

        Raises:
            Exception: If parsing fails after retries
        """
        try:
            completion = self.client.beta.chat.completions.parse(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Extract meeting information from the following notes:\n\n{content}",
                    },
                ],
                response_format=MeetingData,
                temperature=0.1,  # Low temperature for consistent structured output
            )

            message = completion.choices[0].message

            if message.refusal:
                logger.warning(f"LLM refused to parse content: {message.refusal}")
                raise ValueError(f"LLM refused: {message.refusal}")

            if message.parsed:
                logger.info(f"Successfully parsed meeting: {message.parsed.title}")
                return message.parsed

            raise ValueError("No parsed content returned from LLM")

        except Exception as e:
            logger.error(f"Failed to parse meeting text: {e}")
            raise
