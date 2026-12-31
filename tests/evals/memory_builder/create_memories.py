import asyncio
import datetime
import json
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from nyra.memory.memory_builder import MemoryBuilder
from nyra.models.causalLM import causalLM
from nyra.models.embeddingModel import embeddingModel
from nyra.objects.message import Message

# Configuration
MODEL_NAME = "gemma4:e2b"
EMBEDDING_MODEL_NAME = "Qwen/Qwen3-Embedding-0.6B"

INPUT_FILE = Path(__file__).resolve().parent / "../data/longmemeval_oracle.json"
MEMORY_FILE = "longmemeval_memory.json"

TOP_N_MEMORIES = 10
NUM_CONVERSATIONS = 5


# Model initialization
llm_model = causalLM(model_name=MODEL_NAME)

embedding_model = embeddingModel(
    model_name=EMBEDDING_MODEL_NAME
)


# JSON serialization
def json_serializer(obj: Any) -> Any:
    """Serialize NumPy arrays and byte objects into JSON-compatible values."""

    if isinstance(obj, np.ndarray):
        return obj.tolist()

    if isinstance(obj, bytes):
        return list(np.frombuffer(obj, dtype=np.float32))

    return str(obj)


def load_json(file_path: str) -> Any:
    """Load data from a JSON file."""

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(data: Any, file_path: str) -> None:
    """Save data to a JSON file."""

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            default=json_serializer,
            indent=4
        )


# Memory creation
async def create_episode_memory(
    episode_id: str,
    messages: list[dict]
) -> dict:
    """Create messages and memories for a conversation episode."""
    
    memory_builder = MemoryBuilder(
        llm_model=llm_model,
        embedding_model=embedding_model
    )

    all_messages = [
        Message(
            message_id=str(uuid.uuid4()),
            episode_id=episode_id,
            timestamp=datetime.datetime.now(),
            role=message.get("role", "user"),
            content=message.get("content", "")
        )
        for message in messages
    ]

    
    memories = []
    # NOTE: loop through each user message and have the same logic as app.py
    for i, message in enumerate(all_messages):
        context = []
        query = message.content

        # have the last 10 messages in context
        context_messages = all_messages[max(0, i - TOP_N_MEMORIES):i]
        context.extend([{'role': msg.role, 'content': msg.content} for msg in context_messages])

        # add memories to context
        memories_str = ""
        for memory in memories:
            memories_str += "Memory id: " + memory.memory_id + "\t Memory: " + memory.content + "\n"

        if memories_str:
            mem_result = f"Tool: db_search, Arguments: {{'query': {query}}}, Result: {memories_str}\n"
            context.append({'role': 'user', 'content': mem_result})

        try:
            # Process memory updates
            memory_dict = await memory_builder.process_memory(
                context=context,
                episode_id=episode_id
            )
            
            # Step 5a: Delete memories
            for memory in memory_dict.get("delete", []):
                # delete memory from context
                memories = [msg for msg in memories if getattr(msg, "memory_id", None) != memory.memory_id]

            # Step 5b: Update memories
            for memory in memory_dict.get("update", []):
                # update memory in context
                for i, old_mems in enumerate(memories):
                    if getattr(old_mems, "memory_id", None) == memory.memory_id:
                        memories[i] = memory

            # Step 5c: Add memories
            # add memories to context
            for memory in memory_dict.get("add", []):
                memories.append(memory)

        except ValueError as e:
            print(f"Error processing memory updates: {e}")

    print(f"Episode ID: {episode_id}, Memories: {[memory.content for memory in memories]}")

    return {
        "episode_id": episode_id,
        "messages": [asdict(message) for message in all_messages],
        "memories": [asdict(memory) for memory in memories]
    }


async def save_conversations(conversations: list[dict]) -> None:
    """Generate and save memories for the selected conversations."""

    memory_data = []

    for conversation in conversations[:NUM_CONVERSATIONS]:

        for episode_id, session in zip(
            conversation["haystack_session_ids"],
            conversation["haystack_sessions"]
        ):
            episode_memory = await create_episode_memory(
                episode_id,
                session
            )

            memory_data.append(episode_memory)

    save_json(memory_data, MEMORY_FILE)


# Main execution
async def main() -> None:
    """Execute the complete memory and response generation pipeline."""

    conversations = load_json(INPUT_FILE)

    #Create and save memories.
    await save_conversations(conversations)


if __name__ == "__main__":
    asyncio.run(main())
