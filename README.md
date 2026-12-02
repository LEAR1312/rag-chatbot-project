# 학사 안내 RAG MVP
실습용 가상 PDF 3개를 pypdf로 읽고 키워드 점수로 검색한 뒤 Ollama qwen2.5:1.5b로 답변을 생성합니다. AI 연결 실패 시 검색 원문만 표시하며 AI 생성 성공으로 표시하지 않습니다.

Windows PowerShell에서 실행:

    py -m pip install -r requirements.txt
    py app.py

브라우저에서 http://localhost:8000 접속. AI 답변을 사용하려면 Ollama 설치 후 다른 터미널에서 `ollama pull qwen2.5:1.5b` 실행 (Ollama 서비스 실행 필요).

테스트 질문: 장학금 신청 기간은? / 졸업 학점은? / 수강 정정 기간은? / 학교 근처 맛집은?

기획서의 Bedrock, OpenSearch, AWS 배포 대신 로컬 키워드 검색과 로컬 모델을 사용한 임시 구현입니다. AWS 배포는 미완료입니다.
