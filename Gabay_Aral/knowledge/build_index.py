"""Rebuild the offline PDF index from the bundled, authentic documents.

Install pymupdf (pip install pymupdf). To rebuild the raster-only NASA water
cycle page, install Tesseract OCR and make the 'tesseract' executable available.
The delivered index already contains its OCR text, so neither is needed at runtime.
"""
import fitz
import json
import re
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
def load(name):return json.loads((ROOT/name).read_text(encoding="utf-8"))
def clean(text):
    # Normalize only whitespace and soft hyphens. Text is PDF-derived, not generated.
    return re.sub(r"\s+"," ",text.replace("\u00ad","")).strip()
def index():
    sources={s["id"]:s for s in load("sources.json")}
    topics=load("topics.json")
    indexed=[]
    for t in topics:
        s=sources[t["source_id"]]
        path=ROOT/"pdfs"/s["filename"]
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=s["file_sha256"]:
            raise ValueError(f"PDF hash mismatch: {path.name}")
        passages=[]
        with fitz.open(path) as pdf:
            for i,selection in enumerate(t["selections"],1):
                pno=selection["page"]; local=s["original_pages_in_file"].index(pno)+1
                page=pdf[local-1]
                clip=fitz.Rect(selection["clip"]) if selection["clip"] else None
                text=page.get_text("text",clip=clip)
                method="PDF text extraction"
                if not text.strip():
                    with TemporaryDirectory() as tmp:
                        dst=Path(tmp)/"page.png"
                        page.get_pixmap(dpi=170).save(dst)
                        text=subprocess.check_output(["tesseract",str(dst),"stdout"],text=True,stderr=subprocess.DEVNULL)
                    method="Tesseract OCR from original PDF page"
                    # The NASA diagram page's lower six definitions are the useful passage.
                    marker=text.find("EVAPORATION",text.find("GROUNDWATER"))
                    if s["id"]=="NASA_WATER" and marker!=-1:text=text[marker:]
                    # Remove OCR misreads of round number badges preceding headings.
                    text=re.sub(r"(?m)^\s*[^\w\n]{1,4}\s*(?=[A-Z][A-Z ]+\n)", "", text)
                text=clean(text)
                if len(text)<20:raise ValueError(f"Empty clip: {t['id']} original page {pno}")
                passages.append({"id":f"{t['id']}-{i:02d}","topic_id":t["id"],"title":t["title"],
                                 "source_id":s["id"],"document":s["title"],"publisher":s["publisher"],
                                 "original_pdf_page":pno,"bundled_pdf_page":local,"file":s["filename"],
                                 "source_url":s["download_url"],"license":s["license"],"extraction":method,
                                 "text":text,"attribution":"Access for free at https://openstax.org." if s["id"]=="OPENSTAX" else s["authors"]})
        indexed.append({"id":t["id"],"title":t["title"],"keywords":t["keywords"],"passages":passages})
    (ROOT/"pdf_index.json").write_text(json.dumps(indexed,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Indexed {len(indexed)} topics, {sum(len(r['passages']) for r in indexed)} PDF passages from {len(sources)} original documents.")
if __name__=="__main__":index()
