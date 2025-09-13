"""
Kor 기반 스키마 정의
"""
from kor import Object, Text, Number, Selection, Option, from_pydantic
from schemas import InsuranceContract, CoverageLimit


def create_kor_schema():
    """Kor 스타일 스키마 생성"""
    
    # Coverage Limit 스키마
    coverage_limit_schema = Object(
        id="coverage_limit",
        description="보험 담보 한도 정보",
        attributes=[
            Text(
                id="coverage_code",
                description="담보 코드 (예: 대인배상Ⅰ, 대물배상, 자기차량손해)",
                examples=[
                    ("대물배상 2억원", "대물배상"),
                    ("자기차량손해 보상한도", "자기차량손해"),
                    ("대인배상Ⅰ 무한", "대인배상Ⅰ")
                ]
            ),
            Number(
                id="limit",
                description="보상 한도 금액 (원 단위)",
                examples=[
                    ("2억원", 200000000),
                    ("2천만원", 20000000),
                    ("무한", 999999999999)
                ]
            ),
            Number(
                id="deductible",
                description="자기부담금 (원 단위, 선택사항)",
                examples=[
                    ("자기부담금 50만원", 500000),
                    ("자기부담금 70만원", 700000)
                ]
            ),
            Selection(
                id="confidence",
                description="추출 신뢰도",
                options=[
                    Option(id="high", description="높음"),
                    Option(id="medium", description="보통"),
                    Option(id="low", description="낮음")
                ]
            )
        ],
        many=True
    )
    
    # 메인 보험 계약 스키마
    insurance_contract_schema = Object(
        id="insurance_contract",
        description="보험 계약서에서 추출할 주요 정보",
        attributes=[
            Text(
                id="contract_id",
                description="계약 번호",
                examples=[
                    ("계약번호: MHI-2025-001", "MHI-2025-001"),
                    ("계약번호 ABC-123-456", "ABC-123-456")
                ]
            ),
            Number(
                id="policyholder_age",
                description="계약자 연령 (숫자)",
                examples=[
                    ("1983년 2월 15일생", 41),
                    ("1984년 2월 15일생", 40)
                ]
            ),
            Selection(
                id="policyholder_gender",
                description="계약자 성별",
                options=[
                    Option(id="M", description="남성"),
                    Option(id="F", description="여성")
                ],
                examples=[
                    ("김철수 (남)", "M"),
                    ("김영희 (여)", "F")
                ]
            ),
            Text(
                id="occupation_code",
                description="직업 코드",
                examples=[
                    ("IT 엔지니어", "IT_ENG"),
                    ("사무직", "OFFICE"),
                    ("건설 현장 관리자", "CONSTRUCTION_MGR")
                ]
            ),
            Selection(
                id="insured_object_type",
                description="보험 대상 유형",
                options=[
                    Option(id="자동차", description="자동차"),
                    Option(id="주택", description="주택"),
                    Option(id="생명", description="생명"),
                    Option(id="기타", description="기타")
                ],
                examples=[
                    ("자동차보험", "자동차"),
                    ("현대자동차 쏘나타", "자동차")
                ]
            ),
            Number(
                id="insured_object_value",
                description="보험 대상 가액 (원 단위)",
                examples=[
                    ("차량가액 25,000,000원", 25000000),
                    ("약 24,000,000원", 24000000)
                ]
            ),
            Text(
                id="coverage_codes",
                description="담보 코드 목록",
                examples=[
                    ("대인배상Ⅰ, 대물배상, 자기차량손해", "대인배상Ⅰ"),
                    ("무보험차 상해 포함", "무보험차 상해")
                ],
                many=True
            ),
            Number(
                id="gross_premium",
                description="총 보험료 (원 단위)",
                examples=[
                    ("연간 1,180,000원", 1180000),
                    ("보험료: 1,200,000원", 1200000)
                ]
            ),
            Number(
                id="effective_period_days",
                description="보험 기간 (일수)",
                examples=[
                    ("2025년 1월 1일 ~ 2026년 1월 1일", 365),
                    ("1년", 365)
                ]
            ),
            Selection(
                id="confidence_score",
                description="전체 추출 신뢰도",
                options=[
                    Option(id="high", description="높음"),
                    Option(id="medium", description="보통"),
                    Option(id="low", description="낮음")
                ]
            )
        ],
        many=False
    )
    
    return insurance_contract_schema, coverage_limit_schema


def create_pydantic_schema():
    """Pydantic 기반 스키마 생성"""
    schema, validator = from_pydantic(InsuranceContract)
    return schema, validator


def create_coverage_pydantic_schema():
    """Coverage Limit Pydantic 스키마 생성"""
    schema, validator = from_pydantic(CoverageLimit)
    return schema, validator
