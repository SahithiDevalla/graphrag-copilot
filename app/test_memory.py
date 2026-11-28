from app.chain import answer
from app import memory


def ask(q):
    print(f"\n>>> {q}")
    r = answer(q)
    print(r["answer"])
    state = memory.get_state()
    print(f"    [memory: in_procedure={state['in_procedure']}, "
          f"step={state['current_step']}, "
          f"procedure={state['procedure_name']}]")


# Fresh start
memory.reset()

# Turn 1: start a procedure
ask("how do I change a tool holder?")

# Turn 2: advance
ask("done")

# Turn 3: ask about current step
ask("what tool do I need for this?")

# Turn 4: advance
ask("next")

# Turn 5: ask unrelated (should exit procedure)
ask("what torque does the hose need?")