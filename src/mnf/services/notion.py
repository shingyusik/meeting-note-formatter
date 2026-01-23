"""Notion Service for creating pages with rich block structure."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Literal, Union

from notion_client import Client

from mnf.config import Settings
from mnf.models.consultation import ConsultationData
from mnf.models.meeting import MeetingData
from mnf.utils.chunking import chunk_text

logger = logging.getLogger(__name__)


class NotionService:
    """Service for creating Notion pages."""

    def __init__(self, settings: Settings) -> None:
        """Initialize Notion service with settings."""
        self.client = Client(auth=settings.notion_api_key)
        self.database_id = settings.notion_database_id

    # =========================================================================
    # Consultation Page (New - Text Parser Based)
    # =========================================================================

    async def create_consultation_page(self, data: ConsultationData) -> str:
        """
        Create a Notion page with structured consultation data.

        Args:
            data: Parsed consultation data

        Returns:
            URL of the created Notion page
        """
        # Create page with properties
        page = self.client.pages.create(
            parent={"database_id": self.database_id},
            properties=self._build_consultation_properties(data),
        )

        page_id = page["id"]
        logger.info(f"Created Notion consultation page: {page_id}")

        # Append content blocks
        blocks = self._build_consultation_blocks(data)
        if blocks:
            self.client.blocks.children.append(block_id=page_id, children=blocks)
            logger.info(f"Appended {len(blocks)} blocks to page")

        return page["url"]

    def _build_consultation_properties(self, data: ConsultationData) -> dict[str, Any]:
        """Build Notion page properties for consultation."""
        # Parse date from string
        # Supports:
        # 1. YYYY-MM-DD HH:MM (e.g., 2026-02-01 10:00)
        # 2. MM/DD/YYYY HH:MM (e.g., 02/01/2026 10:00)
        date_str = data.basic_info.consultation_datetime
        dt = None
        for fmt in ["%Y-%m-%d %H:%M", "%m/%d/%Y %H:%M"]:
            try:
                dt = datetime.strptime(date_str, fmt)
                break
            except ValueError:
                continue
        
        if dt:
            # Assume input date is in KST (UTC+9)
            kst = timezone(timedelta(hours=9))
            dt = dt.replace(tzinfo=kst)
            date_iso = dt.isoformat()
        else:
            logger.warning(f"Failed to parse date: {date_str}. Using current time.")
            date_iso = datetime.now().isoformat()

        return {
            "Name": {"title": [{"text": {"content": data.basic_info.name}}]},
            "Date": {"date": {"start": date_iso}},
            "Status": {"select": {"name": data.basic_info.consultation_status}},
        }

    def _build_consultation_blocks(self, data: ConsultationData) -> list[dict[str, Any]]:
        """Build Notion content blocks for consultation."""
        blocks: list[dict[str, Any]] = []

        # 기본 정보 섹션
        blocks.append(self._heading_2_block("📋 기본 정보"))
        blocks.append(self._bulleted_list_block(f"이름: {data.basic_info.name}"))
        blocks.append(
            self._bulleted_list_block(f"상담 상태: {data.basic_info.consultation_status}")
        )
        blocks.append(
            self._bulleted_list_block(f"상담 일시: {data.basic_info.consultation_datetime}")
        )
        blocks.append(
            self._bulleted_list_block(f"제출 일시: {data.basic_info.submission_datetime}")
        )
        blocks.append(self._divider_block())

        # STEP 1. 미국 이민 고려 사유
        blocks.append(self._heading_2_block("🇺🇸 STEP 1. 미국 이민 고려 사유"))
        if data.step1_immigration.reasons:
            blocks.append(
                self._bulleted_list_block(f"사유: {', '.join(data.step1_immigration.reasons)}")
            )
        if data.step1_immigration.other_reason:
            blocks.append(self._bulleted_list_block(f"기타: {data.step1_immigration.other_reason}"))
        blocks.append(self._divider_block())

        # STEP 2. 희망 체류 시작 시기
        blocks.append(self._heading_2_block("📅 STEP 2. 희망 체류 시작 시기"))
        blocks.append(self._bulleted_list_block(f"희망 시기: {data.step2_timing.preferred_timing}"))
        blocks.append(self._divider_block())

        # STEP 3. 자녀 유무
        blocks.append(self._heading_2_block("👨‍👩‍👧‍👦 STEP 3. 자녀 유무"))
        blocks.append(
            self._bulleted_list_block(
                f"자녀 유무: {'예' if data.step3_children.has_children else '아니오'}"
            )
        )
        if data.step3_children.child_count:
            blocks.append(
                self._bulleted_list_block(f"자녀 수: {data.step3_children.child_count}명")
            )
        if data.step3_children.birth_years:
            blocks.append(
                self._bulleted_list_block(f"출생년도: {', '.join(data.step3_children.birth_years)}")
            )
        blocks.append(self._divider_block())

        # STEP 4. 현재 거주지
        blocks.append(self._heading_2_block("🏠 STEP 4. 현재 거주지"))
        blocks.append(self._bulleted_list_block(f"거주지: {data.step4_residence.location}"))
        blocks.append(self._divider_block())

        # STEP 5. 과거 이민 전문가 상담 경험
        blocks.append(self._heading_2_block("💼 STEP 5. 과거 이민 전문가 상담 경험"))
        blocks.append(
            self._bulleted_list_block(
                f"상담 경험: {'예' if data.step5_prior_consultation.has_experience else '아니오'}"
            )
        )
        if data.step5_prior_consultation.categories:
            blocks.append(
                self._bulleted_list_block(
                    f"상담 카테고리: {', '.join(data.step5_prior_consultation.categories)}"
                )
            )
        if data.step5_prior_consultation.other_info:
            blocks.append(
                self._bulleted_list_block(f"기타: {data.step5_prior_consultation.other_info}")
            )
        blocks.append(self._divider_block())

        # STEP 6. 현재 미국 비자 또는 신분 상태
        blocks.append(self._heading_2_block("🛂 STEP 6. 현재 미국 비자/신분 상태"))
        blocks.append(self._bulleted_list_block(f"비자 상태: {data.step6_visa_status.status}"))
        blocks.append(self._divider_block())

        # STEP 7. 연락처 정보
        blocks.append(self._heading_2_block("📞 STEP 7. 연락처 정보"))
        blocks.append(self._bulleted_list_block(f"이름: {data.step7_contact.name}"))
        blocks.append(
            self._bulleted_list_block(f"선호 연락 시간: {data.step7_contact.preferred_time}")
        )
        blocks.append(self._bulleted_list_block(f"전화번호: {data.step7_contact.phone}"))
        blocks.append(self._bulleted_list_block(f"이메일: {data.step7_contact.email}"))
        blocks.append(self._divider_block())

        # STEP 8. 추가 전달 내용
        blocks.append(self._heading_2_block("📝 STEP 8. 추가 전달 내용"))
        if data.step8_additional.content:
            blocks.append(self._paragraph_block(data.step8_additional.content))
        else:
            blocks.append(self._paragraph_block("(없음)"))

        # 원본 텍스트 토글
        if data.raw_content:
            blocks.append(self._divider_block())
            toggle_children = self._build_paragraph_blocks(data.raw_content)
            blocks.append(self._toggle_block("📜 원본 텍스트 보기", toggle_children))

        return blocks

    # =========================================================================
    # Meeting Page (Legacy - LLM Based, kept for future use)
    # =========================================================================

    async def create_meeting_page(
        self,
        data: MeetingData,
        source: Literal["Zoom", "Phone", "Manual"],
        timestamp: datetime,
        original_content: str,
    ) -> str:
        """
        Create a Notion page with structured meeting notes.
        (Legacy method - kept for LLM-based parsing)

        Args:
            data: Structured meeting data
            source: Source of the meeting notes
            timestamp: Meeting timestamp
            original_content: Original raw text for toggle block

        Returns:
            URL of the created Notion page
        """
        # Create page with properties
        page = self.client.pages.create(
            parent={"database_id": self.database_id},
            properties=self._build_meeting_properties(data, source, timestamp),
        )

        page_id = page["id"]
        logger.info(f"Created Notion page: {page_id}")

        # Append content blocks
        blocks = self._build_meeting_blocks(data, original_content)
        if blocks:
            self.client.blocks.children.append(block_id=page_id, children=blocks)
            logger.info(f"Appended {len(blocks)} blocks to page")

        return page["url"]

    def _build_meeting_properties(
        self,
        data: MeetingData,
        source: Literal["Zoom", "Phone", "Manual"],
        timestamp: datetime,
    ) -> dict[str, Any]:
        """Build Notion page properties for meeting."""
        return {
            "Name": {"title": [{"text": {"content": data.title}}]},
            "Date": {"date": {"start": timestamp.isoformat()}},
            "Source": {"select": {"name": source}},
            "Tags": {"multi_select": [{"name": tag} for tag in data.tags]},
        }

    def _build_meeting_blocks(
        self, data: MeetingData, original_content: str
    ) -> list[dict[str, Any]]:
        """Build Notion content blocks for meeting."""
        blocks: list[dict[str, Any]] = []

        # 1. Callout block with summary (💡 핵심 요약)
        if data.summary:
            summary_text = "\n".join(f"• {point}" for point in data.summary)
            blocks.append(self._callout_block(summary_text, emoji="💡", color="gray_background"))

        # 2. Heading + To-do blocks (✅ Action Items)
        if data.action_items:
            blocks.append(self._heading_2_block("✅ Action Items"))
            for item in data.action_items:
                blocks.append(self._todo_block(item))

        # 3. Toggle block with original text (📜 원본 텍스트)
        if original_content:
            toggle_children = self._build_paragraph_blocks(original_content)
            blocks.append(self._toggle_block("📜 원본 텍스트", toggle_children))

        return blocks

    # =========================================================================
    # Common Block Builders
    # =========================================================================

    def _build_paragraph_blocks(self, text: str) -> list[dict[str, Any]]:
        """Build paragraph blocks, chunking if necessary for 2000 char limit."""
        chunks = chunk_text(text, max_length=2000)
        return [self._paragraph_block(chunk) for chunk in chunks]

    def _callout_block(
        self, text: str, emoji: str = "💡", color: str = "gray_background"
    ) -> dict[str, Any]:
        """Create a callout block."""
        return {
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "icon": {"type": "emoji", "emoji": emoji},
                "color": color,
            },
        }

    def _heading_2_block(self, text: str) -> dict[str, Any]:
        """Create a heading 2 block."""
        return {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "color": "default",
            },
        }

    def _todo_block(self, text: str, checked: bool = False) -> dict[str, Any]:
        """Create a to-do block."""
        return {
            "object": "block",
            "type": "to_do",
            "to_do": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "checked": checked,
                "color": "default",
            },
        }

    def _toggle_block(self, title: str, children: list[dict[str, Any]]) -> dict[str, Any]:
        """Create a toggle block with children."""
        return {
            "object": "block",
            "type": "toggle",
            "toggle": {
                "rich_text": [{"type": "text", "text": {"content": title}}],
                "color": "default",
                "children": children,
            },
        }

    def _paragraph_block(self, text: str) -> dict[str, Any]:
        """Create a paragraph block."""
        return {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "color": "default",
            },
        }

    def _bulleted_list_block(self, text: str) -> dict[str, Any]:
        """Create a bulleted list item block."""
        return {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": text}}],
                "color": "default",
            },
        }

    def _divider_block(self) -> dict[str, Any]:
        """Create a divider block."""
        return {
            "object": "block",
            "type": "divider",
            "divider": {},
        }
