# -----------------------------------------------------------
# MEMORY — conversation + procedure state
# -----------------------------------------------------------

_state = {
    "in_procedure": False,
    "procedure_name": None,
    "steps": [],           # list of step texts (strings)
    "current_step": 0,     # index into steps
    "history": [],         # [{"role": "user"|"bot", "text": "..."}]
}


def get_state():
    """Return the current memory state (dict)."""
    return _state


def reset():
    """Clear all memory. Used when a procedure ends or user changes topic."""
    _state["in_procedure"] = False
    _state["procedure_name"] = None
    _state["steps"] = []
    _state["current_step"] = 0
    _state["history"] = []


def start_procedure(procedure_name: str, steps: list):
    """Begin tracking a procedure from step 0."""
    _state["in_procedure"] = True
    _state["procedure_name"] = procedure_name
    _state["steps"] = list(steps)     # copy so external mutation doesn't affect us
    _state["current_step"] = 0


def advance():
    """
    Move to the next step.
    Returns True if advanced, False if the procedure finished.
    Finishing also resets state.
    """
    _state["current_step"] += 1
    if _state["current_step"] >= len(_state["steps"]):
        reset()
        return False
    return True


def current_step_text():
    """Return the current step text, or None if not in a procedure."""
    if not _state["in_procedure"]:
        return None
    idx = _state["current_step"]
    if 0 <= idx < len(_state["steps"]):
        return _state["steps"][idx]
    return None


def add_turn(role: str, text: str):
    """Add a message to conversation history. Keep only the last 10 turns."""
    _state["history"].append({"role": role, "text": text})
    _state["history"] = _state["history"][-10:]