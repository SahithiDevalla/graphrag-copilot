from app.chain import answer

queries = [
    "what torque does the hydraulic hose need?",
    "how do I change a tool holder?",
    "what's the safety procedure for an emergency?",
    "how do I calibrate the press?",
    "what tools do I need for changing the CNC tool?",
    "how do I bake a cake?",
]

for q in queries:
    print(f"\n{'=' * 60}")
    print(f"Q: {q}")
    print('=' * 60)
    result = answer(q)
    print(result["answer"])
    if result["sources"]:
        print("\nSources:")
        for s in result["sources"]:
            print(f"  {s['procedure']} — Step {s['step_num']}")