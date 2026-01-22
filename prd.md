# PRD: Meeting Note Formatter & Syncer

## 1. 개요 (Overview)

* **프로젝트명:** Meeting Note Formatter (MNF) Service
* **목적:** 외부(Zoom, STT 서비스, 메모 앱 등)에서 생성된 "비정형 요약 텍스트"를 웹훅으로 수신하여, 사전에 정의된 "Notion 정형 템플릿(Block Structure)"에 맞춰 자동으로 생성/업로드함.
* **핵심 가치:** 복사/붙여넣기 및 서식 정리 시간 제거 (Zero-click Documentation).

## 2. 해결하고자 하는 문제 (Problem Statement)

* 현재 회의 요약본이 있어도 노션 데이터베이스의 속성(Property)을 일일이 선택하고, 본문 내용을 보기 좋게(헤더, 체크박스, 콜아웃 등) 다듬는 데 불필요한 리소스가 소모됨.
* 단순 텍스트 붙여넣기는 가독성이 떨어져 사후 관리가 되지 않음.

## 3. 유저 스토리 (User Stories)

* **User:** 나는 줌 회의가 끝나거나 폰으로 녹음된 요약본이 나오면,
* **Action:** 별도의 조작 없이 내 노션 '회의록 DB'에 자동으로 페이지가 생성되기를 원한다.
* **Outcome:** 페이지에는 회의 날짜, 참석자, 핵심 결론(Callout), 할 일(Checklist)이 구분되어 정리되어 있어야 한다.

---

## 4. 시스템 아키텍처 (System Architecture)

### 4.1 데이터 흐름 (LangGraph Workflow)

LangGraph를 활용하여 아래의 단계를 노드(Node) 기반의 워크플로우로 구성함.

1. **Start Node (Trigger):** 웹훅으로 수신된 JSON Payload를 초기 State로 설정
2. **Parsing Node (LLM):** 텍스트 분석 및 구조화된 데이터(Struct) 변환 (실패 시 Retry 엣지 연결)
3. **Mapping Node (Logic):** 구조화된 데이터를 Notion Block Object로 변환
4. **Loading Node (Notion):** Notion API 호출 및 페이지 생성 (성공 시 End, 실패 시 Error Handler 이동)

### 4.2 기술 스택 (권장)

* **Runtime:** Python 3.10+ (FastAPI)
* **Orchestration:** LangGraph (LLM 기반 워크플로우 제어, 순환 프로세스 및 분기 처리)
* **Parsing Engine:** OpenAI `gpt-4o-mini` (Structured Output 모드 사용 - 비용 효율성 및 속도 최적화)
* **Destination:** Notion API (SDK: `notion-client`)

---

## 5. 기능 요구사항 (Functional Requirements)

### 5.1 웹훅 수신 (Ingestion)

* **Endpoint:** `POST /api/v1/webhook/meeting`
* **Payload 규격:**
```json
{
  "source": "Zoom" | "Phone" | "Manual",
  "content": "회의 요약 텍스트 전체...",
  "timestamp": "ISO-8601 String (Optional)"
}

```


* **보안:** Header에 `X-Auth-Token`을 포함하여 간단한 인증 절차 수행.

### 5.2 텍스트 구조화 (Parsing & Extraction)

* 입력된 `content` 텍스트에서 다음 필드를 추출해야 함 (LLM 프롬프트 엔지니어링 필요):
1. **Title:** 회의 주제 또는 한 줄 요약
2. **Participants:** 언급된 사람 이름 리스트
3. **Summary:** 핵심 내용 (Bullet points 3~5개)
4. **Action Items:** 실행 과제 (To-do)
5. **Tags:** 회의 성격 (예: 개발, 기획, 경영 - Notion Select 옵션과 매핑)



### 5.3 노션 페이지 생성 (Formatting)

* 추출된 데이터를 기반으로 아래 구조의 노션 페이지를 생성해야 함.
* **속성 (Page Properties):**
* `Name`: [Title]
* `Date`: [수신 시각]
* `Source`: [Source] (Select)
* `Tags`: [Tags] (Multi-select)


* **본문 (Page Blocks):**
* **Callout Block (💡 핵심 요약):** 배경색 Gray, 아이콘 💡
* **Heading 2 (✅ Action Items):** To-do List 블록 나열
* **Toggle Block (📜 원본 텍스트):** 긴 텍스트는 토글 안에 숨김 처리 (가독성 확보)



### 5.4 예외 처리 (Error Handling)

* **Parsing 실패:** LLM이 구조화에 실패할 경우, 원본 텍스트를 본문에 그대로 덤프(Dump)하고 제목을 "[Parsing Failed] 회의록"으로 설정하여 저장.
* **Notion API 제한:** 텍스트가 블록당 2,000자를 넘을 경우 자동으로 분할(Chunking)하여 저장.

---

## 6. 데이터 모델 (Data Schema)

### 6.1 Notion Mapping Schema

*(Pydantic 모델로 구현될 구조)*

| Field | Type | Description | Notion Mapping |
| --- | --- | --- | --- |
| `title` | String | 회의 제목 | Page Title |
| `tags` | List[String] | 회의 태그 | Multi-select Property |
| `summary` | List[String] | 핵심 요약 리스트 | Bulleted List inside Callout |
| `tasks` | List[String] | 할 일 목록 | To-do Blocks |
| `full_text` | String | 원본 텍스트 | Paragraph inside Toggle |

---

## 7. UI/UX (Notion Template Design)

* **데이터베이스 뷰:** "보드 뷰(Board View)" 또는 "리스트 뷰" 사용 권장 (태그별/날짜별 정렬).
* **페이지 레이아웃 예시:**
> **[제목] 2026-01-22 시스템 아키텍처 회의**


> ## **속성:** 📅 오늘 | 🏷️ 개발 | 🤖 Zoom
> 
> 


> 💡 **핵심 요약**


> * 웹훅 기반의 미들웨어 구축 확정
> * Pydantic을 이용한 스키마 검증 도입
> 
> 


> **✅ Action Items**


> * [ ] FastAPI 프로젝트 세팅 (User)
> * [ ] Notion API 키 발급 (User)
> 
> 


> ▶ **📜 원본 텍스트 보기** (클릭 시 펼쳐짐)



---

## 8. 향후 확장 계획 (Roadmap)

* **Phase 1 (MVP):** 단일 템플릿 지원, Zoom/Text 입력 처리.
* **Phase 2:** 입력 텍스트 내 키워드(예: "[일정]") 감지 시 노션 캘린더 DB에도 동시 등록.
* **Phase 3:** 슬랙 봇 연동 (슬랙에서 `/note 텍스트` 입력 시 노션 적재).
