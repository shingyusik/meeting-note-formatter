# Meeting Note Formatter (MNF)

비정형 회의 요약 텍스트를 Notion 데이터베이스에 자동으로 정형화하여 저장하는 서비스입니다.

## Features

- **웹훅 기반 자동화**: Zoom, 휴대폰 녹음, 수동 입력 등 다양한 소스에서 회의록 수신
- **LLM 기반 구조화**: OpenAI GPT-4o-mini를 활용한 회의 내용 자동 파싱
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
OPENAI_API_KEY=sk-your-openai-api-key
NOTION_API_KEY=secret_your-notion-integration-token
NOTION_DATABASE_ID=your-database-id
AUTH_TOKEN=your-secure-auth-token
```

### 4. Notion 데이터베이스 설정

Notion에서 다음 속성을 가진 데이터베이스를 생성:

| 속성 이름 | 타입 | 설명 |
|----------|------|------|
| Name | Title | 회의 제목 |
| Date | Date | 회의 날짜 |
| Source | Select | 소스 (Zoom, Phone, Manual) |
| Tags | Multi-select | 태그 (Development, Planning 등) |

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

### 회의록 전송

```bash
curl -X POST http://localhost:8000/api/v1/webhook/meeting \
  -H "Content-Type: application/json" \
  -H "X-Auth-Token: your-secure-auth-token" \
  -d '{
    "source": "Zoom",
    "content": "주간 팀 미팅\n\n참석자: 김철수, 이영희, 박민수\n\n논의 내용:\n- Q1 로드맵 진행 상황 검토\n- 신규 기능 개발 일정 논의\n- 버그 수정 우선순위 결정\n\n액션 아이템:\n- 김철수: API 문서 작성 (금요일까지)\n- 이영희: UI 디자인 검토\n- 박민수: 테스트 케이스 추가"
  }'
```

### 응답 예시

```json
{
  "status": "success",
  "page_url": "https://www.notion.so/your-page-id",
  "message": "Meeting notes processed and saved to Notion"
}
```

## 생성되는 Notion 페이지 구조

```
📄 주간 팀 미팅

속성: 📅 2026-01-22 | 🏷️ Development | 🤖 Zoom

💡 핵심 요약 (Callout)
• Q1 로드맵 진행 상황 검토 완료
• 신규 기능 개발 일정 확정
• 버그 수정 우선순위 결정

## ✅ Action Items
☐ 김철수: API 문서 작성 (금요일까지)
☐ 이영희: UI 디자인 검토
☐ 박민수: 테스트 케이스 추가

▶ 📜 원본 텍스트 (Toggle - 펼쳐서 확인)
```

## 프로젝트 구조

```
meeting-note-formatter/
├── src/mnf/
│   ├── __init__.py
│   ├── config.py           # 환경 설정
│   ├── main.py             # FastAPI 앱
│   ├── api/
│   │   ├── dependencies.py # 인증 등 의존성
│   │   └── routes/
│   │       └── webhook.py  # 웹훅 엔드포인트
│   ├── models/
│   │   ├── webhook.py      # 웹훅 페이로드 모델
│   │   └── meeting.py      # 회의 데이터 모델
│   ├── services/
│   │   ├── llm.py          # OpenAI 서비스
│   │   └── notion.py       # Notion 서비스
│   ├── utils/
│   │   └── chunking.py     # 텍스트 청킹
│   └── workflow/
│       ├── state.py        # 워크플로우 상태
│       ├── graph.py        # LangGraph 정의
│       └── nodes/
│           ├── parse.py    # LLM 파싱 노드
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
              (LLM)         (Validate)    (API Call)
```

- **Parse Node**: OpenAI GPT-4o-mini의 Structured Output을 사용하여 회의 내용 구조화
- **Map Node**: 데이터 유효성 검증
- **Load Node**: Notion API를 통해 페이지 생성

## 에러 처리

- **파싱 실패**: 원본 텍스트를 그대로 저장하고 제목을 "[Parsing Failed] 회의록"으로 설정
- **Notion API 제한**: 2000자 초과 텍스트 자동 분할

## License

MIT
