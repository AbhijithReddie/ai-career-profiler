"""
Load (or update) the career catalogue and question bank into Supabase.

Run once after creating the tables with schema.sql, and again whenever you edit
data/careers.json or data/questions.json:

    python seed_catalog.py

Needs SUPABASE_URL and SUPABASE_KEY to be set.
"""

import json
import os

from supabase import create_client

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

with open(os.path.join(DATA_DIR, "careers.json"), encoding="utf-8") as file:
    careers = json.load(file)["careers"]
with open(os.path.join(DATA_DIR, "questions.json"), encoding="utf-8") as file:
    questions = json.load(file)["questions"]

client.table("careers").upsert(careers).execute()
rows = [{"position": index, "stages": question.get("stages"), **question} for index, question in enumerate(questions)]
client.table("questions").upsert(rows).execute()

print(f"Saved {len(careers)} careers and {len(questions)} questions to Supabase.")
