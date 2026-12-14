
from pathlib import Path
from pypdf import PdfReader
import json
import re
import pytesseract
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT / "knowledge"
CACHE_DIR = KNOWLEDGE_DIR / ".ocr_cache"

DOCUMENTS = []


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def get_cache_path(pdf_path):
    return CACHE_DIR / f"{pdf_path.name}.json"


def load_cached_documents(pdf_path):
    cache_path = get_cache_path(pdf_path)

    if not cache_path.exists():
        return None

    try:
        with open(cache_path, "r", encoding="utf-8") as file:
            cache = json.load(file)

        if (
            cache.get("modified") == pdf_path.stat().st_mtime
            and cache.get("size") == pdf_path.stat().st_size
        ):
            return cache.get("documents", [])

    except (json.JSONDecodeError, OSError):
        pass

    return None


def save_cached_documents(pdf_path, documents):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cache = {
        "modified": pdf_path.stat().st_mtime,
        "size": pdf_path.stat().st_size,
        "documents": documents
    }

    with open(get_cache_path(pdf_path), "w", encoding="utf-8") as file:
        json.dump(cache, file, ensure_ascii=False)


def process_pdf(pdf_path):
    cached = load_cached_documents(pdf_path)

    if cached is not None:
        print(f"Using cache: {pdf_path.name}")
        return cached

    print(f"Processing: {pdf_path.name}")

    documents = []
    reader = PdfReader(str(pdf_path))
    pdf = None

    try:
        for page_number, page in enumerate(reader.pages, start=1):
            text = clean_text(page.extract_text() or "")

            if not text:
                try:
                    if pdf is None:
                        pdf = pdfium.PdfDocument(str(pdf_path))

                    pdf_page = pdf[page_number - 1]
                    image = pdf_page.render(scale=2).to_pil()

                    try:
                        text = clean_text(
                            pytesseract.image_to_string(image)
                        )
                    finally:
                        image.close()

                except Exception as error:
                    print(f"OCR failed on page {page_number}: {error}")

            if text:
                documents.append({
                    "source": pdf_path.name,
                    "page": page_number,
                    "text": text
                })

    finally:
        if pdf is not None:
            pdf.close()

    save_cached_documents(pdf_path, documents)
    return documents


def load_documents():
    DOCUMENTS.clear()

    for pdf_path in KNOWLEDGE_DIR.glob("*.pdf"):
        try:
            DOCUMENTS.extend(process_pdf(pdf_path))
        except Exception as error:
            print(f"Could not read {pdf_path.name}: {error}")

    print(f"\nTotal pages indexed: {len(DOCUMENTS)}")
    return len(DOCUMENTS)


def tokenize(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def search_knowledge(query: str, limit: int = 3):
    if not DOCUMENTS:
        load_documents()

    query_lower = query.lower()
    query_words = tokenize(query)

    if not query_words:
        return []

    results = []

    for document in DOCUMENTS:
        source = document["source"].lower()
        content = document["text"].lower()
        content_words = tokenize(content)

        matched_words = query_words.intersection(content_words)
        score = len(matched_words)

        # Give extra weight to exact scholarship names in the source.
        if "ched merit scholarship program" in query_lower:
            if "ched_cmsp_guidelines" in source:
                score += 15

        if "bagong pilipinas merit scholarship program" in query_lower:
            if "bp msp" in source or "bpmsp" in source:
                score += 15

        # Give extra weight to a filename explicitly mentioned.
        source_stem = Path(source).stem.replace("_", " ")
        if source_stem in query_lower:
            score += 20

        # Give extra weight to exact program names in the passage.
        if "ched merit scholarship program" in query_lower:
            if "ched merit scholarship program" in content:
                score += 8

        if "bagong pilipinas merit scholarship program" in query_lower:
            if "bagong pilipinas merit scholarship program" in content:
                score += 8

        if score > 0:
            results.append({
                "source": document["source"],
                "page": document["page"],
                "relevance_score": score,
                "matched_terms": sorted(matched_words),
                "text": document["text"][:700]
            })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return results[:limit]

def find_scholarship_programs(query: str, limit: int = 12):
    """
    Find numbered scholarship records across the knowledge base.
    Does not treat every senior high school reference as proof
    of incoming college freshman eligibility.
    """
    import re

    if not DOCUMENTS:
        load_documents()

    if not DOCUMENTS:
        return {
            "status": "no_documents",
            "programs_found": 0,
            "programs": []
        }

    # Recognize different heading separators:
    # PROGRAM 1: Name
    # PROGRAM 01 - Name
    # PROGRAM 011. Name
    heading_pattern = re.compile(
        r"\bPROGRAM\s+0*(\d{1,2})\s*(?::|[-–—.]|\))\s*",
        re.IGNORECASE
    )

    records = []
    current = None

    for document in sorted(
        DOCUMENTS,
        key=lambda item: (
            item.get("source", ""),
            item.get("page", 0)
        )
    ):
        text = document.get("text", "")
        source = document.get("source", "")

        matches = list(heading_pattern.finditer(text))

        for index, match in enumerate(matches):
            if current:
                records.append(current)

            end = (
                matches[index + 1].start()
                if index + 1 < len(matches)
                else len(text)
            )

            section = text[match.end():end].strip()

            current = {
                "program_number": int(match.group(1)),
                "source": source,
                "pages": [document.get("page")],
                "text": section
            }

        if current and not matches:
            if current["source"] == source:
                current["pages"].append(document.get("page"))
                current["text"] += " " + text

        elif current and matches:
            # Add the remaining page content to the last record.
            last_match = matches[-1]
            remaining = text[last_match.end():]

            current["pages"].append(document.get("page"))
            current["text"] += " " + remaining

    if current:
        records.append(current)

    # Remove duplicate page numbers and empty records.
    unique_records = {}

    for record in records:
        key = (
            record["source"],
            record["program_number"]
        )

        if key not in unique_records:
            unique_records[key] = record
        else:
            unique_records[key]["text"] += " " + record["text"]
            unique_records[key]["pages"].extend(record["pages"])

    records = list(unique_records.values())

    query_lower = query.lower()

    freshman_phrases = [
        "incoming college freshman",
        "incoming freshmen",
        "incoming first year",
        "incoming first-year",
        "first year college student",
        "first-year college student",
        "incoming college student",
        "incoming undergraduate",
        "graduating grade 12",
        "grade 12 graduates",
        "senior high school graduates",
        "senior high school graduating students"
    ]

    wants_freshmen = any(
        phrase in query_lower
        for phrase in [
            "freshman",
            "freshmen",
            "incoming college",
            "grade 12"
        ]
    )

    results = []

    for record in records:
        content = record["text"].lower()

        # Explicit freshman eligibility evidence only.
        freshman_matches = [
            phrase for phrase in freshman_phrases
            if phrase in content
        ]

        if wants_freshmen and not freshman_matches:
            continue

        query_words = set(
            re.findall(r"[a-z0-9]+", query_lower)
        )

        content_words = set(
            re.findall(r"[a-z0-9]+", content)
        )

        score = len(query_words.intersection(content_words))

        if freshman_matches:
            score += 15

        # Extract useful evidence from the record.
        evidence_terms = [
            "provider",
            "eligibility",
            "eligible",
            "qualification",
            "target applicants",
            "benefits",
            "tuition",
            "allowance",
            "stipend",
            "financial assistance",
            "application",
            "incoming",
            "freshman",
            "first-year",
            "grade 12"
        ]

        sentences = re.split(
            r"(?<=[.!?])\s+",
            record["text"]
        )

        evidence = []

        for sentence in sentences:
            sentence = sentence.strip()

            if (
                sentence
                and any(term in sentence.lower()
                        for term in evidence_terms)
            ):
                if sentence not in evidence:
                    evidence.append(sentence)

        if not evidence:
            evidence = [record["text"][:700]]

        results.append({
            "program_number": record["program_number"],
            "program_name": (
                f"Program {record['program_number']:03d}"
            ),
            "source": record["source"],
            "pages": sorted(set(
                p for p in record["pages"] if p is not None
            )),
            "relevance_score": score,
            "freshman_evidence": freshman_matches,
            "evidence": " ".join(evidence)[:1500]
        })

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    try:
        limit = max(1, min(int(limit), 12))
    except (ValueError, TypeError):
        limit = 12

    return {
        "status": "success" if results else "no_matches",
        "programs_found": len(results),
        "programs": results[:limit]
    }