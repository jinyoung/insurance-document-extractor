"""
보험 계약서 스키마 추출기 FastAPI 애플리케이션
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import logging

from schemas import ExtractionRequest, ExtractionResult, DocumentChunk
from extractor import InsuranceContractExtractor

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI 앱 생성
app = FastAPI(
    title="보험 계약서 스키마 추출기",
    description="Kor 라이브러리를 사용한 보험 계약서 구조화된 데이터 추출 API",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 전역 추출기 인스턴스
extractor = None


@app.on_event("startup")
async def startup_event():
    """앱 시작 시 추출기 초기화"""
    global extractor
    try:
        extractor = InsuranceContractExtractor()
        logger.info("보험 계약서 추출기 초기화 완료")
    except Exception as e:
        logger.warning(f"추출기 초기화 실패: {str(e)}")
        logger.warning("OPENAI_API_KEY가 설정되지 않았을 수 있습니다. 런타임에 초기화됩니다.")
        extractor = None


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "보험 계약서 스키마 추출기 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy", "extractor_ready": extractor is not None}


@app.post("/extract", response_model=ExtractionResult)
async def extract_insurance_data(request: ExtractionRequest):
    """
    보험 계약서에서 구조화된 데이터 추출
    
    Args:
        request: 추출 요청 (문서 청크 목록 포함)
    
    Returns:
        ExtractionResult: 추출된 데이터 및 품질 리포트
    """
    try:
        global extractor
        if not extractor:
            try:
                extractor = InsuranceContractExtractor()
            except Exception as init_error:
                raise HTTPException(
                    status_code=500, 
                    detail=f"추출기 초기화 실패: {str(init_error)}. OPENAI_API_KEY를 확인하세요."
                )
        
        if not request.documents:
            raise HTTPException(status_code=400, detail="문서가 제공되지 않았습니다.")
        
        logger.info(f"추출 요청 수신: {len(request.documents)}개 문서")
        
        # 데이터 추출
        result = extractor.extract_from_documents(request.documents)
        
        logger.info(f"추출 완료: {len(result.conflicts)}개 충돌, {len(result.missing_fields)}개 누락")
        
        return result
        
    except Exception as e:
        logger.error(f"추출 오류: {str(e)}")
        raise HTTPException(status_code=500, detail=f"추출 중 오류가 발생했습니다: {str(e)}")


@app.post("/extract/simple")
async def extract_simple(documents: List[str]):
    """
    간단한 텍스트 목록으로 데이터 추출
    
    Args:
        documents: 문서 텍스트 목록
    
    Returns:
        ExtractionResult: 추출된 데이터 및 품질 리포트
    """
    try:
        # 문서 청크로 변환
        chunks = [
            DocumentChunk(
                content=doc,
                source=f"document_{i+1}",
                chunk_index=i
            )
            for i, doc in enumerate(documents)
        ]
        
        request = ExtractionRequest(documents=chunks)
        return await extract_insurance_data(request)
        
    except Exception as e:
        logger.error(f"간단 추출 오류: {str(e)}")
        raise HTTPException(status_code=500, detail=f"추출 중 오류가 발생했습니다: {str(e)}")


@app.get("/schema")
async def get_schema():
    """지원하는 스키마 정보 반환"""
    return {
        "fields": {
            "contract_id": {"type": "string", "description": "계약 번호"},
            "policyholder_age": {"type": "integer", "description": "계약자 연령"},
            "policyholder_gender": {"type": "enum", "options": ["M", "F"], "description": "계약자 성별"},
            "occupation_code": {"type": "string", "description": "직업 코드"},
            "insured_object_type": {"type": "enum", "options": ["자동차", "주택", "생명", "기타"], "description": "보험 대상 유형"},
            "insured_object_value": {"type": "number", "description": "보험 대상 가액"},
            "coverage_codes": {"type": "array", "description": "담보 코드 목록"},
            "coverage_limits": {"type": "array", "description": "담보 한도 목록"},
            "gross_premium": {"type": "number", "description": "총 보험료"},
            "effective_period_days": {"type": "integer", "description": "보험 기간 (일수)"}
        },
        "confidence_levels": ["high", "medium", "low"]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
