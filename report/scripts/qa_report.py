#!/usr/bin/env python3
"""Reproducible structural and text QA for the Solar Pro 4 report outputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlsplit

from build_report import ADDITIONAL_REQUIRED_FIGURES, CORE_FIGURES, parse_markdown, plain, table_display_value, validate_source
URL_RE = re.compile(r"https?://(?:[^()\s<>\[\]{}]+|\([^()\s]*\))+", re.I)
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\((https?://(?:[^()\s]+|\([^()\s]*\))*)\)", re.I)
TOKEN_RE = re.compile(r"[a-z0-9]+", re.I)


def clean_url(url: str) -> str:
    return url.rstrip(".,;:!?'")


def text_from_docx(path: Path) -> tuple[str, int, int, set[str], list[str], str, str, list[bool]]:
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(path)
    parts: list[str] = []
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            from docx.text.paragraph import Paragraph
            parts.append(Paragraph(child, doc).text)
        elif child.tag == qn("w:tbl"):
            from docx.table import Table
            tbl = Table(child, doc)
            for row in tbl.rows:
                parts.append(" ".join(cell.text for cell in row.cells))
    links = {rel.target_ref for rel in doc.part.rels.values() if rel.reltype.endswith("/hyperlink") and rel.is_external}
    image_count = sum(1 for rel in doc.part.rels.values() if rel.reltype.endswith("/image"))
    section = doc.sections[0]
    max_w = section.page_width - section.left_margin - section.right_margin
    max_h = section.page_height - section.top_margin - section.bottom_margin
    image_fit = [shape.width <= max_w and shape.height <= max_h for shape in doc.inline_shapes]
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return ("\n".join(parts), len(doc.tables), image_count, links, paragraphs,
            doc.core_properties.identifier or "", doc.core_properties.keywords or "", image_fit)


def text_from_pdf(path: Path) -> tuple[str, int, int, set[str], str, str]:
    from pypdf import PdfReader
    reader = PdfReader(path)
    texts = []
    image_count = 0
    links: set[str] = set()
    for page in reader.pages:
        texts.append(page.extract_text() or "")
        resources = page.get("/Resources")
        if resources:
            xobjects = resources.get_object().get("/XObject")
            if xobjects:
                for _, obj_ref in xobjects.get_object().items():
                    obj = obj_ref.get_object()
                    if obj.get("/Subtype") == "/Image": image_count += 1
        for annotation_ref in page.get("/Annots", []):
            action = annotation_ref.get_object().get("/A")
            if action and action.get("/URI"): links.add(str(action.get("/URI")))
    return ("\n".join(texts), len(reader.pages), image_count, links,
            (reader.metadata.subject or ""), (reader.metadata.get("/Keywords") or ""))


def tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def ordered_similarity(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb: return 1.0 if not ta and not tb else 0.0
    return SequenceMatcher(None, ta, tb, autojunk=False).ratio()


def non_english_letters(text: str) -> list[str]:
    hits = []
    for ch in text:
        # Both the micro sign and Greek mu are conventional scientific unit symbols.
        if ch in {"\u00b5", "\u03bc"}:
            continue
        if unicodedata.category(ch).startswith("L"):
            name = unicodedata.name(ch, "UNKNOWN")
            if not name.startswith("LATIN"):
                hits.append(f"U+{ord(ch):04X} {name}")
    return sorted(set(hits))


def markdown_link_urls(text: str) -> list[str]:
    """Extract Markdown link destinations while preserving balanced DOI parentheses."""
    return sorted(set(MARKDOWN_LINK_RE.findall(text)))


def duplicate_paragraphs(paragraphs: list[str]) -> list[str]:
    seen: set[str] = set(); duplicates = []
    for p in paragraphs:
        norm = " ".join(TOKEN_RE.findall(p.lower()))
        if len(norm) < 50: continue
        if norm in seen: duplicates.append(p[:180])
        seen.add(norm)
    return duplicates


def duplicate_sentences(paragraphs: list[str]) -> list[str]:
    seen: set[str] = set(); duplicates = []
    for paragraph in paragraphs:
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", paragraph):
            norm = " ".join(TOKEN_RE.findall(sentence.lower()))
            if len(norm) < 55: continue
            if norm in seen: duplicates.append(sentence.strip()[:180])
            seen.add(norm)
    return duplicates


def report_text_paragraphs(blocks) -> list[str]:
    """Return report prose before References; bibliographic metadata can repeat URLs."""
    paragraphs = []
    for block in blocks:
        if block.kind == "heading" and plain(block.value).strip().casefold() == "references":
            break
        if block.kind == "paragraph":
            paragraphs.append(plain(block.value))
    return paragraphs


def before_references(paragraphs: list[str]) -> list[str]:
    """Trim exported DOCX paragraphs at the References heading."""
    result = []
    for paragraph in paragraphs:
        if paragraph.strip().casefold() == "references":
            break
        result.append(paragraph)
    return result


def inspect_urls(*texts: str) -> list[str]:
    problems = []
    for text in texts:
        if re.search(r"<owner>|\bplaceholder\b|\bTODO\b|example\.com|your-domain", text, re.I):
            problems.append("placeholder text detected in report content")
        for raw in URL_RE.findall(text):
            url = clean_url(raw)
            parsed = urlsplit(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                problems.append(f"malformed: {url}")
            if any(x in url.lower() for x in ("<owner>", "<", ">", "example.com", "placeholder", "your-domain")):
                problems.append(f"placeholder: {url}")
    return sorted(set(problems))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", required=True)
    ap.add_argument("--docx", required=True)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--json", help="Optional path for a machine-readable QA record")
    ap.add_argument("--source-snapshot", help="Run-specific Markdown copy archived beside the DOCX/PDF")
    ap.add_argument("--allow-noncanonical-source", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--max-pages", type=int, default=20)
    args = ap.parse_args()
    source_path, docx_path, pdf_path = map(lambda x: Path(x).resolve(), (args.source, args.docx, args.pdf))
    repo_root = source_path.parents[1] if source_path.parent.name == "report" else Path(__file__).resolve().parents[2]
    for p in (source_path, docx_path, pdf_path):
        if not p.is_file(): ap.error(f"Required file does not exist: {p}")
    source_bytes = source_path.read_bytes()
    source = source_bytes.decode("utf-8-sig")
    blocks = parse_markdown(source)
    expected_tables = sum(b.kind == "table" for b in blocks)
    source_figures = [b.value for b in blocks if b.kind == "image"]
    uncaptained_figures = [b.value for b in blocks if b.kind == "image" and not (b.extra or "").strip()]
    source_basenames = {Path(x).name for x in source_figures}
    expected_text = "\n".join(
        plain(b.value) if b.kind in ("paragraph", "heading") else
        " ".join(plain(table_display_value(value, b.value[0][col_idx])) for row in b.value for col_idx, value in enumerate(row)) if b.kind == "table" else
        " ".join(map(plain, b.value)) if b.kind == "list" else str(b.extra or "") if b.kind == "image" else str(b.value) if b.kind == "code" else ""
        for b in blocks
    )
    doc_text, doc_tables, doc_images, doc_links, doc_paragraphs, doc_identifier, doc_keywords, image_fit = text_from_docx(docx_path)
    pdf_text, pages, pdf_images, pdf_links, pdf_subject, pdf_keywords = text_from_pdf(pdf_path)
    source_file_hash = hashlib.sha256(source_bytes).hexdigest()
    source_content_hash = hashlib.sha256(source.encode("utf-8")).hexdigest()
    expected_hash = "source-sha256:" + source_file_hash
    try:
        source_display_path = source_path.relative_to(repo_root).as_posix()
    except ValueError:
        source_display_path = str(source_path)
    snapshot_path = Path(args.source_snapshot).resolve() if args.source_snapshot else docx_path.parent / "ao402_report_source.md"
    snapshot_hash = None
    snapshot_content_hash = None
    snapshot_bytes = None
    if snapshot_path.is_file():
        snapshot_bytes = snapshot_path.read_bytes()
        snapshot_text = snapshot_bytes.decode("utf-8-sig")
        snapshot_hash = hashlib.sha256(snapshot_bytes).hexdigest()
        snapshot_content_hash = hashlib.sha256(snapshot_text.encode("utf-8")).hexdigest()
    source_validation = validate_source(blocks, source_path, source_path.parents[1] if source_path.parent.name == "report" else Path(__file__).resolve().parents[2])
    figure_caption_pattern = re.compile(r"(?m)^\s*Figure\s+(\d+)\s*\.", re.I)
    expected_figure_numbers = list(range(1, len(source_figures) + 1))
    docx_figure_numbers = [int(x) for x in figure_caption_pattern.findall(doc_text)]
    pdf_figure_numbers = [int(x) for x in figure_caption_pattern.findall(pdf_text)]
    inline_urls = markdown_link_urls(source)
    source_without_markdown_targets = MARKDOWN_LINK_RE.sub("", source)
    source_urls = sorted({clean_url(u) for u in URL_RE.findall(source_without_markdown_targets)})
    required_urls = sorted(set(source_urls) | set(inline_urls))
    code_source = "\n".join([*(b.value for b in blocks if b.kind == "code"),
                               *(m.group(1) for m in re.finditer(r"`([^`\n]+)`", source))])
    underscore_code_tokens = sorted(set(re.findall(r"[A-Za-z0-9./-]*_[A-Za-z0-9_./-]+", code_source)))
    checks: dict[str, Any] = {
        "source_sha256": source_file_hash,
        "source_content_sha256": source_content_hash,
        "source_input_path": source_display_path,
        "canonical_source_path": "report/ao402_report_source.md",
        "source_hash_in_docx": doc_identifier,
        "source_hash_in_pdf": pdf_subject,
        "source_snapshot": {"path": snapshot_path.name, "sha256": snapshot_hash,
                             "content_sha256": snapshot_content_hash,
                             "byte_identical_to_source": snapshot_bytes == source_bytes},
        "docx_metadata": doc_keywords,
        "pdf_metadata": pdf_keywords,
        "docx_figures_fit_printable_area": image_fit,
        "pages": pages,
        "max_pages": args.max_pages,
        "tables": {"source": expected_tables, "docx": doc_tables},
        "figures": {
            "source": len(source_figures),
            "docx": doc_images,
            "pdf": pdf_images,
            "core_present": sorted(CORE_FIGURES & source_basenames),
            "core_missing": sorted(CORE_FIGURES - source_basenames),
            "additional_required_present": sorted(ADDITIONAL_REQUIRED_FIGURES & source_basenames),
            "additional_required_missing": sorted(ADDITIONAL_REQUIRED_FIGURES - source_basenames),
        },
        "uncaptained_figures": uncaptained_figures,
        "figure_caption_numbers": {
            "expected": expected_figure_numbers,
            "docx": docx_figure_numbers,
            "pdf": pdf_figure_numbers,
        },
        "docx_pdf_text_similarity": ordered_similarity(doc_text, pdf_text),
        "source_docx_text_similarity": ordered_similarity(expected_text, doc_text),
        "source_pdf_text_similarity": ordered_similarity(expected_text, pdf_text),
        "non_english_source": non_english_letters(source),
        "non_english_docx": non_english_letters(doc_text),
        "non_english_pdf": non_english_letters(pdf_text),
        "duplicate_source_paragraphs": duplicate_paragraphs(report_text_paragraphs(blocks)),
        "duplicate_docx_paragraphs": duplicate_paragraphs(before_references(doc_paragraphs)),
        "duplicate_source_sentences": duplicate_sentences(report_text_paragraphs(blocks)),
        "duplicate_docx_sentences": duplicate_sentences(before_references(doc_paragraphs)),
        "url_issues": inspect_urls(source, doc_text, pdf_text),
        "markdown_links": inline_urls,
        "docx_links": sorted(doc_links),
        "pdf_links": sorted(pdf_links),
        "required_source_urls": required_urls,
        "source_validation": source_validation,
        "code_blocks": sum(b.kind == "code" for b in blocks),
        "markdown_artifacts_in_output": {
            "docx": bool(re.search(r"!\s*\[|```|~~~", doc_text)),
            "pdf": bool(re.search(r"!\s*\[|```|~~~", pdf_text)),
        },
        "underscore_code_tokens": underscore_code_tokens,
    }
    errors = []
    if source_path != (repo_root / "report" / "ao402_report_source.md").resolve() and not args.allow_noncanonical_source:
        errors.append("The report source is not the current canonical Markdown file; archived drafts cannot pass production QA")
    if pages > args.max_pages: errors.append(f"PDF is {pages} pages; limit is {args.max_pages}")
    if doc_identifier != expected_hash: errors.append("DOCX source hash does not match the supplied Markdown source")
    if expected_hash not in pdf_subject: errors.append("PDF source hash does not match the supplied Markdown source")
    if snapshot_hash is None: errors.append(f"Run-specific Markdown source snapshot is missing: {snapshot_path}")
    elif snapshot_hash != source_file_hash or snapshot_bytes != source_bytes:
        errors.append("Archived Markdown source is not byte-for-byte identical to the source used to render DOCX/PDF")
    if expected_tables < 1: errors.append("No Markdown tables were found")
    if doc_tables != expected_tables: errors.append(f"Table count differs: source={expected_tables}, DOCX={doc_tables}")
    table_marker = f"tables:{expected_tables}"
    figure_marker = f"figures:{len(source_figures)}"
    if table_marker not in doc_keywords or table_marker not in pdf_keywords: errors.append("DOCX/PDF table-count metadata does not match source")
    if figure_marker not in doc_keywords or figure_marker not in pdf_keywords: errors.append("DOCX/PDF figure-count metadata does not match source")
    if doc_images != len(source_figures) or pdf_images != len(source_figures): errors.append("Figure count differs between source, DOCX, and PDF")
    if docx_figure_numbers != expected_figure_numbers: errors.append(f"DOCX figure captions are missing or out of order: {docx_figure_numbers}")
    if pdf_figure_numbers != expected_figure_numbers: errors.append(f"PDF figure captions are missing or out of order: {pdf_figure_numbers}")
    if not all(image_fit): errors.append("One or more DOCX figures exceed the printable page area")
    if uncaptained_figures: errors.append(f"Figures are missing captions: {uncaptained_figures}")
    if checks["figures"]["core_missing"]: errors.append("One or more required core figures are absent from the source")
    if checks["figures"]["core_present"] != sorted(CORE_FIGURES): errors.append("Not all required core figures are present")
    if checks["figures"]["additional_required_missing"]: errors.append("One or more required current-evidence figures are absent from the source")
    if checks["figures"]["additional_required_present"] != sorted(ADDITIONAL_REQUIRED_FIGURES): errors.append("Not all required current-evidence figures are present")
    errors.extend(source_validation["figures"]["errors"])
    errors.extend(source_validation["table_errors"])
    errors.extend(source_validation["reference_errors"])
    for key in ("non_english_source", "non_english_docx", "non_english_pdf"):
        if checks[key]: errors.append(f"Non-English letters detected in {key}: {checks[key]}")
    for key in ("duplicate_source_paragraphs", "duplicate_docx_paragraphs"):
        if checks[key]: errors.append(f"Duplicate paragraphs detected in {key}")
    for key in ("duplicate_source_sentences", "duplicate_docx_sentences"):
        if checks[key]: errors.append(f"Duplicate sentences detected in {key}")
    if checks["url_issues"]: errors.extend(checks["url_issues"])
    missing_links_docx = [u for u in checks["markdown_links"] if u not in doc_links]
    missing_links_pdf = [u for u in checks["markdown_links"] if u not in pdf_links]
    missing_source_links_docx = [u for u in required_urls if u not in doc_links]
    missing_source_links_pdf = [u for u in required_urls if u not in pdf_links]
    if missing_links_docx or missing_source_links_docx: errors.append(f"Source hyperlinks missing in DOCX: {sorted(set(missing_links_docx + missing_source_links_docx))}")
    if missing_links_pdf or missing_source_links_pdf: errors.append(f"Source hyperlinks missing in PDF: {sorted(set(missing_links_pdf + missing_source_links_pdf))}")
    for kind, found in checks["markdown_artifacts_in_output"].items():
        if found: errors.append(f"Unrendered Markdown syntax found in {kind}")
    for token in underscore_code_tokens:
        if token not in re.sub(r"\s+", "", doc_text): errors.append(f"Code/path token lost or altered in DOCX: {token}")
        if token not in re.sub(r"\s+", "", pdf_text): errors.append(f"Code/path token lost or altered in PDF: {token}")
    for key in ("docx_pdf_text_similarity", "source_docx_text_similarity", "source_pdf_text_similarity"):
        if checks[key] < 0.97: errors.append(f"Text parity too low for {key}: {checks[key]:.3f}")
    checks["errors"] = errors
    checks["status"] = "PASS" if not errors else "FAIL"
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    if args.json:
        out = Path(args.json).resolve(); out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
