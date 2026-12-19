# 데이터베이스 활용 및 자료 검증 안내

이 문서는 AO402 중심 연구 질문에 필요한 출처별 역할과 수집 항목을 정한다. 여기에 적힌 내용은 검색 계획이며, 실제 자료 확보 여부는 날짜가 붙은 manifest와 결과 파일에서 확인한다.

현재 자료 중 어떤 DB가 네트워크 분석 입력으로 실제 사용됐고, 어떤 자료가 보조·선별용 또는 미사용인지 확인하려면 [`database_usage_scope.md`](database_usage_scope.md)를 함께 본다. 계획상 역할만으로 실제 분석에 사용했다고 간주하지 않는다.

| 데이터베이스 | 이 연구에서의 역할 | 우선 수집·검증 항목 | 주의점 |
|---|---|---|---|
| **PubChem** | 두 화합물 식별과 bioassay 원자료 접근 | CID/SID, CAS, 구조/동의어, assay AID, substance SID, hit call, AC50/BMD 및 단위, assay 설명, 원본 URL | 서로 다른 SID·assay를 생물학적 반복으로 합치지 않는다. AC50/활성 판정을 임상 효소 억제나 AO402 결과로 해석하지 않는다. |
| **CTD** | 화학물질–유전자/단백질, 질환, pathway 및 문헌 연결 | CTD chemical ID, CAS/이름, GeneID·종·gene form, interaction/action, PMID, 직접/공동처치 문구 | 큐레이션 관계를 원문에서 측정한 endpoint와 구별한다. 서로 다른 화학물질 accession의 별칭·입체화학 차이를 확인한다. |
| **EPA CompTox / ToxCast / invitroDB** | 표적별 in-vitro assay 및 농도-반응 자료 | DTXSID, assay ID/AEID, 표적, 종·세포/생화학 모델, 농도와 시간, AC50/BMD, 효능, hit call, curve fit·QC, DB 버전 | 제공된 요약 hit와 원본 curve/QC를 구분한다. 파일이 너무 크면 물질·표적에 맞춘 공식 API나 쿼리 결과를 우선 사용하고, 대용량 원본을 무조건 받지 않는다. |
| **ChEMBL** | 약리/생물활성 assay, 표적 및 문헌 연결 | CHEMBL compound/target/assay/document ID, target organism, assay type/description, standard 및 원래 값, 단위, activity comment, duplicate/data-validity 표시, PMID/DOI | 한 compound의 전체 activity는 이질적이다. AO402와 관련된 표적·assay를 별도 선별하고, 표적 이름 없는 결과를 음성으로 해석하지 않는다. |
| **AOP-Wiki** | AO402와 AOP442/AOP489의 정식 사건 구조 검증 | AO/AOP ID, MIE·KE ID와 이름, 등록 KER ID·방향·근거, 화학물질/스트레스 요인 지정 | 등록된 KE/KER 관계만 실선으로 표시한다. event 순서·공유 노드·유사한 제목을 근거로 빠진 KER를 만들지 않는다. |
| **KEGG** | 대사·CYP·신경 신호 및 질환 pathway 맥락 | pathway ID/종, 전체 pathway gene 목록, 화학물질 cross-reference, 수집일 | pathway 구성원이라는 사실은 물질이 경로를 조절했다는 증거가 아니다. 종별 경로를 분리한다. |
| **STRING** | 관련 단백질의 association network 및 기능적 맥락 | protein ID, 종, association score, evidence channel, query/network version | STRING association은 화학물질 결합이나 직접 상호작용으로 표시하지 않는다. 근거 유형과 점수를 보존한다. |
| **STITCH** | 화학물질–단백질 연결의 보조 탐색 | 화학물질·protein ID, 종, score, evidence channel | 예측/문헌 통합 score를 실험적 결합 또는 AO402 관측으로 표현하지 않는다. |
| **UniProt** | 유전자–단백질 정체성·종·기능 확인 | accession, gene symbol, protein name, taxonomy, sequence/functional annotation, cross-reference | 단백질 존재나 기능 주석을 화합물 영향으로 해석하지 않는다. |
| **Reactome** | 단백질·유전자의 경로 소속과 pathway 관계 | stable ID, 경로명, 종, 참여 단백질/유전자, 계층, release | 경로 맥락만으로 개별 물질 효과를 주장하지 않는다. KEGG와 Reactome의 경로 이름이 유사해도 ID를 합치지 않는다. |
| **PubMed** | assay와 AO402 관련 실험 설계·결과 확인 | PMID, DOI, 종/모델, 성별·연령/발달 단계, 노출 조건, 단독/혼합군, endpoint, 값·단위, 통계, 전문 확인 여부 | 초록 정보와 전문 확인 정보를 구분한다. 인간 관찰, 동물 행동, 세포 시험은 서로 다른 근거다. |
| **ClinPGx / dbSNP** | 개인별 약물 반응·대사 차이의 제한적 보조 분석 | 유전자·rsID, allele/genotype, 약물/화학물질, phenotype, 근거 수준·검증 상태, population | 약물유전학 지식을 환경 독성물질 반응에 바로 전이하지 않는다. 직접 연구가 없으면 가설/미확인으로 표시한다. |
| **DisGeNET** | 신경질환·정신질환과 유전자 관계 보조 탐색 | disease ID, gene ID, evidence source, score, publication | 질환 연관 점수는 Deltamethrin/PBO 노출 효과나 인과가 아니다. |

## 교차 데이터베이스 연결

1. 화합물은 가능한 경우 CAS RN, 구조, PubChem CID, CTD ID, DTXSID, ChEMBL ID를 비교해 연결한다. alias만으로 정확한 화학종이나 입체화학을 단정하지 않는다.
2. 유전자/단백질은 종을 포함해 NCBI Gene ID와 UniProt accession으로 연결한다. 같은 symbol이라도 종·단백질 아형을 확인한다.
3. assay에서 KE/AOP 사건으로 연결할 때 측정 endpoint가 사건의 정의와 맞는지 평가한다. 단순히 assay 이름에 CYP, neural 또는 channel이 들어 있다는 이유로 KE를 입증한 것으로 보지 않는다.
4. pathway 연결은 gene/protein ID의 membership을 통해 재현 가능하게 만든다. 경로의 존재와 물질에 의한 경로 변화는 분리한다.
5. 논문은 PMID/DOI를 통해 원본을 식별하고, 가능하면 종·조건·endpoint를 논문에서 재확인한다.

## 수집·오류 기록

각 시도에 날짜, 출처/endpoint, 검색 ID와 조건, 성공 여부, 저장 파일, 실패 원인, 중복·불일치, 수정 방법을 기록한다. 접근 실패가 확인되면 무한 재시도하지 않고 공식 대체 API/다운로드 또는 미확인 상태를 기록한다. 과거 파일을 고칠 필요가 있더라도 원본을 덮어쓰지 않고, 정정 표와 correction log를 별도로 추가한다.

## 필수 근거 레코드 필드

가능한 범위에서 각 관계 행에 `source_database`, `source_url`, `record_id`, `retrieval_date`, `chemical_id`, `gene_id`, `protein_id`, `species/taxon`, `model`, `assay_id`, `conditions`, `endpoint`, `value`, `unit`, `PMID/DOI`, `relationship_type`, `evidence_class`, `edge_style`, `confidence_or_strength`, `contradiction_note`, `missingness_status`를 기록한다. 보고되지 않은 값을 추정하지 말고 `not_reported`, `not_applicable`, `not_found_in_query`, `not_collected`, `access_failed`를 구분한다.
