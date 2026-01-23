# Meeting Note Formatter (MNF)

구조화된 텍스트를 Notion 데이터베이스에 자동으로 저장하는 서비스입니다.

현재 **상담 내용 정형화(Consultation Formatter)**가 메인 기능이며, 텍스트 파서를 사용하여 구조화된 설문 데이터를 Notion에 저장합니다.

## Features

- **웹훅 기반 자동화**: 구조화된 텍스트를 Notion에 자동 저장
- **JSON 기반 입력**: 구조화된 JSON 데이터를 직접 수신하여 처리 (파싱 오류 제거)
- **선택적 LLM 지원**: 필요시 OpenAI GPT-4o-mini를 활용한 회의 내용 파싱 (기본 비활성화)
- **Notion 연동**: 정형화된 템플릿으로 Notion 페이지 자동 생성
- **LangGraph 워크플로우**: 안정적인 ETL 파이프라인

## Quick Start (uv 사용)

### 1. uv 설치 (없는 경우)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. 프로젝트 설정

```bash
# 프로젝트 클론
git clone <repository-url>
cd meeting-note-formatter

# 의존성 설치 (가상환경 자동 생성)
uv sync
```

### 3. 환경 변수 설정

```bash
cp .env.example .env
```

`.env` 파일을 편집하여 필요한 값을 설정:

```env
# 상담 데이터 파싱에는 불필요하지만, LLM 기능 사용시 필요
OPENAI_API_KEY=sk-your-openai-api-key  # Optional

# 필수 - Notion 연동
NOTION_API_KEY=secret_your-notion-integration-token
NOTION_DATABASE_ID=your-database-id
AUTH_TOKEN=your-secure-auth-token

# LLM 파서 사용 여부 (기본값: False)
USE_LLM_PARSER=false
```

### 4. Notion 데이터베이스 설정

Notion에서 다음 속성을 가진 데이터베이스를 생성:

| 속성 이름 | 타입 | 설명 |
|----------|------|------|
| Name | Title | 상담자 이름 / 회의 제목 |
| Date | Date | 상담/회의 날짜 |
| Status | Select | 상담 상태 (상담 대기, 상담 완료 등) |
| Source | Select | 소스 (선택 사항) |
| Tags | Multi-select | 태그 (선택 사항) |

**중요**: Notion Integration을 생성하고 데이터베이스에 연결해야 합니다.
- [Notion Integrations](https://www.notion.so/my-integrations)에서 Integration 생성
- 데이터베이스 페이지에서 "..." → "Connections" → Integration 추가

### 5. 서버 실행

```bash
# 개발 모드 (auto-reload)
uv run uvicorn mnf.main:app --reload

# 또는 스크립트 사용
uv run mnf
```

서버가 `http://localhost:8000`에서 실행됩니다.

## API 사용법

### Health Check

```bash
curl http://localhost:8000/health
```

### 상담 내용 전송 (Consultation - Default)

```bash
curl -X POST http://localhost:8000/api/v1/webhook/consultation \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: your-secure-auth-token" \
  -d '{
    "content": {
        "basic_info": {
            "name": "홍길동",
            "consultation_status": "상담 대기",
            "consultation_datetime": "2026-01-23 15:00",
            "submission_datetime": "2026-01-23 14:00"
        },
        "step1_immigration": { "reasons": ["자녀 교육"] },
        "step2_timing": { "preferred_timing": "1년 이내" },
        "step3_children": { "has_children": true, "child_count": 2, "birth_years": ["2015", "2018"] },
        "step4_residence": { "location": "서울" },
        "step5_prior_consultation": { "has_experience": false },
        "step6_visa_status": { "status": "없음" },
        "step7_contact": {
            "name": "홍길동",
            "preferred_time": "오후 2시",
            "phone": "010-1234-5678",
            "email": "test@example.com"
        },
        "step8_additional": { "content": "잘 부탁드립니다." }
    }
  }'
```

### 응답 예시

```json
{
  "status": "success",
  "page_url": "https://www.notion.so/your-page-id",
  "message": "Consultation data processed and saved to Notion"
}
```

### 회의록 전송 (Meeting - LLM Required)

LLM 기반 회의록 파싱을 사용하려면 `USE_LLM_PARSER=true`로 설정하고 `OPENAI_API_KEY`를 제공해야 합니다.

```bash
curl -X POST http://localhost:8000/api/v1/webhook/meeting \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: your-secure-auth-token" \
  -d '{
    "source": "Zoom",
    "content": "주간 팀 미팅\n\n참석자: 김철수, 이영희, 박민수\n\n논의 내용:\n- Q1 로드맵 진행 상황 검토\n- 신규 기능 개발 일정 논의\n\n액션 아이템:\n- 김철수: API 문서 작성"
  }'
```

## 생성되는 Notion 페이지 구조

### 상담 내용 (Consultation)

```
📋 기본 정보
─────────────────
• 이름: 김철수
• 상담 상태: 상담 대기
• 상담 일시: 01/23/2026 14:00
• 제출 일시: 01/23/2026 13:00
─────────────────

🇺🇸 STEP 1. 미국 이민 고려 사유
─────────────────
• 사유: 자녀 교육
─────────────────

📅 STEP 2. 희망 체류 시작 시기
─────────────────
• 희망 시기: 2-3년 이내
─────────────────

👨‍👩‍👧‍👦 STEP 3. 자녀 유무
─────────────────
• 자녀 유무: 예
• 자녀 수: 2명
• 출생년도: 2010, 2012
─────────────────

... (STEP 4-8 생략) ...

📞 STEP 7. 연락처 정보
─────────────────
• 이름: 김철수
• 전화번호: 010-1234-5678
• 이메일: test@example.com
─────────────────

📝 STEP 8. 추가 전달 내용
─────────────────
별도 문의사항 없음
─────────────────

▶ 📜 원본 텍스트 보기 (Toggle)
```

### 회의록 (Meeting - LLM 기반)

```
📄 주간 팀 미팅

속성: 📅 2026-01-22 | 🏷️ Development | 🤖 Zoom

💡 핵심 요약 (Callout)
• Q1 로드맵 진행 상황 검토 완료
• 신규 기능 개발 일정 확정

## ✅ Action Items
☐ 김철수: API 문서 작성

▶ 📜 원본 텍스트 (Toggle)
```

## 프로젝트 구조

```
meeting-note-formatter/
├── src/mnf/
│   ├── __init__.py
│   ├── config.py           # 환경 설정 (LLM 사용 여부 포함)
│   ├── main.py             # FastAPI 앱
│   ├── api/
│   │   ├── dependencies.py # 인증 등 의존성
│   │   └── routes/
│   │       └── webhook.py  # 웹훅 엔드포인트 (/consultation, /meeting)
│   ├── models/
│   │   ├── webhook.py      # 웹훅 페이로드 모델
│   │   ├── consultation.py # 상담 데이터 모델
│   │   └── meeting.py      # 회의 데이터 모델 (LLM용)
│   ├── services/
│   │   ├── parser.py       # 텍스트 파서 (정규식 기반)
│   │   ├── llm.py         # OpenAI 서비스 (선택적)
│   │   └── notion.py      # Notion 서비스
│   ├── utils/
│   │   └── chunking.py    # 텍스트 청킹
│   └── workflow/
│       ├── state.py        # 워크플로우 상태
│       ├── graph.py        # LangGraph 정의
│       └── nodes/
│           ├── parse.py    # 파싱 노드 (Parser/LLM)
│           ├── map.py      # 매핑 노드
│           └── load.py     # Notion 로드 노드
├── tests/
├── pyproject.toml
├── .env.example
└── README.md
```

## 개발

### 테스트 실행

```bash
# 전체 테스트 실행
uv run pytest

# 커버리지 포함
uv run pytest --cov=mnf

# 특정 테스트 실행
uv run pytest tests/test_api/test_webhook.py -v
```

### 코드 품질

```bash
# 린트 검사
uv run ruff check .

# 린트 자동 수정
uv run ruff check --fix .
```

## 아키텍처

```
[Webhook] → [Parse Node] → [Map Node] → [Load Node] → [Notion Page]
              (Parser/LLM)   (Validate)    (API Call)
```

### 파싱 옵션

- **Parser Mode (Default)**: 정규식을 사용하여 구조화된 텍스트 파싱
  - 상담 내용 형식 (STEP 1-8)에 최적화
  - LLM API 호출 없이 빠르게 동작

- **LLM Mode (Optional)**: OpenAI GPT-4o-mini의 Structured Output 사용
  - 자유로운 형식의 회의록 파싱에 적합
  - `USE_LLM_PARSER=true` 및 `OPENAI_API_KEY` 필요

### 워크플로우 노드

- **Parse Node**: 텍스트 파서 또는 LLM을 사용하여 데이터 구조화
- **Map Node**: 데이터 유효성 검증
- **Load Node**: Notion API를 통해 페이지 생성

## 에러 처리

- **파싱 실패**: 원본 텍스트를 그대로 저장하고 제목/이름을 "[Parsing Failed]"로 설정
- **Notion API 제한**: 2000자 초과 텍스트 자동 분할

## License

MIT
