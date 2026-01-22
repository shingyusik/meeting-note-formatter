"""Pytest fixtures for tests."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from mnf.config import Settings, get_settings
from mnf.main import app
from mnf.models.consultation import (
    ConsultationData,
    BasicInfo,
    Step1Immigration,
    Step2Timing,
    Step3Children,
    Step4Residence,
    Step5PriorConsultation,
    Step6VisaStatus,
    Step7Contact,
    Step8Additional,
)
from mnf.models.meeting import MeetingData


@pytest.fixture
def mock_settings() -> Settings:
    return Settings(
        openai_api_key=None,
        openai_model="gpt-4o-mini",
        notion_api_key="test-notion-key",
        notion_database_id="test-database-id",
        auth_token="test-auth-token",
        use_llm_parser=False,
    )


@pytest.fixture
def sample_consultation_content() -> str:
    return """**기본 정보**

* 
**이름:** Kim Jimyeong 


* 
**상담 진행 상태:** 상담 대기 


* 
**상담 일시:** 12/23/2025 02:11 


* 
**제출 일시:** 12/23/2025 01:04 



**설문 답변 상세**

**STEP 1. 미국 이민 고려 사유**

* 
**사유:** 자녀 교육, 기타 


* 
**기타 내용:** 기타 사유 



**STEP 2. 희망 체류 시작 시기**

* 
**희망 시기:** 기타 (10년 이내) 



**STEP 3. 자녀 유무**

* 
**자녀 유무:** 예 


* 
**자녀 수:** 2명 


* 
**자녀 출생년도:** 2000, 2001 



**STEP 4. 현재 거주지**

* 
**거주지:** 기타 (000) 



**STEP 5. 과거 이민 전문가 상담 경험**

* 
**상담 여부:** 예 


* 
**상담 카테고리:** EB-5, EB-3, 기타 


* 
**기타 내용:** 0000 



**STEP 6. 현재 미국 비자 또는 신분 상태**

* 
**비자 상태:** 기타 (기타요ㅇ) 



**STEP 7. 연락처 정보**

* 
**이름:** Kim Jimyeong 


* 
**선호 연락 시간대:** 오후 2시쯤 


* 
**전화번호:** 01021028481 


* 
**이메일:** jimmy@mosa.kr 



**STEP 8. 추가 전달 내용**

* 
**내용:** 0000"""


@pytest.fixture
def sample_consultation_data() -> ConsultationData:
    return ConsultationData(
        basic_info=BasicInfo(
            name="Kim Jimyeong",
            consultation_status="상담 대기",
            consultation_datetime="12/23/2025 02:11",
            submission_datetime="12/23/2025 01:04",
        ),
        step1_immigration=Step1Immigration(reasons=["자녀 교육", "기타"], other_reason="기타 사유"),
        step2_timing=Step2Timing(preferred_timing="기타 (10년 이내)"),
        step3_children=Step3Children(
            has_children=True, child_count=2, birth_years=["2000", "2001"]
        ),
        step4_residence=Step4Residence(location="기타 (000)"),
        step5_prior_consultation=Step5PriorConsultation(
            has_experience=True, categories=["EB-5", "EB-3", "기타"], other_info="0000"
        ),
        step6_visa_status=Step6VisaStatus(status="기타 (기타요ㅇ)"),
        step7_contact=Step7Contact(
            name="Kim Jimyeong",
            preferred_time="오후 2시쯤",
            phone="01021028481",
            email="jimmy@mosa.kr",
        ),
        step8_additional=Step8Additional(content="0000"),
        raw_content="",
    )


@pytest.fixture
def sample_meeting_data() -> MeetingData:
    return MeetingData(
        title="Weekly Team Standup",
        participants=["Alice", "Bob", "Charlie"],
        summary=[
            "Discussed Q1 roadmap progress",
            "Reviewed sprint backlog",
            "Identified blockers for deployment",
        ],
        action_items=[
            "Alice to complete API documentation",
            "Bob to fix authentication bug",
            "Charlie to schedule user testing",
        ],
        tags=["Development", "Planning"],
    )


@pytest.fixture
def mock_parser_service(sample_consultation_data: ConsultationData):
    mock = MagicMock()
    mock.parse_consultation_text = MagicMock(return_value=sample_consultation_data)
    return mock


@pytest.fixture
def mock_llm_service(sample_meeting_data: MeetingData):
    mock = MagicMock()
    mock.parse_meeting_text = AsyncMock(return_value=sample_meeting_data)
    return mock


@pytest.fixture
def mock_notion_service():
    mock = MagicMock()
    mock.create_consultation_page = AsyncMock(return_value="https://notion.so/test-page-id")
    mock.create_meeting_page = AsyncMock(return_value="https://notion.so/test-page-id")
    return mock


@pytest.fixture
def test_client(mock_settings: Settings) -> TestClient:
    app.dependency_overrides[get_settings] = lambda: mock_settings
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_meeting_content() -> str:
    """Sample meeting content for LLM parsing tests."""
    return """주간 팀 미팅

참석자: Alice, Bob, Charlie

논의 내용:
- Q1 로드맵 진행 상황 검토
- 스프린트 백로그 검토
- 배포 관련 장애 요소 확인

액션 아이템:
- Alice: API 문서 작성
- Bob: 인증 버그 수정
- Charlie: 사용자 테스트 일정 잡기"""


@pytest.fixture
def sample_timestamp() -> datetime:
    return datetime(2026, 1, 22, 10, 0, 0, tzinfo=timezone.utc)
