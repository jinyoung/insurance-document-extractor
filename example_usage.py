"""
API 사용 예제
"""
import requests
import json


def test_api():
    """API 엔드포인트 테스트"""
    
    # API 서버 URL
    base_url = "http://localhost:8000"
    
    # 테스트 문서들
    test_documents = [
        """
        무한보험 주식회사 자동차보험 계약서
        계약번호: MHI-2025-001
        계약자: 김철수 (남, 1983년 2월 15일생)
        직업: IT 엔지니어 (사무직)
        차량: 현대자동차 쏘나타 (2021년식, 차량가액 25,000,000원)
        보험기간: 2025년 1월 1일 ~ 2026년 1월 1일
        보험료: 연간 1,180,000원 (일시납)
        보장내역:
        - 대인배상Ⅰ: 무한
        - 대물배상: 2억원
        - 자기차량손해: 보상한도 2천만원, 자기부담금 50만원
        """,
        """
        담보 상세 내역서
        계약번호: MHI-2025-001
        대물배상: 1억원
        자기차량손해: 보상한도 3천만원, 자기부담금 70만원
        """,
        """
        전산 출력물
        계약번호: MHI-2025-001
        보험료: 1,200,000원
        보험기간: 2025년 2월 1일 ~ 2026년 2월 1일
        """
    ]
    
    try:
        # 1. 헬스 체크
        print("1. 헬스 체크...")
        response = requests.get(f"{base_url}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}\n")
        
        # 2. 스키마 정보 조회
        print("2. 스키마 정보 조회...")
        response = requests.get(f"{base_url}/schema")
        print(f"Status: {response.status_code}")
        print(f"Schema fields: {list(response.json()['fields'].keys())}\n")
        
        # 3. 간단한 추출 테스트
        print("3. 간단한 추출 테스트...")
        response = requests.post(
            f"{base_url}/extract/simple",
            json=test_documents,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 추출 성공!")
            print(f"추출된 데이터:")
            print(json.dumps(result['data'], ensure_ascii=False, indent=2))
            print(f"\n충돌 감지: {len(result['conflicts'])}개")
            print(f"누락 필드: {len(result['missing_fields'])}개")
        else:
            print(f"❌ 추출 실패: {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ API 서버에 연결할 수 없습니다.")
        print("서버를 먼저 실행하세요: uvicorn main:app --reload")
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")


def test_detailed_extraction():
    """상세한 추출 요청 테스트"""
    
    base_url = "http://localhost:8000"
    
    # 상세한 요청 데이터
    request_data = {
        "documents": [
            {
                "content": "계약번호: MHI-2025-001\n계약자: 김철수 (남, 1983년 2월 15일생)\n보험료: 1,180,000원",
                "source": "메인 계약서",
                "chunk_index": 0
            },
            {
                "content": "계약번호: MHI-2025-001\n보험료: 1,200,000원\n담보: 대물배상 2억원",
                "source": "전산 출력물",
                "chunk_index": 1
            }
        ],
        "model_name": "gpt-3.5-turbo",
        "temperature": 0.0
    }
    
    try:
        print("상세한 추출 요청 테스트...")
        response = requests.post(
            f"{base_url}/extract",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 상세 추출 성공!")
            
            # 충돌 분석
            if result['conflicts']:
                print("\n⚠️  충돌 감지:")
                for conflict in result['conflicts']:
                    print(f"  - 필드: {conflict['field']}")
                    print(f"  - 값들: {conflict['values']}")
                    print(f"  - 출처: {conflict['sources']}")
            
            # 처리 노트
            print(f"\n📝 처리 노트:")
            for note in result['processing_notes']:
                print(f"  - {note}")
                
        else:
            print(f"❌ 상세 추출 실패: {response.status_code}")
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")


if __name__ == "__main__":
    print("=== 보험 계약서 추출기 API 테스트 ===\n")
    test_api()
    print("\n" + "="*50 + "\n")
    test_detailed_extraction()
