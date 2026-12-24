"""Restore the pinned original archive from UCI ML Repository."""
from pathlib import Path
import json,hashlib,urllib.request
ROOT=Path(__file__).resolve().parent
def main():
    m=json.loads((ROOT/"data/source_manifest.json").read_text())
    p=ROOT/"data/original/online_retail.zip"
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        content=p.read_bytes()
    else:
        with urllib.request.urlopen(m["archive_url"],timeout=120) as r:
            content=r.read()
    if hashlib.sha256(content).hexdigest()!=m["sha256"]:
        raise ValueError("Source checksum differs; restore the archive included in the project.")
    if not p.exists(): p.write_bytes(content)
    print("Original UCI archive checksum verified.")
if __name__=="__main__": main()
