"""Consultation data model for structured extraction from webhook text."""

from typing import Optional

from pydantic import BaseModel, Field


class BasicInfo(BaseModel):
    """기본 정보 섹션."""

    name: str = Field(description="이름")
    consultation_status: str = Field(description="상담 진행 상태")
    consultation_datetime: str = Field(description="상담 일시")
    submission_datetime: str = Field(description="제출 일시")


class Step1Immigration(BaseModel):
    """STEP 1. 미국 이민 고려 사유."""

    reasons: list[str] = Field(default_factory=list, description="이민 사유 리스트")
    other_reason: Optional[str] = Field(default=None, description="기타 내용")


class Step2Timing(BaseModel):
    """STEP 2. 희망 체류 시작 시기."""

    preferred_timing: str = Field(description="희망 시기")


class Step3Children(BaseModel):
    """STEP 3. 자녀 유무."""

    has_children: bool = Field(description="자녀 유무")
    child_count: Optional[int] = Field(default=None, description="자녀 수")
    birth_years: list[str] = Field(default_factory=list, description="자녀 출생년도 리스트")


class Step4Residence(BaseModel):
    """STEP 4. 현재 거주지."""

    location: str = Field(description="거주지")


class Step5PriorConsultation(BaseModel):
    """STEP 5. 과거 이민 전문가 상담 경험."""

    has_experience: bool = Field(description="상담 여부")
    categories: list[str] = Field(default_factory=list, description="상담 카테고리")
    other_info: Optional[str] = Field(default=None, description="기타 내용")


class Step6VisaStatus(BaseModel):
    """STEP 6. 현재 미국 비자 또는 신분 상태."""

    status: str = Field(description="비자 상태")


class Step7Contact(BaseModel):
    """STEP 7. 연락처 정보."""

    name: str = Field(description="이름")
    preferred_time: str = Field(description="선호 연락 시간대")
    phone: str = Field(description="전화번호")
    email: str = Field(description="이메일")


class Step8Additional(BaseModel):
    """STEP 8. 추가 전달 내용."""

    content: str = Field(default="", description="추가 내용")


class ConsultationData(BaseModel):
    """전체 상담 데이터."""

    basic_info: BasicInfo
    step1_immigration: Step1Immigration
    step2_timing: Step2Timing
    step3_children: Step3Children
    step4_residence: Step4Residence
    step5_prior_consultation: Step5PriorConsultation
    step6_visa_status: Step6VisaStatus
    step7_contact: Step7Contact
    step8_additional: Step8Additional

    # 원본 텍스트 보관
    raw_content: str = Field(default="", description="원본 텍스트")
