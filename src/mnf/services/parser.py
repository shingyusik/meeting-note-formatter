"""Text parser service for extracting consultation data from structured text."""

import logging
import re
from typing import Optional

from mnf.models.consultation import (
    BasicInfo,
    ConsultationData,
    Step1Immigration,
    Step2Timing,
    Step3Children,
    Step4Residence,
    Step5PriorConsultation,
    Step6VisaStatus,
    Step7Contact,
    Step8Additional,
)

logger = logging.getLogger(__name__)


class ParserService:
    """Service for parsing structured consultation text."""

    def parse_consultation_text(self, content: str) -> ConsultationData:
        """
        Parse structured consultation text into ConsultationData.

        Args:
            content: Raw consultation text in markdown-like format

        Returns:
            Parsed ConsultationData object
        """
        logger.info("Parsing consultation text")

        # Parse each section
        basic_info = self._parse_basic_info(content)
        step1 = self._parse_step1(content)
        step2 = self._parse_step2(content)
        step3 = self._parse_step3(content)
        step4 = self._parse_step4(content)
        step5 = self._parse_step5(content)
        step6 = self._parse_step6(content)
        step7 = self._parse_step7(content)
        step8 = self._parse_step8(content)

        return ConsultationData(
            basic_info=basic_info,
            step1_immigration=step1,
            step2_timing=step2,
            step3_children=step3,
            step4_residence=step4,
            step5_prior_consultation=step5,
            step6_visa_status=step6,
            step7_contact=step7,
            step8_additional=step8,
            raw_content=content,
        )

    def _extract_field(self, content: str, field_name: str) -> Optional[str]:
        """Extract a single field value from content."""
        # Pattern: **필드명:** 값
        pattern = rf"\*\*{re.escape(field_name)}:\*\*\s*(.+?)(?=\n\*|\n\n|\Z)"
        match = re.search(pattern, content, re.DOTALL)
        if match:
            return match.group(1).strip()
        return None

    def _extract_section(
        self, content: str, section_start: str, section_end: Optional[str] = None
    ) -> str:
        """Extract a section of content between markers."""
        start_idx = content.find(section_start)
        if start_idx == -1:
            return ""

        if section_end:
            end_idx = content.find(section_end, start_idx + len(section_start))
            if end_idx == -1:
                return content[start_idx:]
            return content[start_idx:end_idx]
        return content[start_idx:]

    def _parse_basic_info(self, content: str) -> BasicInfo:
        """Parse 기본 정보 section."""
        section = self._extract_section(content, "**기본 정보**", "**설문 답변 상세**")

        return BasicInfo(
            name=self._extract_field(section, "이름") or "",
            consultation_status=self._extract_field(section, "상담 진행 상태") or "",
            consultation_datetime=self._extract_field(section, "상담 일시") or "",
            submission_datetime=self._extract_field(section, "제출 일시") or "",
        )

    def _parse_step1(self, content: str) -> Step1Immigration:
        """Parse STEP 1. 미국 이민 고려 사유."""
        section = self._extract_section(content, "STEP 1.", "STEP 2.")

        reasons_str = self._extract_field(section, "사유") or ""
        reasons = [r.strip() for r in reasons_str.split(",") if r.strip()]

        return Step1Immigration(
            reasons=reasons,
            other_reason=self._extract_field(section, "기타 내용"),
        )

    def _parse_step2(self, content: str) -> Step2Timing:
        """Parse STEP 2. 희망 체류 시작 시기."""
        section = self._extract_section(content, "STEP 2.", "STEP 3.")

        return Step2Timing(
            preferred_timing=self._extract_field(section, "희망 시기") or "",
        )

    def _parse_step3(self, content: str) -> Step3Children:
        """Parse STEP 3. 자녀 유무."""
        section = self._extract_section(content, "STEP 3.", "STEP 4.")

        has_children_str = self._extract_field(section, "자녀 유무") or "아니오"
        has_children = has_children_str.strip().lower() in ["예", "yes", "네", "o", "true"]

        child_count_str = self._extract_field(section, "자녀 수")
        child_count = None
        if child_count_str:
            # Extract number from string like "2명"
            match = re.search(r"(\d+)", child_count_str)
            if match:
                child_count = int(match.group(1))

        birth_years_str = self._extract_field(section, "자녀 출생년도") or ""
        birth_years = [
            y.strip() for y in re.split(r"[,\s]+", birth_years_str) if y.strip().isdigit()
        ]

        return Step3Children(
            has_children=has_children,
            child_count=child_count,
            birth_years=birth_years,
        )

    def _parse_step4(self, content: str) -> Step4Residence:
        """Parse STEP 4. 현재 거주지."""
        section = self._extract_section(content, "STEP 4.", "STEP 5.")

        return Step4Residence(
            location=self._extract_field(section, "거주지") or "",
        )

    def _parse_step5(self, content: str) -> Step5PriorConsultation:
        """Parse STEP 5. 과거 이민 전문가 상담 경험."""
        section = self._extract_section(content, "STEP 5.", "STEP 6.")

        has_exp_str = self._extract_field(section, "상담 여부") or "아니오"
        has_experience = has_exp_str.strip().lower() in ["예", "yes", "네", "o", "true"]

        categories_str = self._extract_field(section, "상담 카테고리") or ""
        categories = [c.strip() for c in categories_str.split(",") if c.strip()]

        return Step5PriorConsultation(
            has_experience=has_experience,
            categories=categories,
            other_info=self._extract_field(section, "기타 내용"),
        )

    def _parse_step6(self, content: str) -> Step6VisaStatus:
        """Parse STEP 6. 현재 미국 비자 또는 신분 상태."""
        section = self._extract_section(content, "STEP 6.", "STEP 7.")

        return Step6VisaStatus(
            status=self._extract_field(section, "비자 상태") or "",
        )

    def _parse_step7(self, content: str) -> Step7Contact:
        """Parse STEP 7. 연락처 정보."""
        section = self._extract_section(content, "STEP 7.", "STEP 8.")

        return Step7Contact(
            name=self._extract_field(section, "이름") or "",
            preferred_time=self._extract_field(section, "선호 연락 시간대") or "",
            phone=self._extract_field(section, "전화번호") or "",
            email=self._extract_field(section, "이메일") or "",
        )

    def _parse_step8(self, content: str) -> Step8Additional:
        """Parse STEP 8. 추가 전달 내용."""
        section = self._extract_section(content, "STEP 8.", None)

        return Step8Additional(
            content=self._extract_field(section, "내용") or "",
        )
