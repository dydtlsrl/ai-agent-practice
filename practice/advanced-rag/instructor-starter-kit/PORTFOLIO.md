# My Safety RAG Portfolio

## Chapter 01 — Basic RAG baseline

- 서비스 목적과 대상 사용자:
  - (직접 작성) 산업현장 안전 정보를 출처와 함께 안내하는 교육용 AI 어시스턴트. 현장 안전 판단을 대체하지 않는다.
- 전체 아키텍처와 오늘 구현한 빌딩블록:
  - React(Vite) → FastAPI `/api/query` → LangGraph(route → retrieve → specialist) → (LIVE일 때만) 임베딩 + Supabase pgvector Top-K → ChatOpenAI.
  - 오늘 직접 확인: MOCK 모드의 API 계약(200/422/403), 청킹 겹침 실험, PDF 품질 Gate dry-run, 오프라인 fixture 평가, 검색 후보 표시 UI.
- 직접 수정한 기능 및 파일:
  - `src.jsx`: 제목을 `My Safety AI Assistant`로 변경, 결과 영역에 "검색 후보 근거" 구역 추가(`sources`가 없으면 "표시할 검색 후보가 없습니다.", 있으면 출처·페이지 목록). 기존 JSON 출력, 상태 줄, 안전 문구, API 계약은 유지.
  - `PORTFOLIO.md`: 이 문서.
- 데이터셋 버전 / 모델 / 임베딩 / Top-K:
  - 데이터셋: fixture-v1(5문항, 연습용). 승인 PDF(KOSHA 안전대 ABC OPS, 3페이지)는 dry-run만 수행.
  - 모델·임베딩: LIVE 미실행(NOT_RUN). 설계상 임베딩 `text-embedding-3-small`(1536차원), 기본 Top-K 4(fixture는 3).
  - 청크 설정: 크기 1000 / 간격 800 / 겹침 200.
- 실제 측정한 지표와 한계:
  - PDF dry-run: pypdf FAIL(한글 매핑 깨짐) → pypdfium2 PASS, 3청크, 종료 코드 0, 임베딩 호출 0, DB 쓰기 0. 레이아웃 메모: 장식용 첫 글자 분리(DROP_CAP_SPLIT) 3건.
  - Fixture 평가: 5/5, 단위 테스트 7/7, 모델 API 호출 0. 이 점수는 작은 연습용 데이터의 값이며 실제 RAG 성능이 아니다.
  - LIVE 검색·답변 정확도, 지연, 비용, LangSmith trace: NOT_RUN (강사 제공 키 필요).
- 테스트/빌드 결과:
  - MOCK API: health 200, 빈 질문 422, 미승인 live=true 403.
  - `npm run build` 성공.
  - `pytest` 350 passed (임시 폴더를 저장소 밖으로 지정).
- Preview URL (공개 가능할 때):
  - STEP 12에서 확인 후 기입.
- 다음 Chapter에서 개선할 점:
  - (직접 작성) 예: LIVE 기준선 확보, 개발셋으로 Hit@K·근거 일치 측정, 장식 글자 분리 대응.
