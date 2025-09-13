# 보험 계약서 스키마 추출기 (Kor 기반)

보험 계약서를 LLM을 통해 구조화된 JSON으로 변환하는 시스템입니다.

## 🎯 주요 기능

- 📄 **구조화된 데이터 추출**: 보험 계약서 및 첨부 문서에서 JSON 스키마에 맞는 데이터 추출
- ⚠️ **중복/충돌 데이터 탐지**: 동일 필드에 다른 값이 있을 경우 자동 감지
- ❌ **누락 필드 자동 감지**: 필수 필드 누락 시 자동 보고
- 📊 **신뢰도 점수 제공**: 추출된 각 값의 confidence level 제공
- 🚀 **FastAPI RESTful API**: 웹 서비스로 쉽게 통합 가능
- 🔧 **Kor 라이브러리 기반**: LangChain과 통합된 구조화된 추출

## 📁 프로젝트 구조

```
document-extractor/
├── schemas.py          # Pydantic 데이터 모델 정의
├── kor_schemas.py      # Kor 스키마 정의
├── extractor.py        # 핵심 추출 로직
├── main.py            # FastAPI 애플리케이션
├── config.py          # 환경 설정
├── test_extraction.py # 추출 테스트
├── example_usage.py   # API 사용 예제
├── run_test.py        # 빠른 설정 및 테스트
└── requirements.txt   # 의존성 패키지
```

## 🚀 빠른 시작

### 1. 환경 설정

```bash
# 방법 1: .env 파일 사용 (권장)
cp env.template .env
# .env 파일을 열어서 실제 API 키로 수정하세요

# 방법 2: 환경변수로 직접 설정
export OPENAI_API_KEY="your-openai-api-key"
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 빠른 테스트

```bash
python run_test.py
```

### 4. API 서버 실행

```bash
# 권장: start_server.py 사용 (자동 환경변수 로드)
python start_server.py

# 또는 직접 실행
uvicorn main:app --reload
```

API 문서: http://localhost:8000/docs

## 📖 사용법

### Python으로 직접 사용

```python
from schemas import DocumentChunk
from extractor import InsuranceContractExtractor

# 추출기 초기화
extractor = InsuranceContractExtractor()

# 문서 청크 생성
documents = [
    DocumentChunk(
        content="계약번호: MHI-2025-001\n계약자: 김철수...",
        source="본 계약서",
        chunk_index=0
    )
]

# 데이터 추출
result = extractor.extract_from_documents(documents)
print(result.data.dict())  # 추출된 데이터
print(result.conflicts)    # 충돌 목록
print(result.missing_fields)  # 누락 필드
```

### REST API 사용

```bash
# 간단한 추출
curl -X POST "http://localhost:8000/extract/simple" \
  -H "Content-Type: application/json" \
  -d '["계약번호: MHI-2025-001\n보험료: 1,180,000원"]'

# 상세한 추출 요청
curl -X POST "http://localhost:8000/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      {
        "content": "계약번호: MHI-2025-001...",
        "source": "본 계약서",
        "chunk_index": 0
      }
    ]
  }'
```

## 🎯 지원하는 데이터 스키마

```json
{
  "contract_id": "string",           // 계약 번호
  "policyholder_age": "integer",     // 계약자 연령
  "policyholder_gender": "M|F",      // 계약자 성별
  "occupation_code": "string",       // 직업 코드
  "insured_object_type": "자동차|주택|생명|기타",  // 보험 대상 유형
  "insured_object_value": "number",  // 보험 대상 가액
  "coverage_codes": ["string"],      // 담보 코드 목록
  "coverage_limits": [...],          // 담보 한도 목록
  "gross_premium": "number",         // 총 보험료
  "effective_period_days": "integer" // 보험 기간 (일수)
}
```

## 🧪 테스트

```bash
# 기본 추출 테스트
python test_extraction.py

# API 테스트 (서버 실행 후)
python example_usage.py
```

## 📊 출력 예시

```json
{
  "data": {
    "contract_id": "MHI-2025-001",
    "policyholder_age": 41,
    "policyholder_gender": "M",
    "gross_premium": 1180000,
    // ... 기타 필드
  },
  "conflicts": [
    {
      "field": "gross_premium",
      "values": [1180000, 1200000],
      "sources": ["본 계약서", "전산 출력물"]
    }
  ],
  "missing_fields": ["occupation_code"],
  "processing_notes": [
    "총 6개 문서 청크 처리",
    "감지된 충돌: 2개"
  ]
}
```

## ⚙️ 설정

환경변수로 설정 가능:

- `OPENAI_API_KEY`: OpenAI API 키 (필수)
- `MODEL_NAME`: 사용할 모델 (기본값: gpt-3.5-turbo)
- `MODEL_TEMPERATURE`: 모델 온도 (기본값: 0.0)
- `API_HOST`: API 서버 호스트 (기본값: 0.0.0.0)
- `API_PORT`: API 서버 포트 (기본값: 8000)

## 🔧 기술 스택

- **Kor**: LLM 기반 구조화된 데이터 추출
- **LangChain**: LLM 통합 프레임워크
- **Pydantic**: 데이터 검증 및 스키마
- **FastAPI**: 고성능 웹 API 프레임워크
- **OpenAI GPT**: 언어 모델

## 📝 라이선스

MIT License
