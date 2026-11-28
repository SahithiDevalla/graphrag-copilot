from app.graph import run_query


# -----------------------------------------------------------
# 1. Get all steps of a procedure (in order)
# -----------------------------------------------------------
def steps_of_procedure(procedure_name: str):
    return run_query(
        """
        MATCH (p:Procedure {name: $procedure_name})-[:HAS_STEP]->(s:Step)
        OPTIONAL MATCH (s)-[:USES_TOOL]->(t:Tool)
        OPTIONAL MATCH (s)-[:INVOLVES_PART]->(part:Part)
        OPTIONAL MATCH (s)-[:HAS_SPEC]->(spec:Spec)
        RETURN s.step_num AS step_num,
               s.text AS text,
               collect(DISTINCT t.name) AS tools,
               collect(DISTINCT part.name) AS parts,
               collect(DISTINCT spec.value) AS specs
        ORDER BY s.step_num
        """,
        {"procedure_name": procedure_name},
    )


# -----------------------------------------------------------
# 2. Get all procedures performed on a machine
# -----------------------------------------------------------
def procedures_of_machine(machine_name: str):
    return run_query(
        """
        MATCH (p:Procedure)-[:PERFORMED_ON]->(m:Machine {name: $machine_name})
        RETURN p.name AS procedure
        ORDER BY p.name
        """,
        {"machine_name": machine_name},
    )


# -----------------------------------------------------------
# 3. Get all procedures that use a given tool
# -----------------------------------------------------------
def procedures_using_tool(tool_name: str):
    return run_query(
        """
        MATCH (p:Procedure)-[:HAS_STEP]->(s:Step)-[:USES_TOOL]->(t:Tool {name: $tool_name})
        RETURN DISTINCT p.name AS procedure
        ORDER BY p.name
        """,
        {"tool_name": tool_name},
    )


# -----------------------------------------------------------
# 4. Get the next step after a given step
# -----------------------------------------------------------
def next_step(procedure_name: str, step_num: int):
    return run_query(
        """
        MATCH (s:Step {procedure: $procedure_name, step_num: $step_num})-[:NEXT_STEP]->(n:Step)
        RETURN n.step_num AS next_step_num,
               n.text AS next_step_text
        """,
        {"procedure_name": procedure_name, "step_num": step_num},
    )


# -----------------------------------------------------------
# 5. Get all tools, parts, specs used across a procedure
# -----------------------------------------------------------
def resources_for_procedure(procedure_name: str):
    return run_query(
        """
        MATCH (p:Procedure {name: $procedure_name})-[:HAS_STEP]->(s:Step)
        OPTIONAL MATCH (s)-[:USES_TOOL]->(t:Tool)
        OPTIONAL MATCH (s)-[:INVOLVES_PART]->(part:Part)
        OPTIONAL MATCH (s)-[:HAS_SPEC]->(spec:Spec)
        RETURN
            collect(DISTINCT t.name) AS tools,
            collect(DISTINCT part.name) AS parts,
            collect(DISTINCT spec.value) AS specs
        """,
        {"procedure_name": procedure_name},
    )