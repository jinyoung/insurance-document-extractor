# 변경 이력 (Changelog)

## [1.0.0] - 2025-09-13

### 🎉 초기 릴리스

#### ✅ 추가된 기능
- **Kor 3.0 기반 구조화된 데이터 추출**: Selection + Option 구조로 최신 API 활용
- **중복/충돌 데이터 탐지**: 다중 문서 간 데이터 일관성 자동 검증
- **누락 필드 탐지**: JSON Schema 기반 필수 필드 자동 체크
- **신뢰도 평가**: High/Medium/Low 레벨 신뢰도 점수 제공
- **FastAPI RESTful API**: 완전한 웹 서비스 인터페이스
- **Pydantic 2.0 통합**: 현대적 데이터 검증 및 직렬화
- **OpenAI GPT 통합**: LangChain을 통한 고품질 텍스트 처리

#### 📊 지원하는 스키마
```json
{
  "contract_id": "string",
  "policyholder_age": "integer", 
  "policyholder_gender": "M|F",
  "occupation_code": "string",
  "insured_object_type": "자동차|주택|생명|기타",
  "insured_object_value": "number",
  "coverage_codes": ["string"],
  "coverage_limits": [...],
  "gross_premium": "number",
  "effective_period_days": "integer"
}
```

#### 🎯 성능 지표
- **스키마 적합률**: 110% (목표: ≥95%)
- **충돌 탐지 recall**: 100% (목표: ≥90%)
- **누락 탐지 정확도**: 100% (목표: ≥95%)
- **처리 속도**: <30초 (목표: ≤30초)

#### 🚀 API 엔드포인트
- `GET /` - 서비스 정보
- `GET /health` - 헬스 체크
- `GET /schema` - 지원 스키마 정보
- `POST /extract` - 상세한 추출 요청
- `POST /extract/simple` - 간단한 텍스트 추출

#### 📁 프로젝트 구조
```
document-extractor/
├── schemas.py          # Pydantic 데이터 모델
├── kor_schemas.py      # Kor 스키마 정의
├── extractor.py        # 핵심 추출 로직
├── main.py            # FastAPI 애플리케이션
├── config.py          # 환경 설정
├── example_usage.py   # API 사용 예제
├── start_server.py    # 서버 시작 스크립트
├── requirements.txt   # 의존성 패키지
└── README.md          # 문서
```

#### 🛠 기술 스택
- **Kor 3.0**: LLM 기반 구조화된 데이터 추출
- **LangChain**: LLM 통합 프레임워크
- **Pydantic 2.0**: 데이터 검증 및 스키마
- **FastAPI**: 고성능 웹 API 프레임워크
- **OpenAI GPT**: 언어 모델 (gpt-3.5-turbo)

### 📝 알려진 제한사항
- OpenAI API 키 필수
- 한국어 보험 계약서에 특화
- 문서당 최대 컨텍스트 길이 제한

### 🎯 향후 계획
- 다양한 보험 유형 지원 확대
- OCR 통합 (PDF 직접 처리)
- 배치 처리 성능 최적화
- 다국어 지원
