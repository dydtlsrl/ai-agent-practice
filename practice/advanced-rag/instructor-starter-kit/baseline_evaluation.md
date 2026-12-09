# Day 1 학생용 기준선 평가 기록

MOCK은 API 계약과 안전한 보류를 확인하는 실습이다. Fixture는 합성 데이터 기반 규칙 검색 실습이며 실제 RAG 정확도를 의미하지 않는다. LIVE는 별도 승인 전 HOLD로 기록한다.

| 메타데이터 | 기록 |
|---|---|
| 코드 SHA / 실행 일시 / 환경 | cff6164 (이후 305fc4a는 PORTFOLIO.md만 변경, 코드 동일) / 2026-12-09 KST / Windows PowerShell, Python 3.12 venv, 로컬 127.0.0.1:8001 |
| 평가셋 버전 / 해시 | 강사 개발셋 30문항: 미제공이라 NOT_RUN. Fixture fixture-v1 5문항(해시 기록 NOT_RUN) |
| 모드 / 모델 / 데이터 버전 / Top-K | MOCK, LIVE(gpt-6-luna) / text-embedding-3-small(1536) / D18 안전대 웹용 PDF(sha256 d0b34baa035331385acc5dd6929ce5e0ec5a227505ade3c69f2a37f84b6bd83b, 공통 매니페스트 D18과 앞 40자 일치, verify_corpus 미실행) / Top-K 4(Fixture 3) |
| 외부 호출 및 비용 승인 | LIVE는 로컬에서만 실행하고 LIVE_MAX_REQUESTS=10, CHAT_MAX_TOKENS=800으로 제한. 실제 지출 금액은 NOT_RUN. 공개 Preview는 MOCK 유지 |

## MOCK 변경 전후 비교

변경 전 결과는 기록이 없어 NOT_RUN이다. 아래 변경 후 값은 2026-12-09 17:05 KST에 MOCK 서버에서 실제 실행한 결과다.

| ID | 입력 | 변경 전 실제 결과 | 변경 후 실제 결과 | HTTP / route / sources | 판정 |
|---|---|---|---|---|---|
| M01 | 법령 | NOT_RUN | MOCK, 답변 보류 | 200 / regulation / 0 | PASS (변경 후만 측정) |
| M02 | 예방 | NOT_RUN | MOCK, 답변 보류 | 200 / prevention / 0 | PASS (변경 후만 측정) |
| M03 | 빈 질문 (터미널) | NOT_RUN | 요청 거부 | 422 / - / - | PASS (변경 후만 측정) |
| M04 | 승인 없는 LIVE 요청 | NOT_RUN | 승인 거부, 비용 0 | 403 / - / - | PASS (변경 후만 측정) |

## Fixture 평가

문항별 상세 기록은 남아 있지 않아 NOT_RUN으로 둔다. 합계는 Fixture 평가 5/5, 단위 테스트 7/7, 모델 API 호출 0이다. 작은 연습용 데이터의 값이며 실제 RAG 성능이 아니다.

| ID | 실제 답변 / 근거 | Hit@K | 근거 커버리지 | 답변 정확도 | 보류 적절성 | 판정 |
|---|---|---|---|---|---|---|
| Q01 | | | | | | NOT_RUN |
| Q02 | | | | | | NOT_RUN |
| Q03 | | | | | | NOT_RUN |
| Q04 | | | | | | NOT_RUN |
| Q05 | | | | | | NOT_RUN |

Hit@K는 답변 가능한 질문 중 정답 근거가 하나 이상 검색된 비율이다. 근거 커버리지는 확보한 필수 근거 수 / 전체 필수 근거 수다. 답변 정확도는 사전 기준을 충족한 답변 비율이다. 실제 측정하지 않은 지표는 NOT_RUN으로 기록한다. MOCK/FIXTURE/LIVE 결과를 섞지 않는다. 토큰, 비밀키, 실제 문서 본문은 제출하지 않는다.

## LIVE 실제 문서 기준선 (Fixture와 별도)

| 실행 조건 | 실제 기록 |
|---|---|
| 코드 SHA / 데이터 목록 버전·해시 / 개발셋 버전·해시 | cff6164 / D18 sha256 d0b34baa…6bd83b (source 파일명 안전대_웹용.pdf = 매니페스트 D18) / 개발셋 NOT_RUN |
| 모델 / 임베딩 / Top-K | gpt-6-luna / text-embedding-3-small / 4 |
| 실제 적재 문서·청크 수 / 실행 일시 | 1문서(D18), 3청크(페이지 1~3), 청킹 1000/800(겹침 200), 임베딩 호출 1회·DB 쓰기 1회, DB에서 행 3개·벡터 1536차원 확인 / 적재 일시 NOT_RUN(기록 없음), 튜터 복합 질문 실행 2026-12-09 16:40경 KST |
| 예산 / 요청 상한 / 실제 요청 및 실패 횟수 | 예산 금액 NOT_RUN / LIVE_MAX_REQUESTS=10 / 기록된 질문 4건(임시 3 + 튜터 복합 1) 모두 HTTP 200, 실패 기록 없음 |
| LangSmith 프로젝트·Trace ID (비공개 증거) | 프로젝트 ax2_vof5 (APAC 리전). Trace ID는 비공개 증거라 본 문서에 적지 않고 LangSmith 화면으로 보관. 자동 Trace 확인: LangGraph 10.19s = route 0.00s + retrieve 5.19s + prevention 4.86s(ChatOpenAI gpt-6-luna 4.70s, 1.912K 토큰), 토큰 합계가 응답 usage(1,412+500)와 일치 |
| 계획 문항 수 / 실행 수 / 미실행 수 | 개발셋 계획 30 / DEV 문항 실행 0 / 미실행 30. 아래 TEMP·TUTOR 행은 개발셋이 아닌 임시·강사 예시 질문이며 개발셋 성능으로 보고하지 않는다 |

| 질문 ID | 기대 근거 문서·페이지 | 검색 후보 문서·페이지 | Hit@4 | 근거 커버리지 | 답변 정확도 | 근거 충실도 | 보류 적절성 | 지연·호출·비용 | 판정 |
|---|---|---|---|---|---|---|---|---|---|
| DEV-... (강사 개발셋 30문항) | 미제공 | 미제공 | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN |
| TUTOR-C01 (강사 예시 복합 질문: 고정장치·연결장치 지탱 무게 + 죔줄 연결 위치) | D18 p1, p2 (강사 제시) | D18 p2 0.667, p1 0.605, p3 0.513 | NOT_RUN (청크 3개뿐이라 Top-4가 전체를 반환, 지표 의미 없음). 필수 페이지 p1·p2는 모두 후보에 포함 | 2/2 | 핵심 질문 3/3 일치(고정장치 약 2.2톤, 연결장치 약 2.2톤, 죔줄은 등 부위 D링) | 답변 주장 6/6이 원문과 일치(고정장치는 D링보다 높은 곳 설치, 측면 D링 자세 유지, 어깨 D링 상승·하강 전용 포함). 누락: 충격흡수 죔줄의 추락거리 증가 주의, 어깨 D링의 앵커 높이 조건 단서. 마지막 안내 문장은 유사도가 낮은 p3 청크를 인용 | 답변 가능 질문에 답함(적절) | 10.2초, 임베딩 1회·LLM 1회, 토큰 1,412/500, 비용 NOT_RUN | PASS (부분 기준선) |
| TEMP-REL (임시 관련 질문) | D18 p3 (원문 직접 대조) | p3 / p1 / p2 | NOT_RUN (위와 같은 이유) | NOT_RUN | 정답, 점검 항목 일치 | 근거 충실. 일부 누락 1회 | 해당 없음 | 3문항 합산 지연 7.7~10.4초, 질문당 입력 토큰 약 1,380, 비용 NOT_RUN | PASS (부분 기준선) |
| TEMP-CMP (임시 복합 질문) | D18 (원문 직접 대조) | NOT_RUN(문항별 검색 후보 기록 없음) | NOT_RUN | NOT_RUN | 정답 | 근거 충실("가능한 2m 이내" 단서 보존) | 해당 없음 | 위 합산 범위 | PASS (부분 기준선) |
| TEMP-IRR (임시 무관 질문: 날씨) | 해당 없음(답변 불가) | 유사도 0.03~0.08(정답 확률 아님) | 해당 없음 | 해당 없음 | 해당 없음 | 보류 답변이 쓰지 않은 청크 3개를 모두 인용(경미한 흠) | 적절히 보류 | 위 합산 범위 | PASS (부분 기준선) |

실제 질문별 행을 추가한다. 검색 후보는 실제 인용과 구분한다. 근거 충실도는 답변의 주장과 원문 대조 결과를 기록한다. 분자·분모와 미실행 수를 기록하고 일부 실행을 전체 30문항 성능으로 보고하지 않는다. 비용/토큰이 미측정이면 NOT_RUN이다. 공통 데이터 준비는 [corpus_readiness.md](corpus_readiness.md)를 따른다. 최종 평가셋 정답은 강사 보관이다.

## 학생 개발·배포 증거

| 항목 | 증거 | 상태 |
|---|---|---|
| 검색 후보 UI 직접 구현 / 기존 계약 보존 | src.jsx에 "검색 후보 근거" 구역 추가, 기존 JSON 출력·상태 줄·안전 문구 유지. 계약 200/422/403은 2026-12-09 재확인(위 M01~M04) | PASS |
| PORTFOLIO.md / 개인 PR / 커밋 SHA | PORTFOLIO.md 작성, 개인 포크 PR #1(base: 내 포크 main, 열림, 미병합), 커밋 bd3f7c1 → 8901528 → cff6164 → 305fc4a | PASS |
| pytest / npm build | pytest 355 passed, npm run build 성공 | PASS |
| Vercel Preview Ready / SHA / health / MOCK | 커밋 8901528 Preview Ready, /api/health status=ok mode=instructor-poc, MOCK 질문 200·route=prevention·sources=[]. URL은 비공개. 이후 커밋(cff6164, 305fc4a)의 Preview는 미확인 | PASS (8901528 기준) |
| LIVE UI / 실제 LangSmith 자동 Trace | LangSmith 자동 Trace는 확인(위 LIVE 표). LIVE 질의는 PowerShell API 호출로만 실행했고 브라우저 UI에서의 LIVE 실행은 NOT_RUN | PARTIAL |

공개 포트폴리오에는 비밀값이나 보호된 Trace URL, 실제 민감 문서 내용 대신 공개 가능한 요약만 기록한다.
