# -----------------------------------------------------------
# PART 1: IMPORTS
# -----------------------------------------------------------
import pandas as pd                          # reads CSV
from app.graph import run_query               # talks to Neo4j
from app.embeddings import embed_texts        # text → vectors
from app.enrich import build_enriched_text    # creates rich text

# -----------------------------------------------------------
# PART 2: THE FUNCTION
# -----------------------------------------------------------
def embed_all_steps(csv_path: str = "data/procedures.csv"):

    # ----- 2a. Read the CSV -----
    print("Reading CSV...")
    df = pd.read_csv(csv_path).fillna("")
    # df is now a "table" object. Each row = one step.

    # ----- 2b. Build enriched text for each step -----
    print("Building enriched texts...")
    rows = []
    for _, row in df.iterrows():        # for each row in the CSV
        text = build_enriched_text(
            procedure=row["procedure"],
            machine=row["machine"],
            step_num=int(row["step_num"]),
            step_text=row["step_text"],
            tool=row["tool"],
            part=row["part"],
            spec=row["spec"],
        )
        rows.append({
            "procedure": row["procedure"],
            "step_num": int(row["step_num"]),
            "enriched_text": text,
        })
    # rows is now a list like:
    # [{"procedure": "Change CNC Tool", "step_num": 1, "enriched_text": "..."},
    #  {"procedure": "Change CNC Tool", "step_num": 2, "enriched_text": "..."},
    #  ...]

    # ----- 2c. Embed all the enriched texts in one batch -----
    print(f"Embedding {len(rows)} steps...")
    texts = [r["enriched_text"] for r in rows]   # list of strings
    vecs = embed_texts(texts)                     # list of 384-dim vectors

    # ----- 2d. Write each embedding back to Neo4j -----
    print("Writing embeddings to Neo4j...")
    for r, vec in zip(rows, vecs):
        # r is one dict from `rows`
        # vec is the corresponding vector
        run_query(
            """
            MATCH (s:Step {procedure: $procedure, step_num: $step_num})
            SET s.enriched_text = $enriched_text
            SET s.embedding = $embedding
            """,
            {
                "procedure": r["procedure"],
                "step_num": r["step_num"],
                "enriched_text": r["enriched_text"],
                "embedding": vec,
            },
        )

    # ----- Report -----
    result = run_query(
        "MATCH (s:Step) WHERE s.embedding IS NOT NULL RETURN count(s) AS n"
    )
    print(f"\nDone. {result[0]['n']} steps now have embeddings.")

# -----------------------------------------------------------
# PART 3: RUN IT
# -----------------------------------------------------------
if __name__ == "__main__":
    embed_all_steps()