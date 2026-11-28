import sys
import types
import json
import os
from dotenv import load_dotenv
load_dotenv()

# --- COMPAT SHIM: Fix RAGAS VertexAI import bug ---
_vx = types.ModuleType("langchain_community.chat_models.vertexai")
_vx.ChatVertexAI = type("ChatVertexAI", (), {})
sys.modules.setdefault("langchain_community.chat_models.vertexai", _vx)
import langchain_community.llms as _lcl
if not hasattr(_lcl, "VertexAI"):
    _lcl.VertexAI = type("VertexAI", (), {})
# --------------------------------------------------

from datasets import Dataset
from ragas import evaluate, RunConfig
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)
from app.chain import answer
from app.hybrid_retriever import hybrid_retrieve

os.environ["OPENAI_API_KEY"] = os.getenv("LLM_API_KEY", "")
os.environ["OPENAI_BASE_URL"] = "https://api.groq.com/openai/v1"


def _items_to_context(items) -> str:
    """Convert hybrid_retrieve results to a single text blob."""
    parts = []
    for item in items:
        t = item["type"]
        if t == "procedure_steps":
            parts.append(f"Procedure: {item['procedure']}")
            for s in item["steps"]:
                parts.append(f"Step {s['step_num']}: {s['text']}")
        elif t == "resource":
            parts.append(f"Resources for {item['procedure']}")
            parts.append(f"Tools: {', '.join(item['tools'])}")
            parts.append(f"Parts: {', '.join(item['parts'])}")
            parts.append(f"Specs: {', '.join(item['specs'])}")
        elif t == "procedure_list":
            parts.append(f"Procedures for {item['key']}: "
                         f"{', '.join(item['procedures'])}")
    return "\n".join(parts)


def run_eval(golden_path: str = "data/golden_set.json"):
    with open(golden_path) as f:
        golden = json.load(f)

    print(f"Running evaluation on {len(golden)} questions...\n")

    questions, answers, contexts, ground_truths = [], [], [], []

    for i, item in enumerate(golden, 1):
        q = item["question"]
        gt = item["ground_truth"]
        print(f"  [{i}/{len(golden)}] {q}")

        result = answer(q)
        generated = result["answer"]

        items = hybrid_retrieve(q)
        ctx = _items_to_context(items)

        questions.append(q)
        answers.append(generated)
        contexts.append([ctx])
        ground_truths.append(gt)

    data = {
        "question": questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truth": ground_truths,
    }
    dataset = Dataset.from_dict(data)

    # --- RAGAS SETUP ---
    from langchain_openai import ChatOpenAI
    from ragas.llms import LangchainLLMWrapper
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from langchain_community.embeddings import HuggingFaceEmbeddings

    llm = LangchainLLMWrapper(ChatOpenAI(
        model=os.getenv("LLM_MODEL").replace("groq/", ""), 
        base_url="https://api.groq.com/openai/v1",
        api_key=os.getenv("LLM_API_KEY")
    ))

    embeddings = LangchainEmbeddingsWrapper(HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    ))

    print("\nRunning RAGAS metrics (this uses LLM calls)...")
    result = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ],
        llm=llm,
        embeddings=embeddings,
        run_config=RunConfig(max_workers=1),  # <--- ADD THIS
    )

    print("\n=== Results ===")
    print(result)

    result.to_pandas().to_csv("data/eval_results.csv", index=False)
    print("\nSaved per-question results to data/eval_results.csv")

    return result


if __name__ == "__main__":
    run_eval()