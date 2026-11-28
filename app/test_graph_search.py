from app.graph_search import (
    steps_of_procedure,
    procedures_of_machine,
    procedures_using_tool,
    next_step,
    resources_for_procedure,
)


print("=== All steps of 'Replace Hydraulic Hose' ===")
for r in steps_of_procedure("Replace Hydraulic Hose"):
    print(f"  Step {r['step_num']}: {r['text']}  tools={r['tools']}  specs={r['specs']}")


print("\n=== All procedures on 'Press-03' ===")
for r in procedures_of_machine("Press-03"):
    print(f"  {r['procedure']}")


print("\n=== All procedures using 'torque_wrench' ===")
for r in procedures_using_tool("torque_wrench"):
    print(f"  {r['procedure']}")


print("\n=== Next step after Step 2 of CNC Tool Change ===")
for r in next_step("Change CNC Tool", 2):
    print(f"  Step {r['next_step_num']}: {r['next_step_text']}")


print("\n=== All resources for 'Change CNC Tool' ===")
r = resources_for_procedure("Change CNC Tool")[0]
print(f"  Tools: {r['tools']}")
print(f"  Parts: {r['parts']}")
print(f"  Specs: {r['specs']}")