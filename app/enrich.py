def build_enriched_text(procedure: str, machine: str, step_num: int,
                        step_text: str, tool: str = "", part: str = "",
                        spec: str = "") -> str:
    parts = [
        f"Procedure: {procedure}",
        f"Machine: {machine}",
        f"Step {step_num}: {step_text}",
    ]
    if tool:
        parts.append(f"Uses tool: {tool}")
    if part:
        parts.append(f"Involves part: {part}")
    if spec:
        parts.append(f"Spec: {spec}")
    return "\n".join(parts)