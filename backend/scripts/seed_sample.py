"""Seed the vector store with a sample medical abstract (run from backend/)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.vector_store import add_documents
from app.services.document_processor import chunk_document

SAMPLE = """
Title: Metformin in Type 2 Diabetes — Systematic Review Summary

Background: Metformin remains first-line pharmacotherapy for type 2 diabetes mellitus (T2DM)
in major guidelines. This summary reflects pooled evidence on glycemic efficacy and safety.

Methods: Randomized controlled trials comparing metformin to placebo or active comparators
in adults with T2DM were included. Primary outcomes were HbA1c change and hypoglycemia rates.

Results: Metformin reduced HbA1c by approximately 1.0–1.5% versus placebo. Gastrointestinal
adverse effects (nausea, diarrhea) were the most common reason for discontinuation. Lactic acidosis
risk is rare at recommended doses but contraindicated in severe renal impairment (eGFR < 30).

Conclusions: Metformin provides durable glycemic benefit with favorable cardiovascular safety
signals in observational cohorts. Monitoring renal function before initiation and annually is advised.
"""

if __name__ == "__main__":
    docs = chunk_document(SAMPLE.strip(), source="sample_metformin_review.txt")
    n = add_documents(docs)
    print(f"Seeded {n} chunks.")
