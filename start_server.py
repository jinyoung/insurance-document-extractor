#!/usr/bin/env python3
"""
API 서버 시작 스크립트
"""
import os
import uvicorn
from dotenv import load_dotenv
from main import app

# .env 파일에서 환경변수 로드
load_dotenv()

# 환경변수 확인
if not os.getenv("OPENAI_API_KEY"):
    print("❌ OPENAI_API_KEY가 설정되지 않았습니다.")
    print("다음 중 하나의 방법으로 설정하세요:")
    print("1. .env 파일에 OPENAI_API_KEY=your-api-key 추가")
    print("2. export OPENAI_API_KEY='your-api-key' 실행")
    exit(1)

if __name__ == "__main__":
    print("🚀 보험 계약서 스키마 추출기 API 서버 시작")
    print("📍 URL: http://127.0.0.1:8000")
    print("📖 API 문서: http://127.0.0.1:8000/docs")
    print("="*50)
    
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8000,
        log_level="info"
    )
