import pandas as pd #reads csv files
from app.graph import run_query #our helper from Session 1


def ingest_csv(path: str = "data/procedures.csv"):
    df = pd.read_csv(path)
    df = df.fillna("")

    procedures_seen = set()

    for _, row in df.iterrows(): #For each row, unpack all fields into variables
        procedure = row["procedure"]
        machine = row["machine"]
        step_num = int(row["step_num"])
        step_text = row["step_text"]
        tool = row["tool"]
        part = row["part"]
        spec = row["spec"]

        # 1. MERGE Procedure + Machine, link them #
        run_query( 
            """
            MERGE (p:Procedure {name: $procedure}) #find-or-create a Procedure node with this name
            MERGE (m:Machine {name: $machine})      #find-or-create a Machine node with this name
            MERGE (p)-[:PERFORMED_ON]->(m)      #find-or-create the edge between them
            """,
            {"procedure": procedure, "machine": machine},
        )

        # 2. MERGE Step, link to Procedure
        run_query(
            """
            MATCH (p:Procedure {name: $procedure})
            MERGE (s:Step {procedure: $procedure, step_num: $step_num}) #find-or-create a Step node with this procedure and step_num
            SET s.text = $step_text     # "set the text property of this Step node to the value of step_text"
            MERGE (p)-[:HAS_STEP]->(s)  #find-or-create the edge between the Procedure and Step
            """,
            {
                "procedure": procedure,
                "step_num": step_num,
                "step_text": step_text,
            },
        )

        # 3. MERGE Tool + link
        if tool:
            run_query(
                """
                MATCH (s:Step {procedure: $procedure, step_num: $step_num})
                MERGE (t:Tool {name: $tool})
                MERGE (s)-[:USES_TOOL]->(t)
                """,
                {"procedure": procedure, "step_num": step_num, "tool": tool},
            )

        # 4. MERGE Part + link
        if part:
            run_query(
                """
                MATCH (s:Step {procedure: $procedure, step_num: $step_num})
                MERGE (pt:Part {name: $part})
                MERGE (s)-[:INVOLVES_PART]->(pt)
                """,
                {"procedure": procedure, "step_num": step_num, "part": part},
            )

        # 5. MERGE Spec + link
        if spec:
            run_query(
                """
                MATCH (s:Step {procedure: $procedure, step_num: $step_num})
                MERGE (sp:Spec {value: $spec})
                MERGE (s)-[:HAS_SPEC]->(sp)
                """,
                {"procedure": procedure, "step_num": step_num, "spec": spec},
            )

        procedures_seen.add(procedure)

    # 6. Chain steps with NEXT_STEP
    for procedure in procedures_seen:
        run_query(
            """
            MATCH (p:Procedure {name: $procedure})-[:HAS_STEP]->(s:Step) #find all steps for this procedure
            WITH s ORDER BY s.step_num                                   #order them by step_num
            WITH collect(s) AS steps                                     #collect all steps into a list
            UNWIND range(0, size(steps)-2) AS i                      #for each index in the list (except the last one)
            WITH steps[i] AS current, steps[i+1] AS next                #get the current and next steps
            MERGE (current)-[:NEXT_STEP]->(next)                        #create a NEXT_STEP edge between them
            """,
            {"procedure": procedure},
        )

    # 7. Report
    summary = run_query(
        """
        MATCH (n) RETURN labels(n)[0] AS label, count(*) AS count   #get the label of each node and count how many nodes have that label
        ORDER BY label
        """
    )
    edges = run_query("MATCH ()-[r]->() RETURN count(r) AS count") #get the count of all edges in the graph

    print("\n=== Ingestion Complete ===")
    for row in summary:
        print(f"{row['label']:12} : {row['count']}")   
    print(f"{'Edges':12} : {edges[0]['count']}")    


if __name__ == "__main__":
    ingest_csv()