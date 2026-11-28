import time
from app.router import classify


queries = [
    "what tools do I need for the CNC tool change?",
    "what procedures does Press-03 have?",
    "what's the next step?",
    "how do I change a tool holder?",
    "why is the press making noise?",
    "what do I need to grab before I start?",
    "what tools for the CNC tool change?",    # repeat of first
]

for q in queries:
    t0 = time.time()
    result = classify(q)
    dt = (time.time() - t0) * 1000

    print(f"{dt:7.0f} ms  {result['intent']:12}  {result['confidence']:.2f}  | {q}")