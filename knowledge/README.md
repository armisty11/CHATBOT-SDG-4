# Authentic educational PDF knowledge base

Gabay Aral's retrieval knowledge base is no longer synthetic. The nine PDFs in `pdfs/` are actual downloaded educational documents from established institutions. Four are complete original PDFs; five are page-selected excerpts, preserving the original content and attribution (OpenStax attribution was added where necessary to meet its distribution requirements). Source URLs, authors, licensing, original pages, bundled page mapping, and SHA-256 hashes are recorded in `sources.json`.

## Sources and scope

| Source ID | Publisher and document | Relevant original PDF pages | Topics |
|---|---|---|---|
| OPENSTAX | OpenStax/Rice University — Prealgebra 2e (2020) | 148–149, 263, 283, 296, 526, 533, 543 | Fractions, equations, percentages |
| DOE | U.S. Dept. of Energy — The Harnessed Atom, Teachers' Edition, Lesson 1 | 23 | Photosynthesis |
| NASA_WATER | NASA — The Water Cycle | 2 | Water cycle |
| NASA_MOTION | NASA — STEMonstrations: Newton's Second Law | 2 | Force, mass, acceleration |
| BCREAD | BCcampus — Writing for Success, 1st Canadian Edition | 60–61 | Main ideas and reading |
| COMMS | Kathryn Lee/eCampusOntario — About Communication, §1.1 | 11–12, 18 | Subject-verb agreement |
| IES | U.S. Dept. of Education/IES — Organizing Instruction and Study to Improve Student Learning | 13, 15, 32 | Spaced learning and retrieval practice |
| K20 | University of Oklahoma K20 Center — Street Cred: Evaluating Sources | 1, 5 | Evaluating sources |
| TAGALOG | ABC+ (USAID–DepEd), The Asia Foundation — Grade 1 Leveled Reader in Tagalog, Si Navy at si Bora | 19–22 | Introductory Filipino reading |

OpenStax: Access for free at https://openstax.org. The 2020 downloaded edition explicitly carries CC BY 4.0. BCcampus and the grammar book include noncommercial/share-alike conditions. The Tagalog reader carries CC BY-NC 4.0, and the K20 lesson is CC BY-SA 4.0. IES explicitly states the report is public domain. NASA and U.S. DOE government educational material should be used with their source and media guidelines; separate third-party imagery rights may apply. This is a noncommercial academic project; retain original source/license pages, attribution, and per-document license when redistributing. No institutional endorsement is implied.

The Filipino reader is an early-literacy supplement, not a high-school-level textbook. A different pilot-only DepEd module was reviewed but excluded because it expressly restricts unauthorized redistribution. This project is not DepEd-certified.

## Index structure and rebuild

- `pdfs/`: actual source PDF files, including selected-page excerpts.
- `sources.json`: source and page maps, provenance, licenses, URLs, SHA-256 file hashes.
- `topics.json`: 12 topic descriptors with matching keyword aliases and manually chosen source-page regions.
- `build_index.py`: PyMuPDF extraction of selected text regions, with Tesseract OCR for NASA's scanned water-cycle page.
- `pdf_index.json`: 30 extracted passages used by retrieval, retaining the source, original PDF page, bundled PDF page, license and extraction method.
- `practice_quizzes.json`: 36 separately authored practice MCQs aligned to the selected learning concepts. They are generated practice materials, not embedded excerpts of official assessments, and are not used as factual RAG evidence.

To rebuild, install PyMuPDF and Tesseract OCR (with English language data), then execute:

```bash
python -m pip install pymupdf
python knowledge/build_index.py
```

Tesseract must be installed as a command-line executable before rebuilding the raster-only water-cycle page. The bundled index is ready to use offline without PyMuPDF, Tesseract, an internet connection or any API key. For new source PDFs, add files, provenance, page maps, topic selections, and regenerate the index. A human should verify mathematical notation and OCR output. The index contains curated explanatory regions, not an exhaustive full-text copy of every PDF.

Retrieved passages are returned to Gemini or to the deterministic demo, with source title, publisher, original and bundled page numbers, source URL, and license. The UI provides a same-origin link to the bundled file/page. The original PDF page number is preserved even in shortened excerpts.

SDG alignment: United Nations, Goal 4, https://sdgs.un.org/goals/goal4.
