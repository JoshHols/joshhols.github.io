#!/Users/joshuaholstein/Documents/02_Coding/03_Tools/paper-library/.venv/bin/python
"""Synchronize academicpages `_publications/*.md` with `02_Publications.md` and `paper-library`.

Sources of truth (read-only):
  1. The user's `paper-library` via its MCP tool functions (`list_papers`, `get_bibtex`).
  2. The Obsidian status note (`02_Publications.md`).

By default, runs in `--dry-run` mode, prints a summary and unified diffs, and
modifies nothing until `--confirm` (interactive prompt) or `--apply` is given.
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import html
import os
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULT_REPO_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OBSIDIAN_NOTE = Path(
    "/Users/joshuaholstein/Documents/00_Privat/Harness/Claude Harness/02_Publications.md"
)
DEFAULT_PAPERLIB_HOME = Path("/Users/joshuaholstein/Documents/03_Forschung/PaperLibrary")
DEFAULT_PAPERLIB_SRC = Path("/Users/joshuaholstein/Documents/02_Coding/03_Tools/paper-library/src")

_DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
_ARXIV_RE = re.compile(r"(?:arxiv(?:\s*preprint)?[:\s/]+)(\d{4}\.\d{4,5})", re.I)
_MD_LINK_RE = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
_TRAILING_AUTHORS_RE = re.compile(
    r"\s*\([^)]*(?:Holstein|Spitzer|Satzger|Kühl|Kuehl|Vössing|Voessing|Schemmer|"
    r"Müller|Mueller|Fassnacht|Diener|Schäfer|Schaefer|Förster|Foerster)[^)]*\)\s*$"
)
_MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}
_JOURNAL_HINTS = (
    "transactions on", "journal", "electronic markets", "proc. acm",
    "proceedings of the acm", "business & information systems engineering", "bise",
    "pacmhci", "tochi", "ijhci", "ejis", "acm tiis",
)
_PREPRINT_HINTS = ("arxiv", "preprint", "working paper")
_NON_PUBLIC_STATUS_HINTS = (
    "2nd revision", "1st revision", "revision", "r&r", "under review",
    "preregistered", "in analysis", "in development", "data collection",
    "visualization in progress", "in progress", "draft",
)


def _load_paperlib(paperlib_home: Path, paperlib_src: Path):
    """Import `paperlib` MCP tools and BibTeX helpers cleanly."""
    os.environ.setdefault("PAPERLIB_HOME", str(paperlib_home))
    src_str = str(paperlib_src)
    if src_str not in sys.path:
        sys.path.insert(0, src_str)
    from paperlib.bibtex import clean_latex, parse_entries  # type: ignore
    from paperlib.mcp_server import get_bibtex, list_papers  # type: ignore

    return list_papers, get_bibtex, parse_entries, clean_latex


def extract_doi(text: str | None) -> str:
    """Extract and normalize a DOI string (e.g. `10.1145/3710999`), or `""`."""
    if not text:
        return ""
    m = _DOI_RE.search(text)
    if not m:
        return ""
    doi = m.group(0).rstrip(".,;)]'\"")
    if doi.lower().endswith(".pdf"):
        doi = doi[:-4]
    return doi.lower()


def extract_arxiv_id(text: str | None) -> str:
    """Extract an arXiv identifier like `2610.19991`, or `""`."""
    if not text:
        return ""
    m = _ARXIV_RE.search(text)
    if m:
        return m.group(1)
    m = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", text, re.I)
    return m.group(1) if m else ""


def strip_trailing_authors(title: str) -> tuple[str, list[str]]:
    """Strip `(Author1, Author2, ...)` suffix from Obsidian table titles."""
    m = _TRAILING_AUTHORS_RE.search(title)
    if not m:
        return title.strip(), []
    authors_raw = m.group(0).strip()[1:-1]
    clean_title = title[:m.start()].strip()
    authors = [a.strip().rstrip("*") for a in authors_raw.split(",") if a.strip()]
    return clean_title, authors


def normalize_title(title: str, clean_latex_fn=None) -> str:
    """Normalize a paper title for fuzzy-safe deterministic matching."""
    t, _ = strip_trailing_authors(title)
    if clean_latex_fn is not None:
        t = clean_latex_fn(t)
    t = html.unescape(t)
    t = re.sub(r"-\s+", "", t)  # repair "Inter- Organizational"
    t = re.sub(r"[-–—'’‘`]", "", t)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def titles_match(t1: str, t2: str, clean_latex_fn=None) -> bool:
    """Return True when two titles refer to the same publication."""
    n1 = normalize_title(t1, clean_latex_fn)
    n2 = normalize_title(t2, clean_latex_fn)
    if not n1 or not n2:
        return False
    if n1 == n2:
        return True
    # Compare main title before subtitle separator (`:` or `–`/`—`), requiring strong token overlap.
    split_re = re.compile(r"\s*[:–—]\s*")
    head1 = normalize_title(split_re.split(strip_trailing_authors(t1)[0], maxsplit=1)[0], clean_latex_fn)
    head2 = normalize_title(split_re.split(strip_trailing_authors(t2)[0], maxsplit=1)[0], clean_latex_fn)
    if head1 and head1 == head2 and len(head1) >= 20:
        toks1, toks2 = set(n1.split()), set(n2.split())
        smaller = min(len(toks1), len(toks2))
        if smaller > 0 and (len(toks1 & toks2) / smaller) >= 0.85:
            return True
    return False


def is_joshua_holstein(authors: list[str]) -> bool:
    """Return True iff `Joshua Holstein` (not merely `Kenneth Holstein`) is an author."""
    for a in authors:
        low = unicodedata.normalize("NFKD", a).encode("ascii", "ignore").decode().lower()
        if "holstein" not in low:
            continue
        if "," in low:
            last, first = [p.strip() for p in low.split(",", 1)]
            if last == "holstein" and (first.startswith("joshua") or re.fullmatch(r"j\.?", first)):
                return True
        elif "joshua holstein" in low or re.search(r"\bj\.?\s+holstein\b", low):
            return True
    return False


def format_authors_citation(authors: list[str]) -> str:
    """Format a list of author names into `Last, F., Last2, F.` style."""
    formatted: list[str] = []
    for raw in authors:
        name = raw.replace("*", "").strip()
        if not name:
            continue
        if "," in name:
            last, first = [p.strip() for p in name.split(",", 1)]
            initials = " ".join(f"{part[0]}." for part in first.split() if part)
            formatted.append(f"{last}, {initials}".strip())
        else:
            parts = name.split()
            if len(parts) == 1:
                formatted.append(parts[0])
            elif len(parts[-1]) <= 2 and parts[-1].endswith(".") or (
                len(parts[-1]) == 1 and parts[-1].isalpha()
            ):
                # Handles `Sun W.` style in Obsidian notes
                last = " ".join(parts[:-1])
                initial = parts[-1].rstrip(".") + "."
                formatted.append(f"{last}, {initial}")
            else:
                # Plain `First Last` -> `Last, F.`
                first_parts, last = parts[:-1], parts[-1]
                initials = " ".join(f"{p[0]}." for p in first_parts if p)
                formatted.append(f"{last}, {initials}".strip())
    return ", ".join(formatted)


def classify_status(outlet: str, status_text: str) -> str:
    """Map Obsidian outlet/status strings into `published`, `preprint`, or `non_public`."""
    combined = f"{outlet} {status_text}".lower()
    if any(h in combined for h in _PREPRINT_HINTS) and "published" not in combined:
        return "preprint"
    if any(h in combined for h in _NON_PUBLIC_STATUS_HINTS):
        return "non_public"
    if any(h in combined for h in ("published", "forthcoming", "accepted")):
        return "published"
    if outlet.strip() and outlet.strip() not in ("TBD", "—", "-"):
        return "published"
    return "non_public"


def infer_category(
    status: str,
    venue: str,
    entry_type: str = "",
) -> str:
    """Determine academicpages `category` (`preprints`, `manuscripts`, or `conferences`)."""
    v_low = html.unescape(venue).lower()
    if status == "preprint" or any(h in v_low for h in _PREPRINT_HINTS):
        return "preprints"
    if entry_type == "article" or any(h in v_low for h in _JOURNAL_HINTS):
        return "manuscripts"
    return "conferences"


def slugify(text: str, max_len: int = 40) -> str:
    """Create a filesystem/URL-safe lowercase underscore slug."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]+", ascii_text.lower())
    stop = {"a", "an", "the", "of", "in", "on", "for", "and", "to", "with", "how", "from"}
    kept = [w for w in words if w not in stop] or words
    slug = "_".join(kept[:4])
    return slug[:max_len].strip("_")


@dataclass
class SourceRecord:
    """Merged publication record from `02_Publications.md` and/or `paper-library`."""

    title: str
    status: str  # `published`, `preprint`, or `non_public`
    raw_status: str = ""
    outlet: str = ""
    year: str = ""
    date: str = ""
    url: str = ""
    doi: str = ""
    arxiv_id: str = ""
    authors: list[str] = field(default_factory=list)
    citekey: str = ""
    entry_type: str = ""
    raw_bibtex: str = ""
    bib_fields: dict[str, str] = field(default_factory=dict)
    sources: list[str] = field(default_factory=list)

    def matches(self, other_title: str, other_doi: str = "", other_arxiv: str = "", clean_latex_fn=None) -> bool:
        if self.doi and other_doi and self.doi == other_doi:
            return True
        if self.arxiv_id and other_arxiv and self.arxiv_id == other_arxiv:
            return True
        return titles_match(self.title, other_title, clean_latex_fn)


def _split_md_row(line: str) -> list[str]:
    stripped = line.strip().strip("|")
    return [cell.strip() for cell in stripped.split("|")]


def _parse_markdown_tables(lines: list[str]) -> list[dict[str, str]]:
    """Parse all pipe-delimited Markdown tables in `lines` into lists of row dicts."""
    rows: list[dict[str, str]] = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and lines[i + 1].lstrip().startswith("|"):
            sep_cells = _split_md_row(lines[i + 1])
            if sep_cells and all(re.fullmatch(r":?-{2,}:?", c) for c in sep_cells if c):
                headers = _split_md_row(lines[i])
                i += 2
                while i < len(lines) and lines[i].lstrip().startswith("|"):
                    cells = _split_md_row(lines[i])
                    if len(cells) < len(headers):
                        cells += [""] * (len(headers) - len(cells))
                    rows.append(dict(zip(headers, cells[: len(headers)])))
                    i += 1
                continue
        i += 1
    return rows


def parse_obsidian_note(note_path: Path, clean_latex_fn=None) -> list[SourceRecord]:
    """Parse publication tables and metadata annotations from `02_Publications.md`."""
    text = note_path.read_text(encoding="utf-8")
    sections: dict[str, list[str]] = {}
    current = "_preamble"
    sections[current] = []
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        else:
            sections[current].append(line)

    records: list[SourceRecord] = []

    # 1. Dissertation Papers table + supplemental author/DOI lines
    diss_lines = next((v for k, v in sections.items() if "dissertation papers" in k.lower()), [])
    diss_authors: dict[str, list[str]] = {}
    diss_dois: dict[str, str] = {}
    for line in diss_lines:
        m_auth = re.match(r"^\*\*Authors on ([^:]+):\*\*\s*(.+)$", line.strip())
        if m_auth:
            key = m_auth.group(1).strip().lower()
            diss_authors[key] = [a.strip().rstrip("*") for a in m_auth.group(2).split(",") if a.strip()]
        m_doi = re.match(r"^-\s*([^:]+):\s*(https?://\S+)", line.strip())
        if m_doi:
            diss_dois[m_doi.group(1).strip().lower()] = m_doi.group(2).strip()

    for row in _parse_markdown_tables(diss_lines):
        raw_title = row.get("Title", "").strip()
        if not raw_title or raw_title.upper() == "TBD":
            continue
        short_name = row.get("Short name", "").strip()
        outlet = row.get("Outlet", "").strip()
        status_txt = row.get("Status", "").strip()
        year_m = re.search(r"(20\d{2})", f"{outlet} {status_txt}")
        year = year_m.group(1) if year_m else ""
        url = ""
        doi = ""
        for k, v in diss_dois.items():
            if k in short_name.lower() or k in outlet.lower():
                url = v
                doi = extract_doi(v)
                break
        authors: list[str] = []
        for k, v in diss_authors.items():
            if k in short_name.lower():
                authors = v
                break
        records.append(
            SourceRecord(
                title=raw_title,
                status=classify_status(outlet, status_txt),
                raw_status=status_txt,
                outlet=outlet,
                year=year,
                url=url,
                doi=doi,
                authors=authors,
                sources=["02_Publications.md (Dissertation)"],
            )
        )

    # 2. Related Publications table
    rel_lines = next((v for k, v in sections.items() if "related publications" in k.lower()), [])
    for row in _parse_markdown_tables(rel_lines):
        raw_title = row.get("Title", "").strip()
        if not raw_title or raw_title.upper() == "TBD":
            continue
        title, note_authors = strip_trailing_authors(raw_title)
        outlet = re.sub(r"\*+", "", row.get("Outlet", "")).strip()
        year = row.get("Year", "").strip()
        doi_cell = row.get("DOI / URL", "").strip()
        m_link = _MD_LINK_RE.search(doi_cell)
        url = m_link.group(2) if m_link else ""
        doi = extract_doi(url or doi_cell)
        arxiv_id = extract_arxiv_id(url or doi_cell)
        records.append(
            SourceRecord(
                title=title,
                status=classify_status(outlet, "Published"),
                raw_status="Preprint" if "arxiv" in outlet.lower() else "Published",
                outlet=outlet,
                year=year,
                url=url,
                doi=doi,
                arxiv_id=arxiv_id,
                authors=note_authors,
                sources=["02_Publications.md (Related)"],
            )
        )

    # 3. Papers Under Development / Submitted table
    dev_lines = next((v for k, v in sections.items() if "papers under development" in k.lower()), [])
    for row in _parse_markdown_tables(dev_lines):
        raw_title = row.get("Title", "").strip()
        if not raw_title or raw_title.upper() == "TBD":
            continue
        title, note_authors = strip_trailing_authors(raw_title)
        target = re.sub(r"~~[^~]+~~", "", row.get("Target outlet", "")).replace("*", "").strip()
        status_txt = row.get("Status", "").strip()
        status = classify_status(target, f"{target} {status_txt}")
        arxiv_id = extract_arxiv_id(status_txt)
        url = f"https://arxiv.org/pdf/{arxiv_id}" if arxiv_id else ""
        date = ""
        m_de_date = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", status_txt)
        if m_de_date:
            date = f"{m_de_date.group(3)}-{m_de_date.group(2)}-{m_de_date.group(1)}"
        year_m = re.search(r"(20\d{2})", f"{date} {target} {status_txt}")
        year = year_m.group(1) if year_m else ""
        rec = SourceRecord(
            title=title,
            status=status,
            raw_status=f"{target} / {status_txt}".strip(" /"),
            outlet=target,
            year=year,
            date=date,
            url=url,
            arxiv_id=arxiv_id,
            authors=note_authors,
            sources=["02_Publications.md (Active/Submitted)"],
        )
        # Deduplicate against earlier Obsidian tables (e.g., FAccT 2026 appears in both Related and Active)
        existing = next(
            (r for r in records if r.matches(rec.title, rec.doi, rec.arxiv_id, clean_latex_fn)),
            None,
        )
        if existing:
            if not existing.authors and rec.authors:
                existing.authors = rec.authors
            if not existing.arxiv_id and rec.arxiv_id:
                existing.arxiv_id = rec.arxiv_id
            if not existing.date and rec.date:
                existing.date = rec.date
            existing.sources.extend(rec.sources)
        else:
            records.append(rec)

    return records


def fetch_paperlib_records(
    list_papers_fn, get_bibtex_fn, parse_entries_fn, clean_latex_fn
) -> list[SourceRecord]:
    """Query `paper-library` MCP tools for Joshua Holstein's BibTeX entries verbatim."""
    all_rows = list_papers_fn()
    candidate_keys = [
        r["citekey"] for r in all_rows if "holstein" in (r.get("authors") or "").lower()
    ]
    if not candidate_keys:
        return []
    res = get_bibtex_fn(citekeys=candidate_keys)
    if res.get("missing"):
        raise RuntimeError(f"paper-library get_bibtex reported missing keys: {res['missing']}")

    entries = parse_entries_fn(res["bibtex"])
    records: list[SourceRecord] = []
    for entry in entries:
        if not is_joshua_holstein(entry.authors):
            continue
        fields = entry.fields
        url = fields.get("url", "").strip()
        doi = extract_doi(entry.doi or url)
        if not url and doi:
            url = f"https://doi.org/{doi}"
        month_raw = fields.get("month", "").strip().lower()
        month_num = _MONTH_MAP.get(month_raw)
        if not month_num and month_raw.isdigit() and 1 <= int(month_raw) <= 12:
            month_num = int(month_raw)
        date = f"{entry.year}-{month_num:02d}-01" if (entry.year.isdigit() and month_num) else (
            f"{entry.year}-01-01" if entry.year.isdigit() else ""
        )
        venue = entry.venue
        series = clean_latex_fn(fields.get("series", "")) if fields.get("series") else ""
        if series and series.lower() not in venue.lower():
            venue = f"{venue} ({series})" if venue else series
        records.append(
            SourceRecord(
                title=entry.title,
                status="published",
                raw_status="Published (BibTeX)",
                outlet=venue,
                year=entry.year,
                date=date,
                url=url,
                doi=doi,
                arxiv_id=extract_arxiv_id(url),
                authors=entry.authors,
                citekey=entry.citekey,
                entry_type=entry.entry_type,
                raw_bibtex=entry.raw,
                bib_fields=fields,
                sources=[f"paper-library ({entry.citekey})"],
            )
        )
    return records


def merge_sources(
    obsidian_records: list[SourceRecord],
    bib_records: list[SourceRecord],
    clean_latex_fn,
) -> list[SourceRecord]:
    """Merge Obsidian note records and paper-library BibTeX records by DOI or normalized title."""
    merged: list[SourceRecord] = list(obsidian_records)
    for bib in bib_records:
        match = next(
            (r for r in merged if r.matches(bib.title, bib.doi, bib.arxiv_id, clean_latex_fn)),
            None,
        )
        if match is None:
            merged.append(bib)
            continue
        match.citekey = bib.citekey
        match.entry_type = bib.entry_type
        match.raw_bibtex = bib.raw_bibtex
        match.bib_fields = bib.bib_fields
        if bib.authors:
            match.authors = bib.authors
        if bib.doi and not match.doi:
            match.doi = bib.doi
        if bib.url and not match.url:
            match.url = bib.url
        if bib.date:
            match.date = bib.date
        if bib.year:
            match.year = bib.year
        if bib.outlet and (not match.outlet or len(bib.outlet) > len(match.outlet)):
            match.outlet = bib.outlet
        match.sources.extend(bib.sources)
    return merged


@dataclass
class PubFile:
    """Parsed representation of an existing `_publications/*.md` file."""

    path: Path
    raw_text: str
    front_matter_raw: str
    body: str
    fm: dict[str, Any]

    @property
    def is_auto_stub(self) -> bool:
        body_no_links = _MD_LINK_RE.sub("", self.body).strip()
        return (
            self.fm.get("excerpt") == "Automatically imported publication."
            and not body_no_links
        )

    @property
    def doi(self) -> str:
        return extract_doi(
            " ".join(
                str(self.fm.get(k, "") or "")
                for k in ("paperurl", "venue", "citation")
            )
            + " "
            + self.body
        )

    @property
    def arxiv_id(self) -> str:
        return extract_arxiv_id(
            " ".join(str(self.fm.get(k, "") or "") for k in ("paperurl", "venue", "citation"))
        )


def parse_pub_file(path: Path) -> PubFile:
    """Split a Jekyll markdown file into exact front matter and exact verbatim body."""
    raw_text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?\r?\n)---\r?\n?(.*)$", raw_text, re.S)
    if not m:
        raise ValueError(f"Missing YAML front matter delimiters in {path}")
    fm_raw = m.group(1)
    body = m.group(2)
    fm = yaml.safe_load(fm_raw) or {}
    return PubFile(path=path, raw_text=raw_text, front_matter_raw=fm_raw, body=body, fm=fm)


def _yaml_single_quote(val: str) -> str:
    return "'" + val.replace("'", "''") + "'"


def _yaml_double_quote(val: str) -> str:
    escaped = val.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _format_yaml_value(key: str, val: Any) -> str:
    if key == "title":
        return _yaml_double_quote(str(val))
    if key in ("collection", "category", "permalink"):
        return str(val)
    if isinstance(val, dt.date):
        return val.isoformat()
    if key == "date":
        return str(val)
    s = str(val)
    if "\n" in s or "'" in s:
        return _yaml_double_quote(s.replace("\n", " "))
    return _yaml_single_quote(s)


def _is_quoted_scalar_open(val_lines: list[str]) -> bool:
    """Return True if a YAML single- or double-quoted scalar remains open across lines."""
    if not val_lines:
        return False
    first = val_lines[0].lstrip()
    joined = "\n".join(val_lines)
    if first.startswith("'"):
        return joined.count("'") % 2 == 1
    if first.startswith('"'):
        # Count unescaped double quotes (handling `\\"` properly)
        unescaped = re.sub(r"\\.", "", joined)
        return unescaped.count('"') % 2 == 1
    return False


def _update_front_matter_raw(fm_raw: str, updates: dict[str, Any]) -> str:
    """Update or insert YAML scalar keys while preserving unrelated lines verbatim."""
    lines = fm_raw.splitlines()
    top_key_re = re.compile(r"^([A-Za-z0-9_-]+):(?:\s|$)")
    # Identify top-level key spans (start_idx, end_idx_exclusive) including multiline scalars.
    spans: dict[str, tuple[int, int]] = {}
    key_order: list[str] = []
    i = 0
    while i < len(lines):
        m = top_key_re.match(lines[i])
        if m:
            key = m.group(1)
            after_colon = lines[i].split(":", 1)[1]
            scalar_lines = [after_colon]
            j = i + 1
            while j < len(lines):
                if not _is_quoted_scalar_open(scalar_lines) and top_key_re.match(lines[j]):
                    break
                scalar_lines.append(lines[j])
                j += 1
            spans[key] = (i, j)
            key_order.append(key)
            i = j
        else:
            i += 1

    # Replace existing keys whose value changed, from bottom to top to keep indices stable.
    for key in reversed(key_order):
        if key in updates:
            start, end = spans[key]
            new_line = f"{key}: {_format_yaml_value(key, updates[key])}"
            lines[start:end] = [new_line]

    # Insert missing keys in canonical position (preferring right after `collection` for `category`).
    missing = [k for k in updates if k not in spans]
    for key in missing:
        new_line = f"{key}: {_format_yaml_value(key, updates[key])}"
        insert_after = "collection" if key == "category" else ("venue" if key == "paperurl" else None)
        inserted = False
        if insert_after:
            for idx, ln in enumerate(lines):
                if re.match(rf"^{re.escape(insert_after)}:", ln):
                    lines.insert(idx + 1, new_line)
                    inserted = True
                    break
        if not inserted:
            lines.append(new_line)

    return "\n".join(lines) + "\n"


def _build_citation(rec: SourceRecord, venue_override: str = "") -> str:
    authors_str = format_authors_citation(rec.authors)
    year = rec.year or (rec.date[:4] if rec.date else "")
    title_clean = rec.title.rstrip(".")
    venue = venue_override or (
        f"arXiv preprint arXiv:{rec.arxiv_id}"
        if rec.status == "preprint" and rec.arxiv_id
        else rec.outlet
    )
    parts = []
    if authors_str:
        parts.append(f"{authors_str} ({year})")
    elif year:
        parts.append(f"({year})")
    parts.append(f'"{title_clean}."')
    if venue:
        parts.append(f"<i>{venue}</i>.")
    return " ".join(parts)


def _format_new_markdown(rec: SourceRecord, slug: str) -> str:
    category = infer_category(rec.status, rec.outlet, rec.entry_type)
    if rec.status == "preprint" and rec.arxiv_id:
        venue = f"arXiv Preprint (arXiv:{rec.arxiv_id})"
    elif rec.status == "preprint":
        venue = "arXiv Preprint"
    else:
        venue = rec.outlet

    date_str = rec.date or (f"{rec.year}-01-01" if rec.year else "2026-01-01")
    citation = _build_citation(rec)
    fm_lines = [
        "---",
        f"title: {_format_yaml_value('title', rec.title)}",
        "collection: publications",
        f"category: {category}",
        f"permalink: /publication/{slug}",
        f"date: {date_str}",
        f"venue: {_format_yaml_value('venue', venue)}",
    ]
    if rec.url:
        fm_lines.append(f"paperurl: {_format_yaml_value('paperurl', rec.url)}")
    fm_lines.append(f"citation: {_format_yaml_value('citation', citation)}")
    fm_lines.append("---")

    link_label = "Download preprint here" if category == "preprints" else "Download paper here"
    body_lines = [""]
    if rec.url:
        body_lines.append(f"[{link_label}]({rec.url})")
    return "\n".join(fm_lines + body_lines) + "\n"


def _cluster_existing_files(pub_files: list[PubFile], clean_latex_fn) -> list[list[PubFile]]:
    """Group existing `_publications/*.md` files representing the same publication."""
    clusters: list[list[PubFile]] = []
    for pf in pub_files:
        title = str(pf.fm.get("title", ""))
        doi = pf.doi
        arxiv = pf.arxiv_id
        placed = False
        for cluster in clusters:
            rep = cluster[0]
            rep_title = str(rep.fm.get("title", ""))
            if (
                (doi and rep.doi and doi == rep.doi)
                or (arxiv and rep.arxiv_id and arxiv == rep.arxiv_id)
                or titles_match(title, rep_title, clean_latex_fn)
            ):
                cluster.append(pf)
                placed = True
                break
        if not placed:
            clusters.append([pf])
    return clusters


def _pick_canonical(cluster: list[PubFile]) -> tuple[PubFile, list[PubFile]]:
    """Choose the hand-written canonical file in a duplicate cluster."""
    ranked = sorted(
        cluster,
        key=lambda pf: (
            0 if not pf.is_auto_stub else 1,
            -len(pf.body),
            pf.path.name,
        ),
    )
    return ranked[0], ranked[1:]


def _compute_existing_updates(
    pf: PubFile,
    rec: SourceRecord | None,
    clean_latex_fn,
) -> tuple[dict[str, Any], list[str]]:
    """Determine front-matter field updates for an existing canonical `.md` file."""
    updates: dict[str, Any] = {}
    notes: list[str] = []
    fm = pf.fm

    # Determine status & category
    is_preprint = (
        (rec is not None and rec.status == "preprint")
        or fm.get("category") == "preprints"
        or "arxiv" in str(fm.get("venue", "")).lower()
    )
    venue_cur = str(fm.get("venue", "") or "")
    entry_type = rec.entry_type if rec else ""
    target_category = infer_category(
        "preprint" if is_preprint else "published",
        venue_cur or (rec.outlet if rec else ""),
        entry_type,
    )
    if fm.get("category") != target_category:
        updates["category"] = target_category

    # Clean noisy venue strings (`Arxiv` -> `arXiv Preprint`; strip appended `doi:...` from BISE venue)
    if is_preprint and venue_cur.strip().lower() == "arxiv":
        updates["venue"] = "arXiv Preprint"
    elif "doi:" in venue_cur.lower():
        cleaned_venue = re.sub(r"\.\s*doi:\S+.*$", "", venue_cur, flags=re.I).strip()
        if cleaned_venue and cleaned_venue != venue_cur:
            updates["venue"] = cleaned_venue

    # Reconcile date and outdated working citation when BibTeX shows a newer published year
    cur_date = fm.get("date")
    cur_date_str = cur_date.isoformat() if isinstance(cur_date, dt.date) else str(cur_date or "")
    cur_year = cur_date_str[:4] if len(cur_date_str) >= 4 else ""

    if rec and rec.raw_bibtex and rec.year and cur_year and cur_year != rec.year:
        target_date = rec.date or f"{rec.year}-01-01"
        if cur_date_str != target_date:
            updates["date"] = target_date
        cur_citation = str(fm.get("citation", "") or "")
        if f"({cur_year})" in cur_citation or not titles_match(
            cur_citation, rec.title, clean_latex_fn
        ):
            updates["citation"] = _build_citation(rec, venue_override=venue_cur)
            notes.append(
                f"{pf.path.name}: updated outdated {cur_year} date/citation to match "
                f"stored BibTeX ({rec.citekey}, {rec.year})."
            )

    # Populate missing/empty `paperurl` from matched source or body download link
    cur_paperurl = fm.get("paperurl")
    if not cur_paperurl:
        candidate_url = rec.url if (rec and rec.url) else ""
        if not candidate_url:
            m_body_link = _MD_LINK_RE.search(pf.body)
            if m_body_link:
                candidate_url = m_body_link.group(2)
        if candidate_url:
            updates["paperurl"] = candidate_url

    # Flag discrepancy if Obsidian note still says non_public while file on disk has published DOI
    if rec and rec.status == "non_public":
        notes.append(
            f"{pf.path.name}: kept/updated because file on disk already has published metadata "
            f"(DOI: {pf.doi or 'n/a'}), while 02_Publications.md lists '{rec.raw_status}'."
        )

    return updates, notes


def plan_sync(
    repo_dir: Path,
    obsidian_note: Path,
    paperlib_home: Path,
    paperlib_src: Path,
    include_all_statuses: bool = False,
) -> dict[str, Any]:
    """Compute all adds, updates, duplicate removals, and skips without modifying disk."""
    list_papers_fn, get_bibtex_fn, parse_entries_fn, clean_latex_fn = _load_paperlib(
        paperlib_home, paperlib_src
    )
    obsidian_records = parse_obsidian_note(obsidian_note, clean_latex_fn)
    bib_records = fetch_paperlib_records(
        list_papers_fn, get_bibtex_fn, parse_entries_fn, clean_latex_fn
    )
    master_records = merge_sources(obsidian_records, bib_records, clean_latex_fn)

    pub_dir = repo_dir / "_publications"
    existing_files = [parse_pub_file(p) for p in sorted(pub_dir.glob("*.md"))]
    clusters = _cluster_existing_files(existing_files, clean_latex_fn)

    matched_master_indices: set[int] = set()
    operations: list[dict[str, Any]] = []
    notes: list[str] = []

    # 1. Reconcile existing `_publications/*.md` clusters
    for cluster in clusters:
        canonical, duplicates = _pick_canonical(cluster)
        can_title = str(canonical.fm.get("title", ""))
        can_doi = canonical.doi
        can_arxiv = canonical.arxiv_id

        rec_idx = next(
            (
                idx
                for idx, r in enumerate(master_records)
                if r.matches(can_title, can_doi, can_arxiv, clean_latex_fn)
            ),
            None,
        )
        rec = master_records[rec_idx] if rec_idx is not None else None
        if rec_idx is not None:
            matched_master_indices.add(rec_idx)

        updates, file_notes = _compute_existing_updates(canonical, rec, clean_latex_fn)
        notes.extend(file_notes)

        if updates:
            new_fm_raw = _update_front_matter_raw(canonical.front_matter_raw, updates)
            # Re-attach original delimiters + verbatim body without touching a single character of body.
            m_parts = re.match(r"^(---\r?\n)(.*?\r?\n)(---\r?\n?.*)$", canonical.raw_text, re.S)
            if not m_parts:
                raise ValueError(f"Unexpected front-matter layout in {canonical.path}")
            new_text = m_parts.group(1) + new_fm_raw + m_parts.group(3)
            assert new_text.endswith(canonical.body), f"Body integrity check failed for {canonical.path}"
            operations.append(
                {
                    "action": "UPDATE",
                    "path": canonical.path,
                    "old_text": canonical.raw_text,
                    "new_text": new_text,
                    "details": f"fields: {', '.join(updates.keys())}",
                }
            )
        else:
            operations.append(
                {
                    "action": "UNCHANGED",
                    "path": canonical.path,
                    "details": "up to date",
                }
            )

        for dup in duplicates:
            if dup.is_auto_stub:
                operations.append(
                    {
                        "action": "REMOVE_DUPLICATE",
                        "path": dup.path,
                        "old_text": dup.raw_text,
                        "new_text": "",
                        "details": f"auto-imported stub duplicate of {canonical.path.name}",
                    }
                )
            else:
                notes.append(
                    f"{dup.path.name}: potential duplicate of {canonical.path.name} has custom body; left untouched."
                )

    # 2. Check unmatched master records for ADDs or status-filtered SKIPs
    used_filenames = {pf.path.name for pf in existing_files}
    for idx, rec in enumerate(master_records):
        if idx in matched_master_indices:
            continue
        if rec.status == "non_public" and not include_all_statuses:
            operations.append(
                {
                    "action": "SKIP",
                    "title": rec.title,
                    "details": f"status='{rec.raw_status}' ({', '.join(rec.sources)})",
                }
            )
            continue

        base_slug = rec.citekey if rec.citekey else slugify(rec.title)
        filename = f"{base_slug}.md"
        if filename in used_filenames:
            filename = f"{slugify(rec.title)}_{rec.year or 'new'}.md"
        used_filenames.add(filename)

        new_path = pub_dir / filename
        new_text = _format_new_markdown(rec, base_slug)
        operations.append(
            {
                "action": "ADD",
                "path": new_path,
                "old_text": "",
                "new_text": new_text,
                "details": f"{rec.status} ({', '.join(rec.sources)})",
            }
        )

    return {
        "operations": operations,
        "notes": notes,
        "counts": {
            "obsidian": len(obsidian_records),
            "paperlib": len(bib_records),
            "merged": len(master_records),
            "existing_files": len(existing_files),
        },
    }


def render_report(plan: dict[str, Any], repo_dir: Path) -> bool:
    """Print summary, notes, and unified diffs. Returns True if disk changes are pending."""
    counts = plan["counts"]
    ops = plan["operations"]
    print(
        f"Sources loaded: {counts['obsidian']} from 02_Publications.md, "
        f"{counts['paperlib']} Joshua Holstein entries from paper-library "
        f"-> {counts['merged']} merged records; {counts['existing_files']} existing files in _publications/."
    )
    print()

    for action in ("ADD", "UPDATE", "REMOVE_DUPLICATE", "SKIP", "UNCHANGED"):
        group = [o for o in ops if o["action"] == action]
        if not group:
            continue
        print(f"== {action} ({len(group)}) ==")
        for item in group:
            label = (
                str(item["path"].relative_to(repo_dir))
                if "path" in item
                else item["title"]
            )
            print(f"  - {label}: {item['details']}")
        print()

    if plan["notes"]:
        print("== NOTES ==")
        for note in plan["notes"]:
            print(f"  * {note}")
        print()

    pending = [o for o in ops if o["action"] in ("ADD", "UPDATE", "REMOVE_DUPLICATE")]
    if not pending:
        print("No file changes needed.")
        return False

    print("== DIFFS ==")
    for item in pending:
        rel = str(item["path"].relative_to(repo_dir))
        diff = difflib.unified_diff(
            item["old_text"].splitlines(keepends=True),
            item["new_text"].splitlines(keepends=True),
            fromfile=f"a/{rel}" if item["action"] != "ADD" else "/dev/null",
            tofile=f"b/{rel}" if item["action"] != "REMOVE_DUPLICATE" else "/dev/null",
        )
        sys.stdout.writelines(diff)
    return True


def apply_plan(plan: dict[str, Any], repo_dir: Path) -> None:
    """Write planned adds/updates and remove verified stub duplicates."""
    for item in plan["operations"]:
        action = item["action"]
        if action in ("ADD", "UPDATE"):
            item["path"].write_text(item["new_text"], encoding="utf-8")
            print(f"Wrote {item['path'].relative_to(repo_dir)}")
        elif action == "REMOVE_DUPLICATE":
            item["path"].unlink()
            print(f"Removed duplicate {item['path'].relative_to(repo_dir)}")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sync Jekyll _publications/*.md with 02_Publications.md and paper-library."
    )
    parser.add_argument("--repo-dir", type=Path, default=DEFAULT_REPO_DIR)
    parser.add_argument("--obsidian-note", type=Path, default=DEFAULT_OBSIDIAN_NOTE)
    parser.add_argument("--paperlib-home", type=Path, default=DEFAULT_PAPERLIB_HOME)
    parser.add_argument("--paperlib-src", type=Path, default=DEFAULT_PAPERLIB_SRC)
    parser.add_argument(
        "--include-all-statuses",
        action="store_true",
        help="Include under-review / R&R / in-progress papers in addition to accepted/published/preprints.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Show planned diff without writing (default).")
    mode.add_argument("--confirm", action="store_true", help="Show planned diff and prompt before writing.")
    mode.add_argument("--apply", "--yes", dest="apply", action="store_true", help="Apply planned changes immediately.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    plan = plan_sync(
        repo_dir=args.repo_dir.resolve(),
        obsidian_note=args.obsidian_note.resolve(),
        paperlib_home=args.paperlib_home.resolve(),
        paperlib_src=args.paperlib_src.resolve(),
        include_all_statuses=args.include_all_statuses,
    )
    has_changes = render_report(plan, args.repo_dir.resolve())
    if not has_changes:
        return 0

    if args.apply:
        apply_plan(plan, args.repo_dir.resolve())
        return 0
    if args.confirm:
        ans = input("\nApply these changes? [y/N]: ").strip().lower()
        if ans in ("y", "yes"):
            apply_plan(plan, args.repo_dir.resolve())
            return 0
        print("Aborted; no files modified.")
        return 0

    print("\nDry-run complete; no files were modified. Re-run with --confirm or --apply to write.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
