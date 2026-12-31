# Conversation Eval

Model: gemma4:e2b

## Method 1: Continuous Memory Updates After Every User Message

**Description:** Add, update, or delete memories continuously after processing each user message.

### Evaluation Results:

**Evaluation Judge Model:** ollama:/ggozad/prometheus2

**Correctness:** 0.20

**Memory Groundedness:** 1.0

**Relevance to Query:** 1.0

## Method 2: End-of-Episode Memory Update with Duplicate Removal

**Description:** Update memories once at the end of the entire episode, ensuring duplicate memories are removed.

### Evaluation Results

**Evaluation Judge Model:** openai gpt-6-luna

**Correctness:** 0.2

**Relevance to Query:** 1.0

**Memory Groundedness:** 0.8