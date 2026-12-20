#!/usr/bin/env python3
"""Render a Solar Pro 4-authored Markdown report to matching DOCX and PDF.

This program contains no report prose. The Markdown source is the single content
source; both deliverables are rendered from the same parsed block sequence.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Block:
    kind: str
    value: Any
    extra: Any = None


def cells(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [x.strip().replace(r"\|", "|") for x in re.split(r"(?<!\\)\|", line)]


def parse_markdown(source: str) -> list[Block]:
    """Parse the report subset: headings, paragraphs, lists, pipe tables, images."""
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[Block] = []
    para: list[str] = []
    i = 0

    def flush() -> None:
        if para:
            out.append(Block("paragraph", " ".join(x.strip() for x in para).strip()))
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush(); i += 1; continue
        fence = re.match(r"^(`{3,}|~{3,})(.*)$", s)
        if fence:
            flush()
            marker = fence.group(1)
            language = fence.group(2).strip()
            code_lines = []
            i += 1
            while i < len(lines) and not re.match(rf"^\s*{re.escape(marker[0])}{{{len(marker)},}}\s*$", lines[i]):
                code_lines.append(lines[i].rstrip("\n")); i += 1
            if i >= len(lines):
                raise ValueError(f"Unclosed fenced code block ({marker})")
            i += 1
            out.append(Block("code", "\n".join(code_lines), language))
            continue
        image = re.fullmatch(r"!\[(.*)\]\(([^)]+)\)", s)
        if image:
            flush()
            alt = image.group(1).strip()
            path = image.group(2).strip()
            i += 1
            # If a numbered caption paragraph immediately precedes the image,
            # it belongs to this figure. Do not mistake the next figure's
            # caption for this one while scanning forward.
            previous_is_caption = bool(
                out and out[-1].kind == "paragraph"
                and re.match(r"^Figure\s+\d+\s*\.", plain(out[-1].value).strip(), re.I)
            )
            if previous_is_caption:
                out.append(Block("image", path, ""))
                continue
            caption_start = i
            while caption_start < len(lines) and not lines[caption_start].strip():
                caption_start += 1
            caption_match = (re.match(r"^Figure\s+\d+\s*\.\s*\S", lines[caption_start].strip(), re.I)
                             if caption_start < len(lines) else None)
            if caption_match:
                caption_lines = [lines[caption_start].strip()]
                i = caption_start + 1
                while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6}\s|!\[|\||[-*+ ]\s)", lines[i].strip()):
                    caption_lines.append(lines[i].strip())
                    i += 1
                out.append(Block("image", path, " ".join(caption_lines)))
            else:
                # Alt text is accessibility metadata, not the report's figure
                # caption. QA should fail if the source lacks a real caption
                # paragraph instead of silently promoting alt text.
                out.append(Block("image", path, ""))
            continue
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", s)
        if heading:
            flush(); out.append(Block("heading", heading.group(2), len(heading.group(1)))); i += 1; continue
        if s.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?", lines[i + 1].strip()):
            flush()
            header = cells(s)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = cells(lines[i])
                if len(row) != len(header):
                    raise ValueError(f"Markdown table row has {len(row)} cells; expected {len(header)}: {lines[i]}")
                rows.append(row); i += 1
            out.append(Block("table", [header, *rows])); continue
        bullet = re.match(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)(.+)$", line)
        if bullet:
            flush()
            items = [bullet.group(1).strip()]
            i += 1
            while i < len(lines):
                m = re.match(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)(.+)$", lines[i])
                if not m: break
                items.append(m.group(1).strip()); i += 1
            out.append(Block("list", items)); continue
        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
            flush(); out.append(Block("rule", "")); i += 1; continue
        if re.match(r"^\s*<", line):
            raise ValueError("Raw HTML is not supported; use Markdown headings, lists, tables, links, or emphasis.")
        para.append(line)
        i += 1
    flush()
    # Bind a caption placed immediately before an image to the image block.
    # This prevents rendering it once as prose and again as a figure caption.
    compact: list[Block] = []
    for block in out:
        if block.kind == "image" and compact and compact[-1].kind == "paragraph":
            previous = plain(compact[-1].value).strip()
            if re.match(r"^Figure\s+\d+\s*\.", previous, re.I):
                block.extra = previous
                compact.pop()
        compact.append(block)
    return compact


def normalize_figure_captions(source: str) -> tuple[str, list[int]]:
    """Copy Figure N image alt text to a standalone caption when absent."""
    image_re = re.compile(r"^!\[(Figure\s+\d+\s*\.\s*.+?)\]\(([^)]+)\)\s*$", re.I)
    caption_re = re.compile(r"^Figure\s+\d+\s*\.\s*\S", re.I)
    newline = "\r\n" if "\r\n" in source else "\n"
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    output: list[str] = []
    added: list[int] = []
    for index, line in enumerate(lines):
        output.append(line)
        match = image_re.fullmatch(line.strip())
        if not match:
            continue
        caption = match.group(1).strip()
        previous = index - 1
        while previous >= 0 and not lines[previous].strip():
            previous -= 1
        has_preceding = previous >= 0 and bool(caption_re.match(lines[previous].strip()))
        following = index + 1
        while following < len(lines) and not lines[following].strip():
            following += 1
        has_following = following < len(lines) and bool(caption_re.match(lines[following].strip()))
        if has_preceding or has_following:
            continue
        output.extend(["", caption])
        number = re.match(r"(?i)^Figure\s+(\d+)", caption)
        if number:
            added.append(int(number.group(1)))
    return "\n".join(output).replace("\n", newline), added


def normalize_canonical_source(source_path: Path) -> int:
    """Apply formatting-only caption normalization to the canonical manuscript."""
    canonical = (Path(__file__).resolve().parents[2] / "report/ao402_report_source.md").resolve()
    source_path = source_path.resolve()
    if source_path != canonical:
        raise ValueError(f"Only the canonical manuscript may be normalized: {canonical}")
    raw = source_path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    updated, added = normalize_figure_captions(raw.decode("utf-8-sig"))
    if not added:
        print(f"Figure captions already explicit; source unchanged: {source_path}")
        return 0
    payload = updated.encode("utf-8")
    if has_bom:
        payload = b"\xef\xbb\xbf" + payload
    digest_before = hashlib.sha256(raw).hexdigest()
    fd, temp_name = tempfile.mkstemp(prefix=".ao402-caption-", suffix=".tmp", dir=source_path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, source_path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise
    digest_after = hashlib.sha256(payload).hexdigest()
    print(f"Added explicit caption paragraphs for figures: {added}")
    print(f"Source SHA-256 before: {digest_before}")
    print(f"Source SHA-256 after:  {digest_after}")
    return 0


def plain(text: str) -> str:
    text = re.sub(r"!\[(.*)\]\([^)]+\)", r"\1", text)
    pattern = inline_pattern()
    out = []
    pos = 0
    for match in pattern.finditer(text):
        out.append(text[pos:match.start()])
        if match.group("link_text") is not None: out.append(match.group("link_text"))
        elif match.group("code") is not None: out.append(match.group("code"))
        elif match.group("url") is not None: out.append(clean_link_url(match.group("url"))[0])
        else: out.append(next(x for x in (match.group("bold_star"), match.group("bold_under"), match.group("italic_star"), match.group("italic_under")) if x is not None))
        pos = match.end()
    out.append(text[pos:])
    return "".join(out)


def protect_numeric_table_cell(value: str, header: str) -> str:
    """Keep compact assay identifiers and AC50 value/unit pairs together."""
    if re.search(r"\b(?:sid|aid|ac50)\b", str(header), re.I):
        return re.sub(r"\s+", "\u00a0", str(value).strip())
    return str(value)


def table_display_value(value: str, header: str) -> str:
    """Shorten visible source-record URLs while preserving clickable targets."""
    value = str(value).strip()
    if re.search(r"\bsource\s+(?:record|page)\b", str(header), re.I):
        match = re.fullmatch(r"https?://[^\s]+", value, re.I)
        if match:
            url = match.group(0)
            host = url.split("/", 3)[2].casefold()
            if "pubchem.ncbi.nlm.nih.gov" in host: label = "PubChem"
            elif "ctdbase.org" in host: label = "CTD"
            elif "pubmed.ncbi.nlm.nih.gov" in host: label = "PubMed"
            elif "epa.gov" in host: label = "EPA"
            else: label = host.removeprefix("www.")
            return f"[{label}]({url})"
    return value


def table_column_weights(headers: list[str]) -> list[float]:
    """Allocate table width by field meaning, preserving room for long evidence fields."""
    weights = []
    for header in headers:
        h = re.sub(r"\s+", " ", str(header).casefold()).strip()
        if re.search(r"\bsource\s+(?:record|page)\b", h): score = 0.9
        elif "limitation" in h: score = 2.0
        elif re.search(r"endpoint|result|relationship|description", h): score = 2.1
        elif re.search(r"condition|study / model|study/model", h): score = 2.0
        elif "chemical name" in h: score = 1.55
        elif h in {"chemical", "compound"}: score = 1.55
        elif re.search(r"gene symbol|target gene|\bgene\b", h): score = 1.3
        elif re.search(r"species|model", h): score = 1.45
        elif re.search(r"\b(?:sid|aid|ac50|pmid|doi|taxon id|gene id)\b", h): score = 1.1
        elif re.search(r"measured value|\bvalue\b|clint", h): score = 1.2
        elif re.search(r"\bunit\b", h): score = 0.65
        elif re.search(r"outcome|evidence class|call", h): score = 1.0
        elif re.search(r"database|\bdb\b", h): score = 1.05
        else: score = 1.35
        weights.append(score)
    return weights


def inline_pattern() -> re.Pattern:
    return re.compile(
        # Permit balanced parentheses inside URLs (for example, DOI paths).
        r"\[(?P<link_text>[^\]]+)\]\((?P<link_url>https?://(?:[^()\s]+|\([^()\s]*\))*)\)"
        r"|`(?P<code>[^`\n]+)`"
        r"|\*\*(?P<bold_star>.+?)\*\*|__(?P<bold_under>.+?)__"
        r"|(?<![\w*])\*(?P<italic_star>[^*\n]+)\*(?![\w*])"
        r"|(?<![\w_])_(?P<italic_under>[^_\n]+)_(?![\w_])"
        r"|(?P<url>https?://[^\s<>]+)", re.I)


def clean_link_url(url: str) -> tuple[str, str]:
    suffix = ""
    while url and url[-1] in ".,;:!?]}" :
        suffix = url[-1] + suffix
        url = url[:-1]
    return url, suffix


def docx_inline(paragraph, text: str) -> None:
    """Apply common inline Markdown emphasis/code and create clickable links."""
    pattern = inline_pattern()
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        if m.group("link_text") is not None:
            add_hyperlink(paragraph, m.group("link_text"), m.group("link_url"))
        elif m.group("code") is not None:
            r = paragraph.add_run(m.group("code")); r.font.name = "Consolas"
        elif m.group("url") is not None:
            url, suffix = clean_link_url(m.group("url"))
            add_hyperlink(paragraph, url, url)
            if suffix: paragraph.add_run(suffix)
        else:
            content = next(m.group(k) for k in ("bold_star", "bold_under", "italic_star", "italic_under") if m.group(k) is not None)
            r = paragraph.add_run(content)
            if m.group("bold_star") or m.group("bold_under"): r.bold = True
            else: r.italic = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


def add_hyperlink(paragraph, text: str, url: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    rid = paragraph.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    link = OxmlElement("w:hyperlink"); link.set(qn("r:id"), rid)
    run = OxmlElement("w:r"); props = OxmlElement("w:rPr")
    color = OxmlElement("w:color"); color.set(qn("w:val"), "0563C1"); props.append(color)
    underline = OxmlElement("w:u"); underline.set(qn("w:val"), "single"); props.append(underline)
    run.append(props); t = OxmlElement("w:t"); t.text = text; run.append(t); link.append(run)
    paragraph._p.append(link)


def resolve_image(path: str, source_path: Path, repo_root: Path) -> Path:
    p = Path(path)
    candidates = [p] if p.is_absolute() else [source_path.parent / p, repo_root / p]
    for candidate in candidates:
        if candidate.is_file(): return candidate.resolve()
    raise FileNotFoundError(f"Image referenced by report source was not found: {path}")


CORE_FIGURES = {
    "ao402_aop442_aop489_structure_v3.png",
    "ao402_common_biological_associations_v3.png",
    "ao402_shared_candidate_evidence_matrix_v3.png",
    "ao402_outcome_evidence_map_v3.png",
}
ADDITIONAL_REQUIRED_FIGURES = {
    "ao402_mixture_cyp_ao402_hypothesis_v1.png",
    "ao402_rat_age_cyp_ces_metabolism_v1.png",
}


def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def _header_index(headers: list[str], tests: tuple[str, ...]) -> int | None:
    for i, header in enumerate(headers):
        normalized = _norm(header)
        if any(test in normalized for test in tests): return i
    return None


def validate_required_tables(blocks: list[Block]) -> dict[str, Any]:
    tables = [b.value for b in blocks if b.kind == "table"]
    result: dict[str, Any] = {}

    cyp_required = {
        "chemical": ("chemical", "compound", "substance"),
        "target/gene": ("target", "gene"),
        "assay ID/AID": ("aid", "assayid"),
        "SID": ("sid", "substanceid"),
        "species/model": ("species", "model", "organism"),
        "assay conditions": ("condition",),
        "measured value": ("value", "ac50", "bmd", "hitc", "concentration"),
        "unit": ("unit", "um", "nm", "micromolar"),
        "outcome/call": ("outcome", "activitycall", "hitcall", "result"),
    }
    cyp_candidates = []
    for table in tables:
        indexes = {name: _header_index(table[0], variants) for name, variants in cyp_required.items()}
        if any(idx is None for idx in indexes.values()):
            continue
        target_rows = [row for row in table[1:] if _norm(row[indexes["target/gene"]]) in {"cyp2c9", "cyp2d6", "cyp2c19"}]
        targets = {_norm(row[indexes["target/gene"]]) for row in target_rows}
        chemicals = {_norm(row[indexes["chemical"]]) for row in target_rows}
        has_dlt = any("deltamethrin" in x for x in chemicals)
        has_pbo = any("piperonylbutoxide" in x or x == "pbo" for x in chemicals)
        if {"cyp2c9", "cyp2d6", "cyp2c19"}.issubset(targets) and has_dlt and has_pbo:
            cyp_candidates.append((table, indexes, target_rows))
    cyp_missing = []
    if len(cyp_candidates) != 1:
        cyp_missing.append(f"expected exactly one paired CYP comparison table, found {len(cyp_candidates)}")
        cyp = None
    else:
        cyp, required, gene_rows = cyp_candidates[0]
        for gene in ("CYP2C9", "CYP2D6", "CYP2C19"):
            rows_for_gene = [row for row in gene_rows if _norm(row[required["target/gene"]]) == _norm(gene)]
            chemicals_for_gene = [_norm(row[required["chemical"]]) for row in rows_for_gene]
            if not any("deltamethrin" in x for x in chemicals_for_gene): cyp_missing.append(f"Deltamethrin row for {gene}")
            if not any("piperonylbutoxide" in x or x == "pbo" for x in chemicals_for_gene): cyp_missing.append(f"PBO row for {gene}")
            for row in rows_for_gene:
                sid = row[required["SID"]].strip(); aid = row[required["assay ID/AID"]].strip()
                value = row[required["measured value"]].strip(); unit = row[required["unit"]].strip()
                outcome = row[required["outcome/call"]].strip()
                if not re.search(r"\b\d{8,10}\b", sid): cyp_missing.append(f"recorded SID for {gene}"); break
                if not re.search(r"\b\d{6,8}\b", aid): cyp_missing.append(f"recorded AID for {gene}"); break
                if not re.search(r"\d+(?:\.\d+)?", value): cyp_missing.append(f"measured numeric value for {gene}"); break
                if not unit: cyp_missing.append(f"measurement unit for {gene}"); break
                if not outcome: cyp_missing.append(f"assay outcome/call for {gene}"); break
                if not row[required["assay conditions"]].strip(): cyp_missing.append(f"assay condition for {gene}"); break
                if not row[required["species/model"]].strip(): cyp_missing.append(f"species/model for {gene}"); break
        # Keep the paired human cell-free NVS_ADME hCYP2D6 assay (AID 2283107)
        # distinct from the Tox21 CYP2D6 antagonist assay (AID 2284394).
        if cyp is not None:
            aid_idx = required["assay ID/AID"]
            chemical_idx = required["chemical"]
            target_idx = required["target/gene"]
            expected_2283107 = (
                ("Deltamethrin", lambda value: "deltamethrin" in _norm(value), "528252435", "2.27358"),
                ("PBO", lambda value: _norm(value) in {"pbo", "piperonylbutoxide"}, "528257880", "3.87126"),
            )
            for label, matcher, expected_sid, expected_value in expected_2283107:
                if not any(
                    _norm(row[target_idx]) == "cyp2d6"
                    and re.search(r"\b2283107\b", row[aid_idx])
                    and matcher(row[chemical_idx])
                    for row in cyp[1:]
                ):
                    cyp_missing.append(f"AID 2283107 {label} CYP2D6 row")
                    continue
                matching = [row for row in cyp[1:] if (
                    _norm(row[target_idx]) == "cyp2d6"
                    and re.search(r"\b2283107\b", row[aid_idx])
                    and matcher(row[chemical_idx])
                )]
                row = matching[0]
                if (not re.search(rf"\b{expected_sid}\b", row[required["SID"]])
                        or row[required["measured value"]].strip() != expected_value
                        or row[required["unit"]].strip().casefold() != "um"
                        or row[required["outcome/call"]].strip().casefold() != "active"
                        or row[required["species/model"]].strip().casefold() != "human"
                        or row[required["assay conditions"]].strip().casefold() != "biochemical cell-free enzyme activity"):
                    cyp_missing.append(f"AID 2283107 {label} SID/species/conditions/value/unit/outcome differs from the verified source record")
    result["CYP assay comparison"] = {"found": cyp is not None, "candidate_count": len(cyp_candidates), "missing": sorted(set(cyp_missing))}

    ctd_required = {
        "gene symbol": ("genesymbol", "gene"),
        "NCBI Gene ID": ("ncbigeneid", "geneid"),
        "CTD chemical accession": ("chemicalid", "chemicalaccession", "ctdid", "accession"),
        "species": ("species", "taxon", "organism"),
        "PMID": ("pmid", "publicationid"),
    }
    ctd_candidates = []
    for table in tables:
        indexes = {name: _header_index(table[0], variants) for name, variants in ctd_required.items()}
        if any(idx is None for idx in indexes.values()):
            continue
        symbols = {_norm(row[indexes["gene symbol"]]) for row in table[1:]}
        accessions = {row[indexes["CTD chemical accession"]].strip() for row in table[1:]}
        if {"shh", "smo"}.issubset(symbols) and {"C017180", "D010882"}.issubset(accessions):
            ctd_candidates.append((table, indexes))
    ctd_missing = []
    if len(ctd_candidates) != 1:
        ctd_missing.append(f"expected exactly one CTD SHH/SMO comparison table, found {len(ctd_candidates)}")
        ctd = None
    else:
        ctd, required = ctd_candidates[0]
        for gene in ("SHH", "SMO"):
            if not any(_norm(row[required["gene symbol"]]) == _norm(gene) for row in ctd[1:]):
                ctd_missing.append(f"data rows for {gene}")
        for accession in ("C017180", "D010882"):
            if not any(row[required["CTD chemical accession"]].strip() == accession for row in ctd[1:]):
                ctd_missing.append(f"chemical accession {accession}")
        if not any(re.search(r"\b\d{7,8}\b", row[required["PMID"]]) for row in ctd[1:]):
            ctd_missing.append("recorded PMID values")
    result["CTD common-gene comparison"] = {"found": ctd is not None, "candidate_count": len(ctd_candidates), "missing": sorted(set(ctd_missing))}

    # The PMID/DOI column is a record-identifier field; the comparison itself
    # must still contain the two required studies on the corresponding rows.
    outcome_candidates = []
    required_outcome_headers = (
        ("chemical", "compound", "substance"), ("study", "model", "species"),
        ("exposure", "condition"), ("endpoint", "result", "outcome"),
        ("evidenceclass", "evidencetype", "studytype"), ("limitation", "caveat", "qualification"),
    )
    for table in tables:
        if all(_header_index(table[0], variants) is not None for variants in required_outcome_headers):
            outcome_candidates.append(table)
    cognition = outcome_candidates[0] if len(outcome_candidates) == 1 else None
    cognition_missing = []
    if len(outcome_candidates) != 1:
        cognition_missing.append(f"expected exactly one outcome comparison table, found {len(outcome_candidates)}")
    if cognition is not None:
        h = cognition[0]
        required = {
            "chemical": _header_index(h, ("chemical", "compound", "substance")),
            "study/model": _header_index(h, ("study", "model", "species")),
            "exposure/conditions": _header_index(h, ("exposure", "condition")),
            "endpoint/result": _header_index(h, ("endpoint", "result", "outcome")),
            "evidence class": _header_index(h, ("evidenceclass", "evidencetype", "studytype")),
            "limitation": _header_index(h, ("limitation", "caveat", "qualification")),
            "PMID/DOI": _header_index(h, ("pmid", "publicationid")),
        }
        for name, idx in required.items():
            if idx is None: cognition_missing.append(name)
        if required["PMID/DOI"] is not None and required["chemical"] is not None:
            for chemical, pmid in (("deltamethrin", "39706027"), ("pbo", "21300677")):
                def chemical_matches(row: list[str]) -> bool:
                    normalized = _norm(row[required["chemical"]])
                    if chemical == "pbo":
                        # The source table may spell out Piperonyl butoxide and
                        # add a descriptor such as "exposure" in that cell.
                        return normalized == "pbo" or normalized.startswith("piperonylbutoxide")
                    return chemical in normalized
                found = any(chemical_matches(row) and re.search(rf"\b{pmid}\b", row[required["PMID/DOI"]]) for row in cognition[1:])
                if not found: cognition_missing.append(f"PMID {pmid} in the {chemical} row")
    result["AO402 outcome comparison"] = {"found": cognition is not None and not cognition_missing, "candidate_count": len(outcome_candidates), "missing": sorted(set(cognition_missing))}
    return result

def source_references_text(blocks: list[Block]) -> str:
    in_refs = False
    refs = []
    for block in blocks:
        if block.kind == "heading":
            title = plain(block.value).strip().lower()
            if title == "references": in_refs = True; continue
            if in_refs and block.extra <= 2: break
        elif in_refs:
            if block.kind == "paragraph": refs.append(block.value)
            elif block.kind == "list": refs.extend(block.value)
            elif block.kind == "table": refs.extend(cell for row in block.value for cell in row)
    return "\n".join(refs)


def validate_latest_evidence_coverage(blocks: list[Block]) -> dict[str, Any]:
    """Require dated evidence updates to appear in findings, conclusion, and References."""
    pre_reference: list[str] = []
    pre_reference_prose: list[str] = []
    references: list[str] = []
    reference_source: list[str] = []
    in_references = False
    in_data_availability = False
    data_availability: list[str] = []
    for block in blocks:
        if block.kind == "heading":
            heading_text = plain(block.value).strip().casefold()
            heading_level = int(block.extra or 1)
            if heading_text == "data availability and reproducibility":
                in_data_availability = True
                continue
            if in_data_availability and heading_level <= 2:
                in_data_availability = False
        if block.kind == "heading" and plain(block.value).strip().casefold() == "references":
            in_references = True
            continue
        text = plain(block.value) if block.kind in ("paragraph", "heading") else (
            " ".join(plain(cell) for row in block.value for cell in row) if block.kind == "table" else
            " ".join(map(plain, block.value)) if block.kind == "list" else
            str(block.extra or "") if block.kind == "image" else str(block.value) if block.kind == "code" else "")
        if in_references:
            references.append(text)
            if block.kind in ("paragraph", "heading"):
                reference_source.append(str(block.value))
            elif block.kind == "list":
                reference_source.append("\n".join(map(str, block.value)))
            else:
                reference_source.append(text)
        else:
            pre_reference.append(text)
            if block.kind == "paragraph":
                pre_reference_prose.append(plain(block.value))
        if in_data_availability:
            data_availability.append(text)
    body = "\n".join(pre_reference).casefold()
    prose = "\n".join(pre_reference_prose).casefold()
    reproducibility_note = "\n".join(data_availability).casefold()
    refs = "\n".join(references).casefold()
    reference_numbers_by_pmid: dict[str, set[int]] = {}
    # Keep Markdown link targets for identifier extraction. plain() intentionally
    # removes URLs for display text, but PubMed URLs can be the only PMID record.
    reference_text = "\n".join(reference_source)
    def pmids_in_reference(text: str) -> set[str]:
        explicit = re.findall(r"\bPMID\s*:?\s*(\d+)\b", text, re.I)
        pubmed_urls = re.findall(
            r"https?://pubmed\.ncbi\.nlm\.nih\.gov/(\d+)(?:[/?#)]|$)", text, re.I
        )
        return set(explicit) | set(pubmed_urls)

    for entry in re.finditer(r"(?m)^\s*\[(\d+)\]\s*(.*?)(?=^\s*\[\d+\]\s|\Z)", reference_text, re.S):
        number = int(entry.group(1))
        for pmid in pmids_in_reference(entry.group(2)):
            reference_numbers_by_pmid.setdefault(pmid, set()).add(number)
    reference_pmids = pmids_in_reference(reference_text)
    def record_in_text(pmid: str, text: str) -> bool:
        citations = {
            int(n)
            for group in re.findall(r"\[(\d{1,3}(?:\s*[,;]\s*\d{1,3})*)\]", text)
            for n in re.findall(r"\d+", group)
        }
        return pmid in text.casefold() or bool(reference_numbers_by_pmid.get(pmid, set()) & citations)

    def record_in_body(pmid: str) -> bool:
        return record_in_text(pmid, "\n".join(pre_reference).casefold())
    checks: dict[str, bool] = {
        "AID 2283107 discussed in report prose": "2283107" in prose and "cyp2d6" in prose,
        "mouse co-exposure observation in body": ("512227" in body and "mouse" in body and "oxidative" in body and "ao402" in body),
        "mouse primary/assessment sources in References": ("512227" in reference_pmids and "10.1021/jf60224a070" in refs and "inchem.org/documents/ehc/ehc/ehc97.htm" in refs),
        "EPA age-specific metabolism interpretation in body": all(x in body for x in ("49916405", "pnd15", "pnd21", "pnd90", "cyp", "ces", "sd")),
        "EPA age/source record in References": ("epa.gov/sites/default/files/2019-08/documents/2019-pyrethroid-fqpa-caphra.pdf" in refs),
        "Unstructured extraction attempt and correction in body": all(x in body for x in ("unstructured", "0.0130", "pdf_table_extraction_audit_2026-11-24.md")),
        "current evidence date stated in body": ("2026-11-24" in body),
    }
    for pmid, label in (
        ("16169030", "rat CYP/CES kinetics"),
        ("16855054", "human-rat CYP/CES comparison"),
        ("29779438", "human CYP/CES evidence"),
        ("17576809", "human CYP2C9 counterevidence"),
        ("12504175", "CYP bioactivation counterevidence"),
        ("5007655", "human PBO antipyrine counterevidence"),
    ):
        checks[f"PMID {pmid} ({label}) cited in body"] = record_in_body(pmid)
        checks[f"PMID {pmid} ({label}) in References"] = pmid in reference_pmids
    for path in (
        "experiment/scripts/create_ao402_mixture_figure_set_v3.py",
        "experiment/scripts/verify_ao402_mixture_figure_reproducibility_v3.py",
        "experiment/scripts/plot_epa_age_cyp_ces_metabolism.py",
        "experiment/scripts/verify_age_cyp_ces_plot_reproducibility.py",
    ):
        checks[f"current reproduction path {path}"] = path.casefold() in reproducibility_note
    conclusion_positions = list(re.finditer(r"\bconclusion\b[:\s]*", body))
    conclusion = body[conclusion_positions[-1].end():] if conclusion_positions else ""
    checks["conclusion integrates mouse co-exposure evidence"] = record_in_text("512227", conclusion)
    checks["conclusion integrates species-difference evidence"] = "16855054" in conclusion
    checks["conclusion integrates EPA age-specific evidence"] = "49916405" in conclusion
    limitation_terms = re.compile(
        r"\b(?:unverified|not\s+verified|not\s+established|not\s+demonstrated|"
        r"does\s+not\s+demonstrate|do\s+not\s+establish|does\s+not\s+establish|not\s+proven|no\s+direct\s+(?:evidence|link|relationship)|"
        r"has\s+not\s+been\s+(?:shown|established|demonstrated))\b", re.I
    )
    checks["conclusion states the AO402 linkage limitation"] = any(
        re.search(r"\bao402\b", sentence, re.I) and limitation_terms.search(sentence)
        for sentence in re.split(r"(?<=[.!?])\s+", conclusion)
    )
    return {"checks": checks, "missing": [name for name, passed in checks.items() if not passed]}

def validate_table_doi_consistency(blocks: list[Block]) -> list[str]:
    """Check DOI/PMID pairs in outcome tables against the cited References entry."""
    refs = source_references_text(blocks)
    ref_by_pmid: dict[str, str] = {}
    for match in re.finditer(r"(?m)^\s*\[(\d+)\]\s*(.*?)(?=^\s*\[\d+\]\s|\Z)", refs, re.S):
        body = match.group(2)
        pmids = re.findall(r"\bPMID\s*:?[ \t]*(\d+)\b", body, re.I)
        dois = re.findall(r"\bDOI\s*:?[ \t]*(10\.\d{4,9}/[^\s;,]+)", body, re.I)
        for pmid in pmids:
            if dois:
                ref_by_pmid[pmid] = dois[0].rstrip(".,)")
    errors = []
    for block in blocks:
        if block.kind != "table" or not block.value:
            continue
        headers = block.value[0]
        pmid_idx = _header_index(headers, ("pmid", "publicationid"))
        if pmid_idx is None:
            continue
        for row_number, row in enumerate(block.value[1:], 1):
            cell = row[pmid_idx]
            pmids = re.findall(r"\b(?:PMID\s*:?[ \t]*)?(\d{7,8})\b", cell, re.I)
            doi_match = re.search(r"\b10\.\d{4,9}/[^\s;,|]+", cell, re.I)
            if doi_match:
                table_doi = doi_match.group(0).rstrip(".,)")
                for pmid in pmids:
                    ref_doi = ref_by_pmid.get(pmid)
                    if ref_doi and table_doi.casefold() != ref_doi.casefold():
                        errors.append(f"Table PMID {pmid} DOI {table_doi} conflicts with References DOI {ref_doi}")
    return errors


def validate_source(blocks: list[Block], source_path: Path, repo_root: Path) -> dict[str, Any]:
    image_blocks = [b for b in blocks if b.kind == "image"]
    by_name = {Path(b.value).name: b for b in image_blocks}
    figure_errors = []
    missing_core = sorted(CORE_FIGURES - set(by_name))
    if missing_core: figure_errors.append(f"Required figure references missing: {missing_core}")
    missing_additional = sorted(ADDITIONAL_REQUIRED_FIGURES - set(by_name))
    if missing_additional: figure_errors.append(f"Required current-evidence figure references missing: {missing_additional}")
    invalid_images = []
    for block in image_blocks:
        try: resolve_image(block.value, source_path, repo_root)
        except FileNotFoundError: invalid_images.append(block.value)
        if not block.extra.strip(): invalid_images.append(f"missing caption: {block.value}")
    # Current EPA/co-exposure figures must retain their model and evidence limits
    # in the caption so the image cannot be detached from its interpretation.
    caption_requirements = {
        "ao402_mixture_cyp_ao402_hypothesis_v1.png": (("ao402", "unverified"), r"\b(?:mouse|mice)\b"),
        "ao402_rat_age_cyp_ces_metabolism_v1.png": (("rat", "49916405", "sd", "cyp", "ces"), None),
    }
    for name, (required_terms, model_pattern) in caption_requirements.items():
        block = by_name.get(name)
        if block:
            caption_text = plain(block.extra or "").casefold()
            missing_terms = [term for term in required_terms if term not in caption_text]
            if model_pattern and not re.search(model_pattern, caption_text): missing_terms.append("mouse/mice")
            if missing_terms:
                figure_errors.append(f"{name} caption must identify model/source and limits; missing terms: {missing_terms}")
    # Validate explicit source labels when supplied. The renderer assigns
    # sequential Figure N labels to unnumbered Markdown image captions.
    figure_numbers = []
    for block in image_blocks:
        match = re.match(r"^\s*Figure\s+(\d+)\s*\.", plain(block.extra or ""), re.I)
        if match:
            figure_numbers.append(int(match.group(1)))
    if figure_numbers and figure_numbers != list(range(1, len(figure_numbers) + 1)):
        figure_errors.append(f"Figure numbering must be sequential from 1: {figure_numbers}")
    if invalid_images: figure_errors.append(f"Missing image files or captions: {invalid_images}")

    table_results = validate_required_tables(blocks)
    table_errors = [f"{name}: missing {', '.join(info['missing'])}" for name, info in table_results.items() if info["missing"]]
    table_errors.extend(validate_table_doi_consistency(blocks))

    ref_text = source_references_text(blocks)
    ref_without_urls = re.sub(r"https?://[^\s<>]+", "", ref_text, flags=re.I)
    internal_refs = re.findall(r"(?i)(?:\b(?:data|experiment|skill|report)/[\w./-]+|\bREADME\.md\b|\brequirements\.txt\b|\bbuild_(?:report(?:_v2)?|pdf)\.py\b)", ref_without_urls)
    reference_errors = []
    if not ref_text.strip(): reference_errors.append("A References section is missing or empty")
    if internal_refs: reference_errors.append(f"Internal repository files are listed in References: {sorted(set(internal_refs))}")
    # Numbered citation keys are short (e.g. [1], [2,3]); 7-8 digit PubMed IDs
    # in square brackets are not bibliography numbers and receive a separate
    # actionable diagnostic below.
    ref_numbers = {int(n) for n in re.findall(r"(?m)^\s*\[(\d+)\]", ref_text)}
    cited_numbers: set[int] = set()
    bracketed_record_ids: set[str] = set()
    for block in blocks:
        if block.kind == "heading" and plain(block.value).strip().lower() == "references":
            break
        content = str(block.value) if block.kind in ("paragraph", "heading", "code") else " ".join(
            cell for row in block.value for cell in row) if block.kind == "table" else " ".join(block.value) if block.kind == "list" else str(block.extra or "") if block.kind == "image" else ""
        plain_content = plain(content)
        for group in re.findall(r"\[(\d{1,3}(?:\s*[,;]\s*\d{1,3})*)\]", plain_content):
            cited_numbers.update(int(n) for n in re.findall(r"\d+", group))
        for group in re.findall(r"\[(\d{4,9}(?:\s*[,;]\s*\d{4,9})*)\]", plain_content):
            bracketed_record_ids.update(re.findall(r"\d{4,9}", group))
    missing_citations = sorted(cited_numbers - ref_numbers)
    if missing_citations:
        reference_errors.append(f"In-text citation numbers missing from References: {missing_citations}")
    if bracketed_record_ids:
        reference_errors.append(
            "Bracketed record IDs are not numbered in-text citations; replace them with matching reference numbers: "
            f"{sorted(bracketed_record_ids)}")
    duplicate_ref_numbers = sorted(n for n, count in __import__("collections").Counter(
        int(x) for x in re.findall(r"(?m)^\s*\[(\d+)\]", ref_text)).items() if count > 1)
    if duplicate_ref_numbers:
        reference_errors.append(f"Duplicate numbered References entries: {duplicate_ref_numbers}")
    ref_entries = list(re.finditer(r"(?m)^\s*\[(\d+)\]\s*(.*?)(?=^\s*\[\d+\]\s|\Z)", ref_text, re.S))
    reference_link_issues = []
    for entry in ref_entries:
        number, body = entry.group(1), entry.group(2)
        urls = [clean_link_url(u)[0] for u in re.findall(r"https?://[^\s<>]+", body, re.I)]
        pmid = re.search(r"\bPMID\s*:?\s*(\d+)\b", body, re.I)
        doi = re.search(r"\bDOI\s*:?\s*(10\.\d{4,9}/[^\s;,]+)", body, re.I)
        if not urls:
            reference_link_issues.append(f"[{number}] has no external clickable/source URL")
            continue
        if pmid and not any(f"pubmed.ncbi.nlm.nih.gov/{pmid.group(1)}" in u.lower() for u in urls):
            doi_url_matches = bool(doi and any(doi.group(1).lower() in u.lower() for u in urls))
            if not doi_url_matches:
                reference_link_issues.append(f"[{number}] PMID does not match a linked PubMed/DOI record")
        if doi and any("doi.org/" in u.lower() for u in urls):
            if not any(doi.group(1).lower() in u.lower() for u in urls if "doi.org/" in u.lower()):
                if not pmid or not any(f"pubmed.ncbi.nlm.nih.gov/{pmid.group(1)}" in u.lower() for u in urls):
                    reference_link_issues.append(f"[{number}] DOI does not match its DOI link")
    if reference_link_issues:
        reference_errors.extend(reference_link_issues)
    pre_reference_text = "\n".join(
        str(b.value) for b in blocks
        if b.kind in ("paragraph", "heading") and not (b.kind == "heading" and plain(b.value).strip().lower() == "references")
    ).split("## References", 1)[0]
    pair_rationale_repeats = len(re.findall(
        r"Deltamethrin\s*\+\s*PBO\s+is\s+the\s+prespecified\s+(?:\*\*)?comparison pair",
        plain(pre_reference_text), re.I))
    if pair_rationale_repeats > 1:
        reference_errors.append(f"Prespecified-pair rationale lead sentence is repeated {pair_rationale_repeats} times")
    rationale_variants = len(re.findall(
        r"(?:comparison\s+is\s+motivated\s+by|follow-up\s+value\s+comes\s+from)",
        plain(pre_reference_text), re.I))
    if rationale_variants > 1:
        reference_errors.append(f"Candidate-pair selection rationale is repeated in {rationale_variants} separate formulations")

    # Validate explicit repository file paths anywhere in the manuscript. Data
    # files used as evidence must also be in the declared GitHub subset.
    all_text = "\n".join(
        [*(str(b.value) for b in blocks if b.kind in ("paragraph", "heading", "code")),
         *(cell for b in blocks if b.kind == "table" for row in b.value for cell in row),
         *(str(b.value) for b in blocks if b.kind == "image")]
    )
    # Writing instructions belong in the Skill, never in submitted report prose.
    directive_patterns = [
        r"\bState one falsifiable\b", r"\bDo not generalize\b",
        r"\bUse numbered in-text citations\b", r"\bThe final report must\b",
        r"\bwrite the final report\b", r"\bmust produce the research report\b",
        r"\b(?:the|this)\s+(?:qa|validator|preflight)\s+(?:requires?|expects?)\b",
        r"\b(?:this|table\s+\d+)\s+(?:is|was)\s+included\s+because\b",
        r"\bkeep\s+pbo\s+epidemiology\s+observational\s+and\s+non[- ]causal\b",
    ]
    directive_hits = [pattern for pattern in directive_patterns if re.search(pattern, plain(all_text), re.I)]
    if directive_hits:
        reference_errors.append(f"Authoring instruction text detected in report content: {directive_hits}")
    spelling_hits = sorted(set(re.findall(r"(?i)\bDelatamethrin\b", plain(all_text))))
    if spelling_hits:
        reference_errors.append("Known chemical-name misspelling detected: Delatamethrin")
    path_text = re.sub(r"https?://[^\s<>]+", "", all_text, flags=re.I)
    path_refs = sorted(set(x.rstrip(".,;:)") for x in re.findall(
        r"(?i)(?:data|experiment|skill|report)/[A-Za-z0-9_./-]+\.(?:csv|tsv|xlsx?|json|md|py|ps1|png|pdf|svg|docx|txt)",
        path_text)))
    bad_paths = []
    manifest_states: dict[str, str] = {}
    manifest_path = repo_root / "data" / "submission_manifest_2026-11-23.csv"
    if manifest_path.is_file():
        with manifest_path.open(encoding="utf-8-sig", newline="") as f:
            manifest_states = {row.get("path", "").replace("\\", "/"): row.get("github_status", "")
                               for row in csv.DictReader(f)}
    for raw_path in path_refs:
        if raw_path == "data/submission_manifest_2026-11-23.csv":
            continue  # the manifest documents the allowlist but is not self-listed
        if raw_path in {
            "report/generated/ao402_comparative_evidence_report.docx",
            "report/generated/ao402_comparative_evidence_report.pdf",
            "report/generated/ao402_report_qa.json",
        }:
            continue  # expected output destinations need not pre-exist
        path = repo_root / raw_path
        if not path.is_file():
            bad_paths.append(f"missing: {raw_path}")
        elif raw_path.startswith(("data/", "experiment/")) and manifest_states.get(raw_path) != "include":
            bad_paths.append(f"not included in submission manifest: {raw_path}")
    if bad_paths: reference_errors.append(f"Invalid or non-submitted repository paths: {bad_paths}")

    current_evidence = validate_latest_evidence_coverage(blocks)
    if current_evidence["missing"]:
        reference_errors.append("Latest evidence coverage failed: " + "; ".join(current_evidence["missing"]))

    return {
        "figures": {
            "source_count": len(image_blocks),
            "core_missing": missing_core,
            "additional_required_missing": missing_additional,
            "invalid_paths_or_captions": invalid_images,
            "errors": figure_errors,
        },
        "required_tables": table_results,
        "latest_evidence_coverage": current_evidence,
        "table_errors": table_errors,
        "reference_errors": reference_errors,
        "repository_paths": {"checked": path_refs, "invalid": bad_paths},
    }


def render_docx(blocks: list[Block], source_path: Path, repo_root: Path, output: Path, source_hash: str) -> None:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(.65); sec.bottom_margin = Inches(.65)
    sec.left_margin = Inches(.55); sec.right_margin = Inches(.55)
    normal = doc.styles["Normal"]; normal.font.name = "Arial"; normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(5)
    for name, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
        st = doc.styles[name]; st.font.name = "Arial"; st.font.size = Pt(size); st.font.bold = True
        st.font.color.rgb = RGBColor(31, 56, 100); st.paragraph_format.keep_with_next = True
    figure_number = 0
    for block in blocks:
        if block.kind == "heading":
            p = doc.add_paragraph(style=f"Heading {min(block.extra, 3)}"); docx_inline(p, block.value)
        elif block.kind == "paragraph":
            p = doc.add_paragraph(); docx_inline(p, block.value)
        elif block.kind == "list":
            for item in block.value:
                p = doc.add_paragraph(style="List Bullet"); docx_inline(p, item)
        elif block.kind == "code":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(.18)
            p.paragraph_format.right_indent = Inches(.08)
            p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.keep_together = True
            r = p.add_run(block.value); r.font.name = "Consolas"; r.font.size = Pt(8.5)
            shade = OxmlElement("w:shd"); shade.set(qn("w:fill"), "F2F2F2"); p._p.get_or_add_pPr().append(shade)
        elif block.kind == "table":
            rows = block.value
            table = doc.add_table(rows=1, cols=len(rows[0])); table.style = "Light Shading Accent 1"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER; table.autofit = False
            available_in = (sec.page_width - sec.left_margin - sec.right_margin) / 914400
            col_scores = table_column_weights(rows[0])
            score_total = sum(col_scores)
            for col_idx, score in enumerate(col_scores):
                table.columns[col_idx].width = Inches(available_in * score / score_total)
            for idx, row in enumerate(rows):
                cells_ = table.rows[0].cells if idx == 0 else table.add_row().cells
                for col_idx, (cell, value) in enumerate(zip(cells_, row)):
                    cell.width = Inches(available_in * col_scores[col_idx] / score_total)
                    cell.text = ""
                    p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
                    docx_inline(p, protect_numeric_table_cell(table_display_value(value, rows[0][col_idx]), rows[0][col_idx]))
                    if re.search(r"\b(?:sid|aid|ac50)\b", str(rows[0][col_idx]), re.I):
                        nowrap = OxmlElement("w:noWrap"); cell._tc.get_or_add_tcPr().append(nowrap)
                    for run in p.runs: run.font.size = Pt(8.5)
                    if idx == 0:
                        for run in p.runs: run.bold = True
                        shade = OxmlElement("w:shd"); shade.set(qn("w:fill"), "D9E1F2"); cell._tc.get_or_add_tcPr().append(shade)
            trpr = table.rows[0]._tr.get_or_add_trPr(); repeat = OxmlElement("w:tblHeader"); repeat.set(qn("w:val"), "true"); trpr.append(repeat)
            doc.add_paragraph().paragraph_format.space_after = Pt(1)
        elif block.kind == "image":
            figure_number += 1
            path = resolve_image(block.value, source_path, repo_root)
            from PIL import Image as PILImage
            with PILImage.open(path) as im: iw, ih = im.size
            # Fit inline figures inside the printable area on the active Word page.
            max_w = (sec.page_width - sec.left_margin - sec.right_margin) / 914400
            max_h = (sec.page_height - sec.top_margin - sec.bottom_margin - Inches(.55)) / 914400
            scale = min(max_w / iw, max_h / ih, 1.0)
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = bool(block.extra)
            p.add_run().add_picture(str(path), width=Inches(iw * scale), height=Inches(ih * scale))
            if block.extra:
                caption = doc.add_paragraph(); caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption.paragraph_format.keep_together = True
                caption_text = numbered_figure_caption(block.extra, figure_number)
                r = caption.add_run(caption_text); r.italic = True; r.font.size = Pt(9)
        elif block.kind == "rule":
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
    doc.core_properties.title = "AO402 comparative evidence report"
    doc.core_properties.author = "Solar Pro 4"
    doc.core_properties.identifier = f"source-sha256:{source_hash}"
    doc.core_properties.keywords = f"tables:{sum(b.kind == 'table' for b in blocks)};figures:{sum(b.kind == 'image' for b in blocks)}"
    doc.save(output)


def render_pdf(blocks: list[Block], source_path: Path, repo_root: Path, output: Path, source_hash: str) -> None:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                    SimpleDocTemplate, Spacer, Table, TableStyle)

    page_w, page_h = A4
    left = right = 12 * mm; top = bottom = 16 * mm
    width = page_w - left - right
    styles = getSampleStyleSheet()
    body = ParagraphStyle("ReportBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5, leading=12, spaceAfter=5)
    heading_styles = {
        1: ParagraphStyle("R1", parent=styles["Heading1"], fontSize=15, leading=18, textColor=colors.HexColor("#1F3864"), spaceBefore=8, spaceAfter=5, keepWithNext=True),
        2: ParagraphStyle("R2", parent=styles["Heading2"], fontSize=12.5, leading=15, textColor=colors.HexColor("#2E5496"), spaceBefore=7, spaceAfter=4, keepWithNext=True),
        3: ParagraphStyle("R3", parent=styles["Heading3"], fontSize=11, leading=13, textColor=colors.HexColor("#2E5496"), spaceBefore=6, spaceAfter=3, keepWithNext=True),
    }
    code_style = ParagraphStyle("ReportCode", parent=body, fontName="Courier", fontSize=8, leading=9.2,
                                leftIndent=10, rightIndent=5, spaceBefore=2, spaceAfter=5,
                                backColor=colors.HexColor("#F2F2F2"))
    caption = ParagraphStyle("FigureCaption", parent=body, alignment=TA_CENTER, fontSize=8.5, leading=10, spaceBefore=3, spaceAfter=8)
    story = []
    figure_number = 0
    for block in blocks:
        if block.kind == "heading":
            story.append(Paragraph(escape_inline(plain(block.value)), heading_styles[min(block.extra, 3)]))
        elif block.kind == "paragraph":
            story.append(Paragraph(pdf_inline(block.value), body))
        elif block.kind == "list":
            for item in block.value:
                story.append(Paragraph("&#8226;&nbsp;&nbsp;" + pdf_inline(item), ParagraphStyle("ListItem", parent=body, leftIndent=12, firstLineIndent=-10, spaceAfter=2)))
        elif block.kind == "code":
            story.append(Preformatted(block.value, code_style, maxLineLength=96, newLineChars=""))
        elif block.kind == "table":
            raw = block.value
            head_style = ParagraphStyle("TableHead", parent=body, fontName="Helvetica-Bold", fontSize=8, leading=9, splitLongWords=0)
            cell_style = ParagraphStyle("TableCell", parent=body, fontSize=7.8, leading=9, splitLongWords=0)
            data = [[Paragraph(pdf_inline(protect_numeric_table_cell(table_display_value(v, raw[0][idx]), raw[0][idx])), head_style) for idx, v in enumerate(raw[0])]]
            for row in raw[1:]: data.append([Paragraph(pdf_inline(protect_numeric_table_cell(table_display_value(v, raw[0][idx]), raw[0][idx])), cell_style) for idx, v in enumerate(row)])
            col_scores = table_column_weights(raw[0])
            score_total = sum(col_scores)
            col_widths = [width * score / score_total for score in col_scores]
            t = Table(data, colWidths=col_widths, repeatRows=1, hAlign="CENTER", splitByRow=1)
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#888888")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E1F2")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            story.extend([t, Spacer(1, 4)])
        elif block.kind == "image":
            figure_number += 1
            path = resolve_image(block.value, source_path, repo_root)
            from PIL import Image as PILImage
            with PILImage.open(path) as im: iw, ih = im.size
            scale = min(width / iw, (page_h - top - bottom - 35 * mm) / ih, 1.0)
            img = Image(str(path), width=iw * scale, height=ih * scale, kind="proportional")
            if block.extra:
                caption_text = numbered_figure_caption(block.extra, figure_number)
                story.append(KeepTogether([img, Paragraph(escape_inline(plain(caption_text)), caption)]))
            else: story.extend([img, Spacer(1, 8)])
        elif block.kind == "rule":
            story.append(Spacer(1, 3))
    doc = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=left, rightMargin=right,
                            topMargin=top, bottomMargin=bottom, title="AO402 comparative evidence report",
                            author="Solar Pro 4", subject=f"source-sha256:{source_hash}",
                            keywords=(f"AO402 report source-sha256:{source_hash};"
                                      f"tables:{sum(b.kind == 'table' for b in blocks)};"
                                      f"figures:{sum(b.kind == 'image' for b in blocks)}"))
    doc.build(story)


def escape_inline(text: str) -> str:
    from xml.sax.saxutils import escape
    return escape(text)


def numbered_figure_caption(text: str, number: int) -> str:
    """Return a stable numbered caption without changing the Markdown source."""
    caption = plain(text or "").strip()
    if re.match(r"^Figure\s+\d+\s*\.", caption, re.I):
        return caption
    if re.fullmatch(r"Figure\s+\d+", caption, re.I):
        return f"Figure {number}."
    return f"Figure {number}. {caption}"


def pdf_inline(text: str) -> str:
    from xml.sax.saxutils import escape
    out = []
    pos = 0
    for match in inline_pattern().finditer(text):
        out.append(escape(text[pos:match.start()]))
        if match.group("link_text") is not None:
            href = escape(match.group("link_url"), {'"': "&quot;"})
            out.append(f'<link href="{href}" color="#0563C1">{escape(match.group("link_text"))}</link>')
        elif match.group("code") is not None:
            out.append(f'<font name="Courier">{escape(match.group("code"))}</font>')
        elif match.group("url") is not None:
            url, suffix = clean_link_url(match.group("url"))
            href = escape(url, {'"': "&quot;"})
            out.append(f'<link href="{href}" color="#0563C1">{escape(url)}</link>{escape(suffix)}')
        elif match.group("bold_star") is not None or match.group("bold_under") is not None:
            value = match.group("bold_star") or match.group("bold_under")
            out.append(f"<b>{escape(value)}</b>")
        else:
            value = match.group("italic_star") or match.group("italic_under")
            out.append(f"<i>{escape(value)}</i>")
        pos = match.end()
    out.append(escape(text[pos:]))
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", required=True, help="Solar Pro 4-authored Markdown source (content is not generated here)")
    ap.add_argument("--out-dir", default="report/generated", help="Output folder; defaults to a new folder that preserves existing reports")
    ap.add_argument("--overwrite", action="store_true", help="Allow replacing files in the selected output directory")
    ap.add_argument("--normalize-figure-captions", action="store_true", help="Copy existing Figure N image alt text into explicit caption paragraphs, then exit")
    ap.add_argument("--allow-noncanonical-source", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    repo = Path(__file__).resolve().parents[2]
    source_path = Path(args.source).resolve()
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute(): out_dir = repo / out_dir
    if not source_path.is_file(): ap.error(f"Source Markdown not found: {source_path}")
    canonical_source = (repo / "report" / "ao402_report_source.md").resolve()
    if args.normalize_figure_captions:
        try:
            return normalize_canonical_source(source_path)
        except (OSError, UnicodeError, ValueError) as exc:
            ap.error(str(exc))
    if source_path != canonical_source and not args.allow_noncanonical_source:
        ap.error(f"Report builds must use the current canonical source {canonical_source}; archived/older manuscripts cannot be rendered directly")
    source_bytes = source_path.read_bytes()
    source_text = source_bytes.decode("utf-8-sig")
    blocks = parse_markdown(source_text)
    if not blocks: ap.error("Report source is empty")
    source_snapshot = out_dir / "ao402_report_source.md"
    outputs = [out_dir / "ao402_comparative_evidence_report.docx", out_dir / "ao402_comparative_evidence_report.pdf"]
    qa_path = out_dir / "ao402_report_qa.json"
    if not args.overwrite and (out_dir.exists() or any(p.exists() for p in [source_snapshot, *outputs, qa_path])):
        ap.error(f"Output already exists; choose a new --out-dir or pass --overwrite: {out_dir}")
    source_check = validate_source(blocks, source_path, repo)
    source_errors = [*source_check["figures"]["errors"], *source_check["table_errors"], *source_check["reference_errors"]]
    if source_errors:
        print(json.dumps({"status": "FAIL", "phase": "source_preflight", "errors": source_errors}, indent=2), file=sys.stderr)
        return 2
    digest = hashlib.sha256(source_bytes).hexdigest()
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ao402-report-build-", dir=out_dir.parent) as temp_name:
        stage = Path(temp_name)
        staged_outputs = [stage / p.name for p in outputs]
        staged_source = stage / source_snapshot.name
        staged_qa = stage / qa_path.name
        shutil.copy2(source_path, staged_source)
        if staged_source.read_bytes() != source_bytes:
            raise RuntimeError("Source changed while the run-specific Markdown snapshot was being staged")
        render_docx(blocks, source_path, repo, staged_outputs[0], digest)
        render_pdf(blocks, source_path, repo, staged_outputs[1], digest)
        if source_path.read_bytes() != source_bytes:
            raise RuntimeError("Source Markdown changed during rendering; staged outputs were discarded")
        qa_script = Path(__file__).with_name("qa_report.py")
        qa = subprocess.run([sys.executable, str(qa_script), "--source", str(source_path), "--docx", str(staged_outputs[0]),
                             "--pdf", str(staged_outputs[1]), "--json", str(staged_qa),
                             "--source-snapshot", str(staged_source),
                             *( ["--allow-noncanonical-source"] if args.allow_noncanonical_source else [] )], check=False)
        if qa.returncode:
            print("Generated outputs failed QA; staged files were discarded and no final outputs were changed.", file=sys.stderr)
            return qa.returncode
        if source_path.read_bytes() != source_bytes or staged_source.read_bytes() != source_bytes:
            raise RuntimeError("Source or archived snapshot changed before publish; staged outputs were discarded")
        out_dir.mkdir(parents=True, exist_ok=True)
        if source_snapshot.exists() and not args.overwrite:
            raise FileExistsError(f"Refusing to replace existing source snapshot: {source_snapshot}")
        shutil.copy2(staged_source, source_snapshot)
        for staged, final in zip(staged_outputs, outputs):
            if final.exists() and not args.overwrite:
                raise FileExistsError(f"Refusing to replace existing output: {final}")
            shutil.copy2(staged, final)
        if qa_path.exists() and not args.overwrite:
            raise FileExistsError(f"Refusing to replace existing QA record: {qa_path}")
        shutil.copy2(staged_qa, qa_path)
    print(f"Source SHA-256: {digest}")
    print(f"Source snapshot: {source_snapshot.relative_to(repo) if source_snapshot.is_relative_to(repo) else source_snapshot}")
    for p in outputs: print(f"Created: {p.relative_to(repo) if p.is_relative_to(repo) else p}")
    print(f"QA record: {qa_path.relative_to(repo) if qa_path.is_relative_to(repo) else qa_path}")
    return 0


if __name__ == "__main__":
    try: raise SystemExit(main())
    except Exception as exc:
        print(f"report build failed: {exc}", file=sys.stderr)
        raise
