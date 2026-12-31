import json
import os
from pathlib import Path

import mlflow
from dotenv import load_dotenv
from longmemeval_response_generator import OUTPUT_FILE
from mlflow.genai.scorers import (
    Correctness,
    Guidelines,
    RelevanceToQuery,
)
from openai import OpenAI, OpenAIError

# 1. MLflow tracking
db_path = Path(__file__).resolve().parent / "../mlflow.db"
mlflow.set_tracking_uri(f"sqlite:///{db_path}")
mlflow.set_experiment("conversation-evaluation")

# 2. Judge model
load_dotenv()
OPENAI_MODEL = "gpt-6-luna"
LOCAL_OLLAMA_MODEL = "ollama:/ggozad/prometheus2"  #"ollama:/gemma3:4b"
def get_judge_model():
    api_key = os.getenv("OPENAI_API_KEY")
    # No API key: use local Ollama
    if not api_key:
        print("No OpenAI API key found. Using Ollama.")
        return LOCAL_OLLAMA_MODEL

    try:
        client = OpenAI(
            api_key=api_key,
            timeout=10.0,
            max_retries=0
        )

        # Small test request to verify API access and billing
        client.responses.create(
            model=OPENAI_MODEL,
            input="Reply with OK.",
            # max_output_tokens=16
        )

        print(f"OpenAI API available. Using {OPENAI_MODEL}.")
        return f"openai:/{OPENAI_MODEL}"

    except OpenAIError as e:
        print(f"OpenAI unavailable: {type(e).__name__}: {e}")
        print("Falling back to Ollama.")
        return LOCAL_OLLAMA_MODEL


judge_model = get_judge_model()
print("Selected judge:", judge_model)

with open(OUTPUT_FILE, "r") as f:
    records = json.load(f)

eval_data = []

for record in records:
    memories = [
        mem["content"]
        for mem in record["relevant_memories"]
    ]

    eval_data.append({
        "inputs": {
            "question": record["question"],
            "retrieved_memories": memories
        },
        "outputs": record["output"],
        "expectations": {
            "expected_response": record["expected_output"]
        }
    })


scorers = [
    Correctness(model=judge_model),
    RelevanceToQuery(model=judge_model),

    Guidelines(
        name="memory_groundedness",
        guidelines="""
        Evaluate whether the generated answer is supported
        by the retrieved memories.

        - The answer should use information from retrieved memories.
        - The answer should not invent personal facts.
        - If the memories do not contain enough information,
          the answer should acknowledge uncertainty.
        """,
        model=judge_model
    )
]

results = mlflow.genai.evaluate(
    data=eval_data,
    scorers=scorers
)

print("\nEvaluation Results:")
print(results.metrics)