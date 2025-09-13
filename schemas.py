"""
보험 계약서 데이터 스키마 정의
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class ConfidenceLevel(str, Enum):
    """신뢰도 수준"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Gender(str, Enum):
    """성별"""
    M = "M"
    F = "F"


class InsuredObjectType(str, Enum):
    """보험 대상 유형"""
    CAR = "자동차"
    HOUSE = "주택"
    LIFE = "생명"
    OTHER = "기타"


class CoverageLimit(BaseModel):
    """담보 한도 정보"""
    coverage_code: str = Field(description="담보 코드")
    limit: float = Field(description="보상 한도 금액")
    deductible: Optional[float] = Field(default=None, description="자기부담금")
    confidence: ConfidenceLevel = Field(default=ConfidenceLevel.MEDIUM, description="신뢰도")


class InsuranceContract(BaseModel):
    """보험 계약서 메인 스키마"""
    contract_id: Optional[str] = Field(description="계약 번호")
    policyholder_age: Optional[int] = Field(description="계약자 연령")
    policyholder_gender: Optional[Gender] = Field(description="계약자 성별")
    occupation_code: Optional[str] = Field(description="직업 코드")
    insured_object_type: Optional[InsuredObjectType] = Field(description="보험 대상 유형")
    insured_object_value: Optional[float] = Field(description="보험 대상 가액")
    coverage_codes: List[str] = Field(default_factory=list, description="담보 코드 목록")
    coverage_limits: List[CoverageLimit] = Field(default_factory=list, description="담보 한도 목록")
    gross_premium: Optional[float] = Field(description="총 보험료")
    effective_period_days: Optional[int] = Field(description="보험 기간 (일수)")
    
    # 추가 메타데이터
    confidence_score: ConfidenceLevel = Field(default=ConfidenceLevel.MEDIUM, description="전체 신뢰도")


class ConflictInfo(BaseModel):
    """충돌 정보"""
    field: str = Field(description="충돌이 발생한 필드명")
    values: List[Any] = Field(description="충돌하는 값들")
    sources: List[str] = Field(description="각 값의 출처")
    confidence_levels: List[ConfidenceLevel] = Field(description="각 값의 신뢰도")


class ExtractionResult(BaseModel):
    """최종 추출 결과"""
    data: InsuranceContract = Field(description="추출된 보험 계약 데이터")
    conflicts: List[ConflictInfo] = Field(default_factory=list, description="충돌 목록")
    missing_fields: List[str] = Field(default_factory=list, description="누락된 필드 목록")
    processing_notes: List[str] = Field(default_factory=list, description="처리 노트")


class DocumentChunk(BaseModel):
    """문서 청크"""
    content: str = Field(description="문서 내용")
    source: str = Field(description="문서 출처")
    chunk_index: int = Field(description="청크 인덱스")


class ExtractionRequest(BaseModel):
    """추출 요청"""
    documents: List[DocumentChunk] = Field(description="문서 청크 목록")
    model_name: str = Field(default="gpt-3.5-turbo", description="사용할 LLM 모델")
    temperature: float = Field(default=0.0, description="모델 온도")
