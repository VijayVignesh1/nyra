import json
import os
from pathlib import Path

import mlflow
from create_memories import MEMORY_FILE
from dotenv import load_dotenv
from mlflow.genai.scorers import Guidelines
from openai import OpenAI, OpenAIError

# 1. MLflow tracking
db_path = Path(__file__).resolve().parent / "../mlflow.db"
mlflow.set_tracking_uri(f"sqlite:///{db_path}")
mlflow.set_experiment("memory-builder-evaluation")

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

with open(MEMORY_FILE, "r") as f:
    records = json.load(f)

eval_data = []

for record in records:
    conv_string = ""
    for message in record["messages"]:
        if message["role"] == "user":
            conv_string += f'{message["role"]}: {message["content"]}\n\n'

    mem_string = ""
    for memory in record["memories"]:
        mem_string += f'{memory["content"]}\n\n'
    eval_data.append({
        "inputs": {
            "conversation": f"""
            {conv_string}
            """
        },
        "outputs": {
            "memories": f"""
            {mem_string}
            """
        },
    })


memory_accuracy = Guidelines(
    name="memory_accuracy",
    guidelines="""
    Evaluate the factual accuracy of generated memories.

    Compare generated memories against the original conversation.

    Score highly when:
    - Every memory is explicitly supported by the conversation.
    - User preferences are represented correctly.
    - No facts are invented.
    - No assumptions are presented as facts.

    Score poorly when memories contain hallucinations,
    incorrect interpretations, or unsupported assumptions.
    """,
    model=judge_model
)

memory_relevance = Guidelines(
    name="memory_relevance",
    guidelines="""
    Evaluate whether generated memories contain information
    worth retaining for future conversations.

    Consider:
    - Long-term user preferences.
    - Ongoing projects.
    - Repeated interests.
    - Important personal context.
    - Important dates and timeline.
    - Important contextual events or milestones.

    Penalize trivial, temporary, or irrelevant details.
    """,
    model=judge_model
)

memory_conciseness = Guidelines(
    name="memory_conciseness",
    guidelines="""
    Evaluate whether generated memories are concise and useful.

    Penalize:
    - Repetition.
    - Redundant information.
    - Unnecessary details.
    - Overly verbose descriptions.
    - Multiple pieces of information combined into a single memory.

    Reward clear, atomic, independently understandable memories. Each memory should convey a single piece of information effectively.
    """,
    model=judge_model
)

scorers = [
    memory_accuracy,
    memory_relevance,
    memory_conciseness
]

results = mlflow.genai.evaluate(
    data=eval_data,
    scorers=scorers
)

print("\nEvaluation Results:")
print(results.metrics)