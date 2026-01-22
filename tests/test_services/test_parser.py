"""Tests for Parser service."""

import pytest

from mnf.services.parser import ParserService


@pytest.fixture
def parser_service():
    """Create Parser service instance."""
    return ParserService()


class TestParserService:
    """Tests for ParserService."""

    def test_parse_consultation_text_success(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test successful parsing of consultation text."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        # Verify basic info
        assert result.basic_info.name == "Kim Jimyeong"
        assert result.basic_info.consultation_status == "상담 대기"
        assert result.basic_info.consultation_datetime == "12/23/2025 02:11"
        assert result.basic_info.submission_datetime == "12/23/2025 01:04"

    def test_parse_step1_immigration(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 1 immigration reasons."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert "자녀 교육" in result.step1_immigration.reasons
        assert "기타" in result.step1_immigration.reasons
        assert result.step1_immigration.other_reason == "기타 사유"

    def test_parse_step2_timing(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 2 timing."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step2_timing.preferred_timing == "기타 (10년 이내)"

    def test_parse_step3_children(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 3 children info."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step3_children.has_children is True
        assert result.step3_children.child_count == 2
        assert result.step3_children.birth_years == ["2000", "2001"]

    def test_parse_step4_residence(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 4 residence."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step4_residence.location == "기타 (000)"

    def test_parse_step5_prior_consultation(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 5 prior consultation."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step5_prior_consultation.has_experience is True
        assert "EB-5" in result.step5_prior_consultation.categories
        assert "EB-3" in result.step5_prior_consultation.categories
        assert "기타" in result.step5_prior_consultation.categories
        assert result.step5_prior_consultation.other_info == "0000"

    def test_parse_step6_visa_status(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 6 visa status."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step6_visa_status.status == "기타 (기타요ㅇ)"

    def test_parse_step7_contact(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 7 contact info."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step7_contact.name == "Kim Jimyeong"
        assert result.step7_contact.preferred_time == "오후 2시쯤"
        assert result.step7_contact.phone == "01021028481"
        assert result.step7_contact.email == "jimmy@mosa.kr"

    def test_parse_step8_additional(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test parsing of STEP 8 additional content."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.step8_additional.content == "0000"

    def test_parse_stores_raw_content(
        self,
        parser_service: ParserService,
        sample_consultation_content: str,
    ):
        """Test that raw content is stored."""
        result = parser_service.parse_consultation_text(sample_consultation_content)

        assert result.raw_content == sample_consultation_content

    def test_parse_empty_content(
        self,
        parser_service: ParserService,
    ):
        """Test parsing of empty content."""
        result = parser_service.parse_consultation_text("")

        # Should return empty/default values without error
        assert result.basic_info.name == ""
        assert result.step1_immigration.reasons == []
        assert result.step3_children.has_children is False

    def test_parse_partial_content(
        self,
        parser_service: ParserService,
    ):
        """Test parsing of partial content (only basic info)."""
        content = """**기본 정보**

* **이름:** Test User 
* **상담 진행 상태:** 상담 완료 
"""
        result = parser_service.parse_consultation_text(content)

        assert result.basic_info.name == "Test User"
        assert result.basic_info.consultation_status == "상담 완료"
        # Other fields should be empty/default
        assert result.step1_immigration.reasons == []
