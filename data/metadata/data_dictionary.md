# 데이터 사전

모든 원자료 행은 추적 가능한 출처와 실험 맥락을 보존한다. 값이 보고되지 않았으면 임의로 채우지 말고 결측 상태를 표시한다. 권장 열 이름은 영문 snake_case이며, 아래 설명은 필수성 여부를 나타낸다.

| 필드 | 필수성 | 정의 및 형식 |
|---|---|---|
| `record_id` | 필수 | 프로젝트 내 고유 행 ID. 원본 ID와 별도로 부여한다. |
| `substance_name` | 필수 | 측정 대상 물질명(예: deltamethrin, piperonyl butoxide). |
| `substance_role` | 필수 | `test_compound`, `co_treatment`, `control`, `metabolite`, `comparator` 등 실험 내 역할. |
| `database_source` | 필수 | 자료를 수집한 DB/저장소 이름(예: PubChem, CTD, ToxCast, ChEMBL, UniProt, Reactome, PubMed, 원문 논문). |
| `database_record_id` | 필수 | 원 출처의 레코드 ID 및 ID 유형(CID, DTXSID, CHEMBL ID, PMID 등). 여러 개면 별도 열/행으로 기록한다. |
| `database_version` | 권장 | DB release/version 또는 다운로드 버전. 모르면 `NR`. |
| `access_date` | 필수 | 자료를 확인/수집한 날짜(ISO 8601, `YYYY-MM-DD`). |
| `species` | 필수 | 실험 종의 통용명과 가능하면 학명. 미보고 시 `NR`; in silico 등 해당 없음은 `NA`. |
| `taxon_id` | 권장 | NCBI Taxonomy ID 또는 출처의 종 식별자. |
| `experimental_model` | 필수 | 세포주, 일차세포, 조직, 동물 모델, 재조합 단백질/채널, 계산 모델 등 구체적 모델. |
| `biological_material` | 권장 | 세포/조직/단백질, 유래 부위, 종/계통 등 상세 정보. |
| `assay_name` | 필수 | assay 또는 실험 endpoint의 이름. 문헌에서 불명확하면 원문 표현을 기록한다. |
| `assay_id` | 권장 | 데이터베이스 assay/endpoint ID(예: AID 또는 assay accession). |
| `assay_type` | 권장 | 결합, 기능, 전기생리, 효소 억제, 세포독성, 유전자 발현, 문헌 연계 등. |
| `target_name` | 권장 | VGSC 아형, CYP 아형, 단백질/유전자 등 assay 표적. 직접 표적이 아니면 `NA`. |
| `treatment_condition` | 필수 | 처리 순서, 용매/vehicle, 노출 경로·시간 등 핵심 조건. |
| `combination_status` | 필수 | `single`, `combination`, `control`, `unclear`. 병용이면 함께 처리한 물질 기록. |
| `concentration_value` | 필수 | 시험 농도 또는 농도 범위의 숫자. 여러 농도는 각 농도별 행 권장. |
| `concentration_unit` | 필수 | 원자료 단위(예: nM, µM, mg/L, µg/kg). 원자료 단위를 보존한다. |
| `exposure_duration` | 권장 | 노출 시간과 단위(예: 24 h). |
| `measurement_endpoint` | 필수 | 측정값/반응의 의미(예: current amplitude, AC50, mortality). |
| `result_value` | 필수 | 원자료 수치 또는 정성 결과. 숫자와 텍스트 결과를 구분한다. |
| `result_unit` | 필수 | 결과 수치의 단위. 무차원 또는 단위 없음은 명시한다. |
| `relation_operator` | 권장 | 원자료 연산자(`<`, `>`, `=`, `~` 등). |
| `response_direction` | 권장 | 증가/감소/불변/활성/비활성/불확정 등 원자료가 지원하는 방향. |
| `evidence_type` | 필수 | `direct_experiment`, `database_curated`, `computational_prediction`, `review_claim`, `other` 중 하나. |
| `relationship_status` | 필수 | `observed/database_record`, `reported_literature`, `inference`, `missing/unverified` 중 하나. 기록된 DB 연계와 직접 실험은 실제 주장 수준에 맞춰 구분한다. |
| `edge_style` | 필수 | 네트워크 표시 규칙: 관측·DB 기록은 `solid`, 분석자 추론은 `dashed`, 미확인·미수집은 `no_edge`. `no_edge`는 음성 결과를 의미하지 않는다. |
| `missingness_status` | 권장 | `negative/inactive`, `not_found_in_query`, `not_collected`, `access_failed`, `not_reported`, `not_applicable` 등을 구별한다. |
| `doi` | 필수 | 논문 DOI. 존재하지 않거나 연결 문헌이 없는 경우 `NA`; DOI 대신 확인된 인용은 PMID/URL 필드에 둔다. |
| `pmid` | 권장 | PubMed ID. |
| `citation` | 필수 | 저자, 제목, 저널, 연도 또는 데이터베이스 레코드 출처를 식별할 인용. |
| `source_url` | 필수 | 해당 레코드 또는 논문으로 연결되는 안정 URL. |
| `data_location` | 권장 | 원문 표/그림/페이지/보충자료 위치 또는 DB 탭/필드. |
| `quality_control` | 권장 | 원 출처의 QC/유효성 플래그 및 제외 사유. |
| `notes` | 권장 | 해석 주의점, 매핑 불확실성, 데이터 정제 이력. |

## 데이터 입력 규칙

- 원자료 값과 정규화 값이 다르면 `result_value`/`result_unit`에 원자료를 보존하고, 별도 열에 변환값과 변환 방법을 기록한다.
- 농도는 단위와 함께 기록하며, 분자량·염/이성질체 등 환산에 필요한 가정도 남긴다.
- 종, 실험 모델, assay가 서로 다른 결과는 각각 별도 행으로 보존한다.
- `NR`, `NA`, `Not found`의 의미를 구분하고 빈 문자열에 결측 의미를 맡기지 않는다.
- 병용 자료는 각 물질의 정체성, 역할, 농도·단위 및 처리 순서를 식별할 수 있어야 한다.
- 프로젝트의 주 질문은 Deltamethrin과 PBO 각각의 AO402 관련 근거 및 공통/상이 경로 비교다. 혼합 상승작용은 필수 목표가 아니라 직접 근거가 있을 때의 보조 질문이다. 원자료 보고와 프로젝트 분석값을 분리하고, 단순 병용 효과를 상승작용으로 재명명하지 않는다.
