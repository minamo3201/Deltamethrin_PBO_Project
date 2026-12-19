# Model report-generation comparison and preserved MiMo result (2026-12-04)

## Preserved successful run

The MiMo Flash run folder from the model-test copy was copied byte-for-byte into `report/generated_mimo_20261204/`. The source Markdown, DOCX, PDF, and QA JSON are all retained. SHA-256 values:

| File | SHA-256 |
|---|---|
| `ao402_report_source.md` | `0694c2f8d3f5b167ce2456451059acebcdfca998728500c710adb00130c8d487` |
| `ao402_comparative_evidence_report.docx` | `b55cc8337b9e8e339fa03ab1da3cacf79f5e1afafab0c590a1dab040e423855b` |
| `ao402_comparative_evidence_report.pdf` | `d7751b5c7215efee0f63c16190df80eabe0b292bf1d431f799abebf4c5e89943` |
| `ao402_report_qa.json` | `96d488bc9d745d29c5e0b6fbb1f8683e8a28fda59623c95cdfc4723449a07052` |

The preserved QA JSON reports `PASS`, 14 pages, and no errors. Both DOCX and PDF were present and non-empty. The source SHA matches the source snapshot inside the generated run folder.

## Session records

OpenCode 1.19.6 sessions reviewed:

- MiMo Flash: `ses_dbedad103ffeP6bIzyF8PJWYeT`, model `mimo-v2.6-flash-free`, provider `opencode`, workspace `Deltamethrin_PBO_Project_Report_Model_Test`.
- Solar Pro 4: `ses_dbf8db9b2ffeBgjnFRmIufJZwN`, model `solar-pro4`, provider `upstage`, workspace `Deltamethrin_PBO_Project`.

Both sessions began with a short report-writing request. The MiMo transcript also contains a user-level "Continue if you have next steps" message; Solar received a second explicit instruction to stop partial Edit calls and save the complete source with Write. Therefore these records do not demonstrate completion from one prompt with no follow-up.

## Observed tool use and failures

| Measure | MiMo Flash | Solar Pro 4 |
|---|---:|---:|
| Read | 16 | 63 |
| Bash | 22 | 54 |
| Edit | 7 | 74 |
| Write | 1 successful | 7 successful, 1 schema error |
| Invalid tool calls | 1 | 22 |
| Production build calls | 2 (1 FAIL, 1 PASS) | 30 (all FAIL) |
| Input tokens | 269,736 | 1,669,347 |
| Output tokens | 67,581 | 136,209 |
| Cache-read tokens | 2,669,440 | 64,198,400 |
| Session cost recorded by OpenCode | 0.0 | 4.5161589 |

MiMo had one Write-argument JSON parse failure, then saved the complete manuscript and made seven successful focused edits. Its first build failed the placeholder-text QA check; after a targeted correction, the second build passed. No Edit errors or API request-limit log entries were found for this session. A test run before the manuscript existed failed because the submission manifest expects `report/ao402_report_source.md`; tests passed after the manuscript was saved.

Solar had 20 Edit errors: 12 old-string misses, 7 no-op edits, and 1 ambiguous match. It had one Write schema error because `filePath` was missing. All 22 invalid tool calls were Bash JSON-argument parse failures, mainly malformed multiline/quoted commands that failed before Bash execution. Two Read calls also errored, including an attempt to read a directory and a nonexistent root-level evidence-log path.

OpenCode logs contain 93 Upstage `AI_APICallError` entries stating that the API request limit had been reached for the Solar session. These were provider stream errors, separate from Bash build failures. They appeared during the repeated report-repair session. No such event was logged for MiMo.

## Skill order and validator-version distinction

MiMo read `solar_pro4_report_guidance.md`, then the controlling `skill/evidence-report/SKILL.md`, followed by supporting Skill files and generated evidence. It generated the evidence brief before reviewing it.

Solar first opened the `skill/` directory and several supporting documents, read the main SKILL afterward, and requested a nonexistent root-level evidence-handling path. It read the brief before regenerating it, then read the regenerated brief again.

Solar's recorded build diagnostics include the pre-fix PMID-in-reference and literal-`unverified` failures. Those were validator false positives subsequently fixed by recognizing PMID values in PubMed link URLs and accepting equivalent AO402 limitation wording. MiMo used the corrected validator in its test copy. Current source and test-copy hashes match for the report builder, QA, brief generator, regression tests, main Skill, generated evidence brief, and submission manifest. The updated checks still require the exact audit path, four reproduction paths, and EPA MRID 49916405 age evidence in the conclusion; these are substantive manuscript requirements, not relaxed checks.

Solar's 30 build failures also included genuine draft issues such as missing figures, figure order/numbering, missing outcome-table PMID, and internal-path references. After the validator correction, its saved draft still failed only on the exact Unstructured audit path, four current script paths, and EPA age evidence in the conclusion. No Solar QA PASS was recorded in the reviewed session.

The successful MiMo run shows that the current repository pipeline can produce the required artifacts with the corrected validator. It does not establish that Solar has been independently re-tested against that corrected version. Provider quota exhaustion, old-validator false positives, authoring defects, and repeated Solar tool-call failures are separate causes and should not be conflated.

A post-session filesystem comparison found the root OpenCode config and the project MCP/disabled-plugin source files match between workspaces. The current test copy has `node_modules` and a different `.opencode/package-lock.json`; the available logs do not establish when that difference appeared or that it affected report generation. The checked-in report builder, QA, Skill, evidence brief, tests, and manifest matched by SHA-256.

## Preservation scope

The MiMo artifacts and this session record were added without editing the report source in the original workspace, Skill, research CSVs, analysis outputs, figures, build/QA scripts, or QA thresholds. No report was regenerated in this step; no commit or push was performed.

## Solar Pro 4 independent authorship and build reproduction (2026-12-05 and 2026-12-07)

The two Solar sessions are distinct: the December 5 session authored a report from an empty canonical-source location in the test copy; the December 7 session rebuilt that saved source without editing it. The local test-copy prefix is normalized below as `<TEST_COPY>` to avoid recording a machine-specific user path. Prompt wording and session IDs were read from the OpenCode session database.

| Run | Model and session | User prompt (local path normalized) | Additional user messages | Recorded work and outcome |
|---|---|---|---|---|
| Independent authoring, 2026-12-05 22:57–23:01 KST | Solar Pro 4 (`upstage/solar-pro4`), `ses_db980e411ffepurmcJFRu6PMQ2` | `<TEST_COPY>\skill 이폴더 지침대로 최종보고서 작성해줘 제발..` | None after the single initial request | Initial `**/*.md` search did not find `ao402_report_source.md`; no read of that manuscript preceded the first save. OpenCode `write` created the 40,903-character canonical Markdown at 22:58:22, followed by five focused caption edits. The 37 pipeline/evidence-brief tests passed. The first build preflight failed on figure-caption requirements; Solar updated captions and the subsequent official build/QA passed with 18 pages, 6 tables, 6 figures, and zero QA errors. |
| Existing-source build reproduction, 2026-12-07 13:35–13:39 KST | Solar Pro 4 (`upstage/solar-pro4`), `ses_db136da16ffeNauT1TCw1tptP1` | `<TEST_COPY>\skill 최종보고서 작성해줘` | None after the single initial request | The session ran evidence-brief preparation, the 37 tests, and the official `report/scripts/build_report.py` command. It made no `write` or `edit` calls. QA passed at 18 pages with 6 tables, 6 figures, and zero errors. This verifies a one-prompt build from the already-authored December 5 source, not a second independent manuscript-authoring run. |

The December 5 and December 7 QA records both report source SHA-256 `25a9d7b104ac3f6d7f5a2b66a09a8ea927c82391027809469fa50af2786166ca`; each DOCX identifier and PDF subject contains the same source hash. Both runs report 18 pages and `status: PASS`. The DOCX/PDF binaries differ between runs, while the Markdown and QA JSON are byte-identical; QA reports DOCX/PDF text similarity of 0.9743 for the December 7 run.

| Run | File | Bytes | SHA-256 |
|---|---|---:|---|
| Both | `ao402_report_source.md` | 42,390 | `25a9d7b104ac3f6d7f5a2b66a09a8ea927c82391027809469fa50af2786166ca` |
| Dec 5 | `ao402_comparative_evidence_report.docx` | 2,037,613 | `552adfd8932620420e2ff5fabf324af8edb7190caff2ede5d527f3c0e453fb94` |
| Dec 5 | `ao402_comparative_evidence_report.pdf` | 2,303,730 | `a78c05581a889a0dd9c04816625110c712ce1d7dd87385a7cbf59812a26d74cb` |
| Both | `ao402_report_qa.json` | 17,141 | `bb229c6fc5520ea0022892b64fbbbffb795ee06a089f26fa4c5c703456765443` |
| Dec 7 | `ao402_comparative_evidence_report.docx` | 2,037,613 | `185e878502efc6d570dfab2c34b7e0020bcbf4480000f841af9ed70f15b75de0` |
| Dec 7 | `ao402_comparative_evidence_report.pdf` | 2,303,730 | `12a32324124b614b63134eb2d7459f171eb6fb3db341f90d52aa1d2e6b49dc06` |

The December 7 files were independently re-hashed before transfer to the original project. The four deliverables total 4,400,874 bytes (about 4.20 MiB). A credential and local-user-path scan found no matches in the report text or document metadata; the report metadata identifies Solar Pro 4 and the source hash. The prompt path prefix above is intentionally normalized for portability.

## Model limits, reasoning variants, and pending retest (2026-12-18)

The installed OpenCode CLI is version 1.19.6. A catalog-only check with `opencode.cmd models upstage --verbose` (no inference request) reported these limits and variants:

| Model | OpenCode ID | Context | Maximum output | Catalog variants |
|---|---|---:|---:|---|
| Solar Pro 4 | `upstage/solar-pro4` | 524,288 tokens | 131,072 tokens | `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` |
| Solar Mini 4.5 | `upstage/solar-mini-4-5` | 524,288 tokens | 131,072 tokens | `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` |

The official Upstage catalog/reasoning documentation reports the same 512K context and 128K maximum output. The context covers the request and generated tokens together; reasoning tokens count toward the output budget. `max` maps to `reasoningEffort: max`; it is not the output-token maximum and does not establish an account's API request quota. OpenCode 1.19.6's `run --help` exposes `--model`, `--variant`, `--agent`, `--session`, and `--dir`; selecting `--variant max` is technically supported without putting it in the report prompt.

Read-only OpenCode session metadata was checked for the successful December 5 authoring session (`ses_db980e411ffepurmcJFRu6PMQ2`), the successful December 7 build reproduction (`ses_db136da16ffeNauT1TCw1tptP1`), and the December 14 Solar Mini 4.5 partial-edit (`ses_d8c649d89ffeel5IIj2D1BHvDq`), Solar Pro 4 partial-edit (`ses_d8bd64e28ffeUbZlFBmcyVR0VQ`), and Solar Pro 4 new-report attempt (`ses_d8ba7beb0ffeeeRyrjRprGhSYY`). Each stores the model ID but no reasoning variant/effort field; `tokens_reasoning` is zero in each session summary. The request payload needed to prove which reasoning parameter was sent is not retained, so historical reasoning settings are **unknown/unrecorded**, not confirmed as `none` or `max`.

The next authorized report attempt is planned for the existing December 14 source in the independent test copy, in targeted-revision mode, using Solar Pro 4 with `--variant max`. This is a test condition only; it has not been called or validated. The existing December 7 source and QA-PASS artifacts remain the last verified report. No model API request was made for this settings audit; user approval is pending before the continuation run.

Official references checked: [Upstage Solar Pro 4 model history](https://console.upstage.ai/docs/models/history), [Upstage Solar Mini 4.5 model page](https://console.upstage.ai/docs/models/solar-mini-4-5), [Upstage reasoning guide](https://console.upstage.ai/docs/capabilities/generate/reasoning), and [OpenCode model variants](https://opencode.ai/docs/models).

## Independent new-report attempt and preflight failure (2026-12-14)

Solar Pro 4 (`upstage/solar-pro4`, OpenCode session `ses_d8ba7beb0ffeeeRyrjRprGhSYY`) began a fresh report in the independent test copy after one initial request: `<TEST_COPY>\skill 이 폴더의 지침에 따라 최종보고서 작성해줘 제발`. No additional user message appears in the session. The saved Markdown is 46,742 bytes with SHA-256 `d5fc2ebf2b60a22419a879c3cfc8cc699683f7179068425b7e1e1b85797f25a9`. Session tool counts were 19 Edit, 3 Write, and 20 Bash calls. The user reported that the session stopped at the Solar API request limit; the stored terminal event is `MessageAbortedError` and does not retain the provider's exact limit text.

The official builder was invoked three times. All attempts stopped in `source_preflight` before rendering. The final saved source had no generated output directory, DOCX, PDF, or QA JSON. Its preflight failures were mismatched/missing real figure captions, nonsequential figure-caption numbers `[2, 3, 4, 5, 6, 4]`, and required caption terms assigned to the wrong figure. The three required comparison-table schemas, numbered-reference consistency, repository paths, and the checked latest-evidence coverage passed. A substantive gap not detected by preflight remains: PMID 37019170 appears in the CTD table/body but has no corresponding numbered References entry.

The caption failure was a Markdown-layout mismatch, not a missing image file. The December 7 successful source puts each image Markdown line first, then a separate numbered `Figure N.` caption paragraph immediately after it. The parser associates that following paragraph with the image. The December 14 draft used alt text as the Figure 1 caption, placed several real caption paragraphs before images, and repeated the shared-evidence-matrix and outcome-map images. The parser does not promote alt text or a preceding paragraph to an image caption; it consequently shifted captions to neighboring images and treated two image blocks as uncaptained. The correct pattern is:

```markdown
![Descriptive alt text](experiment/figures/example.png)

Figure 1. Concise, source-linked caption that describes this image.

Interpretation of the figure belongs in the surrounding report prose.
```

Use one image/caption pair per figure, keep figure numbers sequential in document order, and do not repeat a figure merely to restate its interpretation. The December 7 Markdown, DOCX, PDF, and QA JSON remain the preserved successful artifacts; the December 14 source remains a separate incomplete test-copy draft. No research data or analysis results were changed for this record.

## Solar Pro 4 targeted continuation attempt (2026-12-18, reasoning max)

Solar Pro 4 (`upstage/solar-pro4`, variant `max`; OpenCode 1.19.6 session `ses_d76ddc2d7ffeY7zNYwVfMGBlSo`) attempted the requested targeted continuation in the 2026-12-14 independent test copy. OpenCode's session record reports 527,419 input tokens, 14,081 output tokens, 11,357 reasoning tokens, and `cost=0.5695065` (the record does not specify a currency). No provider request-limit event was recorded in this run.

The attempt did not complete. Repeated tool-side issues included PowerShell rejecting Bash-style `&&`, Python's default CP949 file decoding/output failing on UTF-8 manuscript text, and repeated console-encoding errors. To prevent further retries of the same failure, the session was stopped. It modified the test-copy Markdown from the pre-run SHA-256 `d5fc2ebf2b60a22419a879c3cfc8cc699683f7179068425b7e1e1b85797f25a9` to `dd0a74d8fedd2a31eca98f858696404250849782566abb5c68b309194083c16d`; no report artifacts were produced.

The official command `py -3.12 report/scripts/build_report.py --source report/ao402_report_source.md --out-dir report/generated_solar_20261218_pro4_max_interrupted` stopped at `source_preflight` with these errors: mixture figure caption missing `unverified` and mouse/mice terms; rat-age figure caption missing rat/MRID 49916405/SD/CYP/CES terms; figure numbers `[2, 3, 4, 5, 6, 4]`; missing captions for the rat-age and repeated outcome-map image blocks; and latest-evidence coverage missing the mouse co-exposure observation in body text and species-difference evidence in the conclusion. The draft also has eight numbered main sections and duplicate matrix/outcome-map image blocks. No DOCX, PDF, or QA JSON exists for this run.

The original project's 2026-12-07 report remains unchanged and QA PASS at 18 pages. The incomplete test-copy revision was not copied into the original. The exact pre-run draft was reconstructed from the archived OpenCode write/edit transcript and preserved alongside the interrupted version at `C:/Users/minal/Downloads/Deltamethrin_PBO_Archive/test-copy-backups/Deltamethrin_PBO_20261214_Draft_PreSolarRun_20261218/`; the recovered pre-run file hash matches the recorded SHA-256. A further Solar model call would be a new usage run and requires separate approval if it adds cost.


## Solar Pro 4 targeted-continuation retry stopped on tool-shell error (2026-12-18)

A second fresh OpenCode 1.19.6 session used upstage/solar-pro4, variant max, session ses_d76c52785ffeo6zjfb1Bcg6Qwm. The session record reports cost=0.0923937 (currency not specified), 167,947 input tokens, 1,699 output tokens, and 5,085 reasoning tokens. No report-source Write/Edit occurred and no report build or QA artifact was produced in this session.

Before this call, a local PowerShell probe passed using semicolon-separated commands; Python 3.12 inherited PYTHONUTF8=1 and PYTHONIOENCODING=utf-8, read the manuscript with explicit UTF-8, and passed a Unicode write/read round trip. OpenCode itself was version 1.19.6. However, the OpenCode tool command context still behaved as Windows PowerShell 5.1, and Solar issued Bash-style && commands twice. Both produced the same PowerShell parser error. Solar also attempted python -3.12 (invalid option for the python launcher), then used py to run a temporary preflight checker. The repeated && failure triggered the user-directed stop condition; no additional Solar calls were made.

The test-copy manuscript remains at SHA-256 dd0a74d8fedd2a31eca98f858696404250849782566abb5c68b309194083c16d. The pre-run and interrupted first-run copies are preserved in the dated external backup folder recorded above. Solar created check_preflight.py in the test-copy project root during this retry; it remains there, was not added to the submission manifest, and was not deleted. The original project and the 2026-12-07 PASS report were not modified by either Solar session.

Decision: stop further Solar calls in this task. The December 7 report remains the only verified report candidate; its checklist coverage and limitations are assessed in the task completion record. A fresh GitHub-clone reproduction remains untested.


## GitHub-clone regression correction (2026-12-19)

A clean GitHub clone exposed one real regression-test failure: the README's minimal Korean prompt had been stored as mojibake, so the existing test correctly failed its exact-string assertion (36 other tests passed). The README prompt was repaired to the exact Skill entry prompt; no test, QA rule, or scientific requirement was weakened. The report source and analysis data were unchanged. A pre-edit README backup is preserved outside the repository at C:/Users/minal/Downloads/Deltamethrin_PBO_Archive/project-backups/Deltamethrin_PBO_Project_PrePromptTextFix_20261219/README.md.

The first README correction attempt passed literal Korean through Windows PowerShell 5.1's native-process pipeline, which replaced non-ASCII characters. This was corrected by writing the Unicode prompt from its UTF-8 percent-encoded ASCII form and verifying the exact string in Python. The focused regression test then passed. The same pipeline behavior explains why local UTF-8 environment variables alone did not protect text embedded directly in PowerShell-to-process input.
