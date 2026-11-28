# -----------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------
from app.graph import run_query

# -----------------------------------------------------------
# THE FUNCTION
# -----------------------------------------------------------
def create_vector_index():

    # ----- 8a. Drop if exists (safe during development) -----
    try:
        run_query("DROP INDEX step_embedding IF EXISTS")
    except Exception:
        pass

    # ----- 8b. Create the vector index -----
    run_query(
        """
        CREATE VECTOR INDEX step_embedding IF NOT EXISTS
        FOR (s:Step) ON (s.embedding)
        OPTIONS {
            indexConfig: {
                `vector.dimensions`: 384,
                `vector.similarity_function`: 'cosine'
            }
        }
        """
    )

    # ----- 8c. Confirm it exists -----
    result = run_query("SHOW VECTOR INDEXES YIELD name, state RETURN name, state")
    print("Vector indexes:")
    for r in result:
        print(f"  {r['name']}: {r['state']}")

# -----------------------------------------------------------
# RUN
# -----------------------------------------------------------
if __name__ == "__main__":
    create_vector_index()