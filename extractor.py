"""
Kor 기반 보험 계약서 데이터 추출기
"""
import os
import re
from typing import List, Dict, Any, Optional
from datetime import datetime

from langchain_openai import ChatOpenAI
from kor import create_extraction_chain
from kor_schemas import create_kor_schema, create_pydantic_schema
from config import config
from schemas import (
    InsuranceContract, ExtractionResult, ConflictInfo, 
    DocumentChunk, ConfidenceLevel, Gender, InsuredObjectType
)


class InsuranceContractExtractor:
    """보험 계약서 데이터 추출기"""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", temperature: float = 0.0):
        """
        Args:
            model_name: 사용할 LLM 모델명
            temperature: 모델 온도
        """
        self.model_name = model_name
        self.temperature = temperature
        self.llm = None
        self.extraction_chain = None
        self._initialize_llm()
        self._initialize_chain()
    
    def _initialize_llm(self):
        """LLM 초기화"""
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY 환경변수가 설정되지 않았습니다.")
        
        self.llm = ChatOpenAI(
            model_name=self.model_name,
            temperature=self.temperature,
            max_tokens=config.MAX_TOKENS,
            model_kwargs={
                'frequency_penalty': 0,
                'presence_penalty': 0,
                'top_p': 1.0
            }
        )
    
    def _initialize_chain(self):
        """Kor extraction chain 초기화"""
        # Pydantic 기반 스키마 사용
        schema, validator = create_pydantic_schema()
        
        self.extraction_chain = create_extraction_chain(
            self.llm, 
            schema, 
            encoder_or_encoder_class='json',
            validator=validator
        )
    
    def extract_from_chunk(self, chunk: DocumentChunk) -> Dict[str, Any]:
        """단일 문서 청크에서 데이터 추출"""
        try:
            # 청크 내용에 출처 정보 추가
            enhanced_content = f"[문서 출처: {chunk.source}]\n{chunk.content}"
            
            result = self.extraction_chain.invoke(enhanced_content)
            
            # 결과 정리
            extracted_data = result.get('validated_data', {})
            if hasattr(extracted_data, 'dict'):
                extracted_data = extracted_data.dict()
            
            # 결과가 None이거나 비어있으면 빈 딕셔너리로 초기화
            if extracted_data is None:
                extracted_data = {}
            
            # 메타데이터 추가
            extracted_data['_source'] = chunk.source
            extracted_data['_chunk_index'] = chunk.chunk_index
            extracted_data['_confidence'] = self._assess_confidence(extracted_data, chunk.content)
            
            return extracted_data
            
        except Exception as e:
            print(f"청크 추출 오류 (출처: {chunk.source}): {str(e)}")
            return {
                '_source': chunk.source,
                '_chunk_index': chunk.chunk_index,
                '_error': str(e)
            }
    
    def _assess_confidence(self, data: Dict[str, Any], content: str) -> ConfidenceLevel:
        """추출된 데이터의 신뢰도 평가"""
        confidence_score = 0
        total_fields = 0
        
        # 추출된 필드 수와 내용의 명확성 평가
        for key, value in data.items():
            if key.startswith('_'):
                continue
                
            total_fields += 1
            
            if value is not None:
                confidence_score += 1
                
                # 특정 패턴이 명확하게 있는지 확인
                if key == 'contract_id' and re.search(r'[A-Z]+-\d+-\d+', str(value)):
                    confidence_score += 0.5
                elif key == 'gross_premium' and re.search(r'\d+[,]*\d*원', content):
                    confidence_score += 0.5
                elif key == 'policyholder_age' and re.search(r'\d{4}년.*\d{1,2}월.*\d{1,2}일생', content):
                    confidence_score += 0.5
        
        if total_fields == 0:
            return ConfidenceLevel.LOW
        
        confidence_ratio = confidence_score / total_fields
        
        if confidence_ratio >= 0.8:
            return ConfidenceLevel.HIGH
        elif confidence_ratio >= 0.5:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW
    
    def extract_from_documents(self, documents: List[DocumentChunk]) -> ExtractionResult:
        """여러 문서에서 데이터 추출 및 병합"""
        # 각 청크에서 데이터 추출
        chunk_results = []
        for chunk in documents:
            result = self.extract_from_chunk(chunk)
            if not result.get('_error'):
                chunk_results.append(result)
        
        # 결과 병합
        merged_data = self._merge_chunk_results(chunk_results)
        
        # 충돌 탐지
        conflicts = self._detect_conflicts(chunk_results)
        
        # 누락 필드 탐지
        missing_fields = self._detect_missing_fields(merged_data)
        
        # 최종 결과 생성
        insurance_contract = InsuranceContract(**merged_data)
        
        return ExtractionResult(
            data=insurance_contract,
            conflicts=conflicts,
            missing_fields=missing_fields,
            processing_notes=[
                f"총 {len(documents)}개 문서 청크 처리",
                f"성공적으로 추출된 청크: {len(chunk_results)}개",
                f"감지된 충돌: {len(conflicts)}개",
                f"누락된 필드: {len(missing_fields)}개"
            ]
        )
    
    def _merge_chunk_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """청크 결과들을 병합"""
        merged = {}
        
        for result in results:
            for key, value in result.items():
                if key.startswith('_'):
                    continue
                    
                if value is None:
                    continue
                
                if key not in merged:
                    merged[key] = value
                elif key == 'coverage_codes' and isinstance(value, list):
                    # 리스트 필드는 union 처리
                    if isinstance(merged[key], list):
                        merged[key].extend(value)
                        merged[key] = list(set(merged[key]))  # 중복 제거
                    else:
                        merged[key] = value
                elif key == 'coverage_limits' and isinstance(value, list):
                    # Coverage limits 병합
                    if isinstance(merged[key], list):
                        merged[key].extend(value)
                    else:
                        merged[key] = value
                else:
                    # 단일 값 필드는 첫 번째 값 유지 (충돌은 별도 처리)
                    continue
        
        return merged
    
    def _detect_conflicts(self, results: List[Dict[str, Any]]) -> List[ConflictInfo]:
        """데이터 충돌 탐지"""
        conflicts = []
        field_values = {}
        
        # 각 필드별로 값들 수집
        for result in results:
            source = result.get('_source', 'unknown')
            confidence = result.get('_confidence', ConfidenceLevel.MEDIUM)
            
            for key, value in result.items():
                if key.startswith('_') or value is None:
                    continue
                
                if isinstance(value, list):
                    continue  # 리스트는 충돌 탐지에서 제외
                
                if key not in field_values:
                    field_values[key] = []
                
                field_values[key].append({
                    'value': value,
                    'source': source,
                    'confidence': confidence
                })
        
        # 충돌 탐지
        for field, values in field_values.items():
            if len(values) > 1:
                unique_values = set(str(v['value']) for v in values)
                if len(unique_values) > 1:
                    conflicts.append(ConflictInfo(
                        field=field,
                        values=[v['value'] for v in values],
                        sources=[v['source'] for v in values],
                        confidence_levels=[v['confidence'] for v in values]
                    ))
        
        return conflicts
    
    def _detect_missing_fields(self, data: Dict[str, Any]) -> List[str]:
        """누락 필드 탐지"""
        missing = []
        required_fields = [
            'contract_id', 'policyholder_age', 'policyholder_gender',
            'insured_object_type', 'insured_object_value', 'gross_premium'
        ]
        
        for field in required_fields:
            if field not in data or data[field] is None:
                missing.append(field)
        
        return missing
