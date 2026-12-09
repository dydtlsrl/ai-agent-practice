# My Safety RAG Portfolio

## Chapter 01 — Basic RAG baseline

- 서비스 목적과 대상 사용자:
  - (직접 작성) 산업현장 안전 정보를 출처와 함께 안내하는 교육용 AI 어시스턴트. 현장 안전 판단을 대체하지 않는다.
- 전체 아키텍처와 오늘 구현한 빌딩블록:
  - React(Vite) → FastAPI `/api/query` → LangGraph(route → retrieve → specialist) → (LIVE일 때만) 임베딩 + Supabase pgvector Top-K → ChatOpenAI.
  - 오늘 직접 확인: MOCK 모드의 API 계약(200/422/403), 청킹 겹침 실험, PDF 품질 Gate dry-run, 오프라인 fixture 평가, 검색 후보 표시 UI.
  - 공용 Supabase 프로젝트에서 개인 DB 계정·개인 스키마로 격리해 실제 적재와 LIVE 질의까지 연결(`RAG_DB_BACKEND=postgres`). 공용 service_role 키는 사용하지 않음.
- 직접 수정한 기능 및 파일:
  - `src.jsx`: 제목을 `My Safety AI Assistant`로 변경, 결과 영역에 "검색 후보 근거" 구역 추가(`sources`가 없으면 "표시할 검색 후보가 없습니다.", 있으면 출처·페이지 목록). 기존 JSON 출력, 상태 줄, 안전 문구, API 계약은 유지.
  - `scripts/pg_backend.py`(신규): 기존 CRUD와 같은 `DB_*` 접속·계정/스키마 검사를 쓰는 psycopg 백엔드. 개인 스키마 `poc_chunks` upsert와 `poc_match_chunks` Top-K 검색.
  - `scripts/ingest.py`, `api/index.py`: `RAG_DB_BACKEND=postgres`일 때만 위 백엔드로 분기. 기본값은 기존 동작 그대로.
  - `tests/test_pg_backend.py`(신규): 가짜 연결로 upsert·커밋·검색 결과 형태·top_k 상한 검증.
  - `PORTFOLIO.md`: 이 문서.
- 데이터셋 버전 / 모델 / 임베딩 / Top-K:
  - 데이터셋: fixture-v1(5문항, 연습용) + 승인 PDF 1개(KOSHA 안전대 ABC OPS 웹용, 3페이지, 3청크)를 실제 적재. 인쇄용 PDF는 동일 자료의 다른 배포본이라 적재하지 않음.
  - 모델·임베딩: LIVE 채팅 모델 `gpt-6-luna`, 임베딩 `text-embedding-3-small`(1536차원), Top-K 4(fixture는 3).
  - 청크 설정: 크기 1000 / 간격 800 / 겹침 200.
- 실제 측정한 지표와 한계:
  - PDF dry-run: pypdf FAIL(한글 매핑 깨짐) → pypdfium2 PASS, 3청크, 종료 코드 0, 임베딩 호출 0, DB 쓰기 0. 레이아웃 메모: 장식용 첫 글자 분리(DROP_CAP_SPLIT) 3건.
  - Fixture 평가: 5/5, 단위 테스트 7/7, 모델 API 호출 0. 이 점수는 작은 연습용 데이터의 값이며 실제 RAG 성능이 아니다.
  - 실제 적재: 3청크, 임베딩 호출 1회, DB 쓰기 1회. DB에서 행 3개·페이지 1~3·벡터 차원 1536 확인.
  - LIVE 질의(임시 3문항, 원문 3페이지와 직접 대조): 관련 질문 정답·근거 충실(점검 항목 일치, 일부 누락 1회 있었음), 복합 질문 정답·근거 충실("가능한 2m 이내" 단서 보존), 무관 질문(날씨) 적절히 보류. 검색 유사도는 관련 0.44~0.55, 무관 0.03~0.08(정답 확률 아님). 지연 약 7.7~10.4초, 입력 토큰 질문당 약 1,380.
  - 한계: 청크가 3개뿐이라 Top-4가 항상 전체를 반환하므로 Hit@4 등 검색 지표는 의미가 없어 NOT_RUN. 문서가 1개라 여러 문서를 합치는 능력은 미검증. 보류 답변이 쓰지 않은 청크 3개를 모두 인용함(경미한 근거 충실도 흠). 이는 튜터 개발셋 30문항이 아닌 임시 3문항의 부분 기준선이다.
  - 튜터 복합 질문 1건(고정장치·연결장치 지탱 무게 + 죔줄 연결 위치, 원문 1·2페이지 필요): 검색 p2 0.667 / p1 0.605 / p3 0.513으로 필요한 두 페이지가 모두 상위에 포함됨. 답변의 2.2톤(고정장치·연결장치), 고정장치는 D링보다 높은 곳 설치, 죔줄은 등 부위 D링, 측면 D링은 자세 유지, 어깨 D링은 상승·하강 전용을 원문과 대조해 모두 일치. 누락: 충격흡수 죔줄의 추락거리 증가 주의, 어깨 D링의 앵커 높이 조건 단서. 마지막 안내 문장은 유사도가 낮은 p3 청크를 인용함. 지연 10.2초, 토큰 1,412 입력 + 500 출력.
  - LangSmith 추적(APAC 리전, 프로젝트 `ax2_vof5`): LangGraph 10.19s = route 0.00s + retrieve 5.19s + prevention 4.86s(ChatOpenAI `gpt-6-luna` 4.70s, 1.912K 토큰). 토큰 합계가 API 응답의 usage(1,412+500)와 일치. 관찰: 청크 3개뿐인 환경에서도 retrieve가 전체의 약 51%를 차지함. 임베딩 호출과 DB 접속·질의 중 어느 쪽이 병목인지는 아직 분리하지 못함. 실행 후 서버는 MOCK·추적 OFF로 복원.
  - 개발셋 30문항 전체 평가: NOT_RUN(HOLD).
- 테스트/빌드 결과:
  - MOCK API: health 200, 빈 질문 422, 미승인 live=true 403.
  - `npm run build` 성공.
  - `pytest` 355 passed (기존 350 + 개인 스키마 백엔드 테스트 5, 임시 폴더를 저장소 밖으로 지정).
- Preview URL (공개 가능할 때):
  - 커밋 `8901528`(day1-ui)의 Vercel Preview가 Ready. `/api/health`는 `status=ok, mode=instructor-poc`, MOCK 질문("안전대 예방")은 HTTP 200·`mode=MOCK`·`route=prevention`·답변 보류·`sources=[]`·"표시할 검색 후보가 없습니다." 표시·임베딩/LLM 호출 0. Production(main)은 변경 없음. URL은 비공개(튜터 확인 후 기입).
- 다음 Chapter에서 개선할 점:
  - 튜터 개발셋으로 Hit@K·근거 일치 측정, 문서를 더 적재해 검색 지표 의미 확보, retrieve 지연(임베딩 vs DB) 병목 분리, 답변에서 주의사항·단서 누락 줄이기, 보류 답변에서 미사용 근거 인용 제거, 장식 글자 분리(DROP_CAP_SPLIT) 대응.
