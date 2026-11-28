from app.graph import run_query

result = run_query("RETURN 'Neo4j connection working' AS msg")
print(result[0]["msg"])
