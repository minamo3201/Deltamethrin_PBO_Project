# 공개 데이터베이스 활용 안내

이 문서는 수집 계획을 정의한다. 여기에 실제 쿼리 결과나 프로젝트 분석 결과는 포함하지 않는다. 각 검색 시점의 데이터베이스 버전/접근일과 원본 식별자를 기록한다.

| 데이터베이스 | 활용 목적 | 수집할 데이터 |
|---|---|---|
| **PubChem** | 화합물 정체성 확인 및 공개 생물활성/문헌 링크 탐색 | CID/SID, 이름·동의어, CAS RN, 구조(SMILES, InChI, InChIKey), 분자식·분자량, 제공자/출처, bioassay 식별자와 결과, 연결된 문헌 및 접근일 |
| **CTD (Comparative Toxicogenomics Database)** | 화학물질-유전자/단백질, 질병, 노출 및 문헌 연계 탐색 | CTD chemical ID, gene ID(종 포함), 상호작용/직접 근거 유형, 질병/표현형 ID, curated inference, PMID/DOI, 출처 문장·인용 맥락 |
| **EPA CompTox Chemicals Dashboard / ToxCast** | DSSTox 화학물질 식별 및 고속 in vitro assay 농도-반응 결과 확인 | DTXSID, 화학물질 매핑/동의어, assay 이름·AID/endpoint·생물학적 표적, assay 설명/세포·종, 활성 여부, 농도-반응 지표(예: AC50, efficacy), 농도 단위, QC/모델 상태, 자료 버전·다운로드 날짜 |
| **ChEMBL** | 생물활성 실험과 표적별 약리 자료 탐색 | CHEMBL compound/target/assay/document ID, 표준화된 구조, 표적명·종, assay 유형·설명, 표준 및 원래 측정값(예: IC50, Ki, EC50), 관계 연산자, 단위, pChEMBL(제공 시), PMID/DOI |
| **UniProt** | VGSC 및 CYP 단백질의 정체성·종·기능 주석 확인 | UniProt accession, 단백질명/유전자명, 종 및 taxon ID, 서열 버전, 기능/촉매활성, 아형·동의어, 교차참조, 주석 근거와 인용 |
| **Reactome** | 표적/효소의 생물학적 경로 맥락 확인 | Reactome stable ID, 경로명, 종, 참여 단백질/유전자 ID, 반응·경로 계층, 데이터베이스 버전, 참조 문헌 및 cross-reference |
| **PubMed** | 동료심사 문헌 및 실험 설계·결과의 원문 근거 검색 | PMID, 제목, 저자, 저널, 출판일, 초록, DOI, 종/모델, 처리 조건, 단독·병용군, endpoint, 수치·단위, 통계/상호작용 분석, 한계 및 원문 확인 상태 |

## 검색 및 기록 원칙

- 두 물질의 이름, 동의어, CAS RN 및 데이터베이스 ID를 조합해 검색하고, 화합물 ID는 구조와 교차참조로 확인한다.
- DB가 제공하는 수치와 문헌 원문의 수치를 구분한다. 데이터베이스에서 원문을 확인하지 못한 경우 이를 표시한다.
- assay 결과는 endpoint, 모델, 종, 농도, 시간, 측정 단위와 QC 상태를 함께 보존한다.
- 모델 예측, 큐레이션된 연계, 직접 실험 결과를 별도 증거 유형으로 저장한다.
- 결측값은 추정하지 않고 `NR`(미보고), `NA`(해당 없음), `Not found`(검색했으나 확인되지 않음) 등으로 구분한다.
- 인용 시 DOI가 있으면 DOI를 우선 기록하고, 없으면 PMID 또는 안정적인 원문 URL을 기록한다.
