from app.chain import answer

queries = [
    # Semantic (vector-first)
    "what torque does the hydraulic hose need?",
    "how do I change a tool holder?",

    # Resources (vector finds procedure, graph collects all)
    "what tools do I need for changing the CNC tool?",
    "what parts do I need for the press calibration?",

    # Procedures (graph-direct)
    "what procedures does Press-03 have?",
    "which procedures use the torque_wrench?",

    # Refusal
    "how do I bake a cake?",
]

for q in queries:
    print(f"\n{'=' * 70}")
    print(f"Q: {q}")
    print('=' * 70)
    result = answer(q)
    print(result["answer"])
    print()