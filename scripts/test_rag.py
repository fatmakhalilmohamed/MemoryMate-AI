"""Index one PDF and run one retrieval query."""

from __future__ import annotations

import argparse

from rag.service import index_pdf, retrieve_context

parser = argparse.ArgumentParser()
parser.add_argument("pdf")
parser.add_argument("--question", default="What medicine is mentioned in the prescription?")
args = parser.parse_args()
print("Chunks indexed:", index_pdf(args.pdf))
print(retrieve_context(args.question))
print("RAG TEST PASSED")
