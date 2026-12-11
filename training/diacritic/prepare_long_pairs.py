"""Build reproducible document-split JSONL pairs, no model training.
Input JSONL: {"id":"stable document ID","text":"accented document"}.
License and provenance must be checked before supplying corpus.
"""
import argparse
import hashlib
import json
import sys
import unicodedata
from pathlib import Path
from contextlib import ExitStack
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "examples"))
from long_rev import fold

def split(doc_id):
    k = int.from_bytes(hashlib.sha256(("long-split-v1:"+doc_id).encode("utf-8")).digest()[:8],"big") % 100
    return "train" if k < 80 else "valid" if k < 90 else "test"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    counts={k:0 for k in ("train","valid","test")}
    with ExitStack() as stack:
        source=stack.enter_context(args.input.open(encoding="utf-8"))
        out={k:stack.enter_context((args.output/(k+".jsonl")).open("x",encoding="utf-8",newline="\n")) for k in counts}
        for line in source:
            if not line.strip(): continue
            doc=json.loads(line)
            if not isinstance(doc.get("id"),str) or not doc["id"] or not isinstance(doc.get("text"),str):
                raise ValueError("Expected nonempty string id and text")
            k=split(doc["id"])
            for i,s in enumerate(doc["text"].splitlines()):
                if not s.strip(): continue
                y=unicodedata.normalize("NFC",s)
                row={"id":doc["id"],"line":i,"input":fold(y),"target":y,"algorithm":"LONG-VN-FOLD-1.0.0"}
                out[k].write(json.dumps(row,ensure_ascii=False)+"\n")
                counts[k]+=1
    print(json.dumps(counts))
if __name__=="__main__": main()
