# app/utils/text.py
from hashlib import md5
from langchain.schema import Document

def dedupe_documents(docs, take_first=True):
    seen, out = set(), []
    for d in docs:
        h = md5(d.page_content[:200].encode()).hexdigest()
        if h not in seen:
            seen.add(h)
            out.append(d)
    return out
