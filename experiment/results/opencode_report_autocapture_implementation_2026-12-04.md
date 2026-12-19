# OpenCode response auto-capture implementation (2026-12-04)

## Scope

Implemented project-local automatic capture for OpenCode 1.19.6. Solar Pro 4 remains the sole report author. The plugin receives completed assistant text, checks that the response is complete, stores the exact report text, then invokes the existing production builder and QA. No research data, analysis outputs, figures, QA rules, or report prose were changed or generated.

## Observed transport failure

A read-only metadata audit of recent OpenCode session records found two identical 32-character writer payloads and one 38,059-character full manuscript payload. The full payload call ended with `MCP error -32000: Connection closed`. The session also retained a 40,682-character assistant text response. This separates the issue into unreliable model-to-tool transfer plus one disconnected MCP call; the chat-generation content itself was present in the session. Manuscript text was not printed during the log audit.

## Implementation

- `.opencode/plugins/ao402_report_autocapture.js` loads the project hook.
- `.opencode/plugins/ao402_report_autocapture_core.mjs` gates on the exact short prompt and Solar Pro 4 model ID; collects `experimental.text.complete` text by session/message/part; waits for `session.idle`; reads the finished message and verifies every captured text part byte-for-byte before candidate use.
- A read-only preflight uses `build_report.parse_markdown` and the existing `build_report.validate_source` rules. It rejects the known placeholder, requires the report title and four required core figure paths, and preserves existing source validation. It writes no file.
- A valid response is saved atomically to the canonical source only if its SHA-256 still equals the hash observed when the task began. An existing source is therefore replaceable only if it has not changed during the request.
- The unchanged `report/scripts/build_report.py` creates a unique run directory and runs the existing QA. The plugin confirms the run source snapshot, DOCX, PDF, QA JSON, and `status: PASS` before displaying success.
- On a preflight/build/QA failure, the full diagnostic list is sent to the same model using OpenCode's asynchronous session prompt API. Initial build plus no more than three complete repair attempts are permitted. Processed message IDs, per-session locks, unique run paths, and terminal states prevent duplicate runs and loops.
- The project MCP writer remains in the repository but is disabled in `opencode.json` to prevent competing writes. The plugin is registered by the project config; provider credentials remain outside the repository.

## Implementation errors and corrections

1. The first capture fixture failed because the integration test compared a response after trimming its trailing newline with the original bytes. Capture now preserves the full completed text part exactly.
2. The first partial-response test returned only missing-figure feedback before invoking the production preflight, which concealed the placeholder diagnosis. The workflow now always runs the read-only production source preflight and combines/deduplicates all errors before one repair request.
3. Repeated `session.idle` events initially required explicit idempotency coverage. The test now fires duplicate idle events after each response and verifies no duplicate build or repair call.

## Verification

- `node --test report/scripts/test_opencode_report_autocapture.mjs`: 4 tests passed. The isolated mock-host test covers completed-text capture, exact save/read-back, Solar Pro 4 model gating, build invocation, four-artifact plus QA-PASS completion, placeholder/incomplete rejection, one aggregated QA failure message, three-repair cap, and duplicate-event suppression. Test files are created under OS temporary directories and removed.
- `py -3.12 -m unittest report.scripts.test_opencode_report_autocapture_preflight report.scripts.test_report_pipeline report.scripts.test_prepare_report_inputs report.scripts.test_opencode_report_writer -v`: all 32 tests passed, including the existing structural render/QA fixture and the read-only source preflight cases.
- OpenCode reports version 1.19.6. `opencode.cmd debug info` lists the local auto-capture plugin; `opencode.cmd debug config` resolves it and shows the MCP writer disabled. The first manifest regeneration attempt referenced a nonexistent test filename and stopped before writing; the generator and validator entries were corrected to the actual preflight test path, then regenerated successfully.
- `powershell -ExecutionPolicy Bypass -File experiment/scripts/build_data_submission_manifest.ps1` regenerated the manifest (177 included, 95 excluded); `validate_ao402_submission.ps1` passed and verified all 117 required guidance/pipeline/analysis paths, including the plugin files and audit log. The canonical `report/ao402_report_source.md` remained the original 24-byte placeholder throughout these tests. No final report, DOCX/PDF, or QA report was created.

## Limits

The tests emulate OpenCode hook/event payloads and use a mock builder; they do not make a Solar Pro 4 API request or render an actual report. A full short-prompt end-to-end model test remains intentionally unrun. A clean-checkout test still requires OpenCode 1.19.6, Solar Pro 4 configured in that installation, Python 3.12, repository dependencies, and opening the repository itself so project hooks load. If capture, source hash comparison, build, or QA fails, the workflow stops after the retry cap and reports failure; it never bypasses checks.
