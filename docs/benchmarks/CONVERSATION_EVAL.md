# Conversation Eval

Model: gemma4:e2b
Evaluation Judge Model: ggozad/prometheus2

## Method 1: Continuous Memory Updates After Every User Message

**Description:** Add, update, or delete memories continuously after processing each user message.

### Evaluation Results:

**Correctness:** 0.20

**Memory Groundedness:** 1.00

**Relevance to Query:** 1.00

## Method 2: End-of-Episode Memory Update with Duplicate Removal

**Description:** Update memories once at the end of the entire episode, ensuring duplicate memories are removed.

### Evaluation Results

**Correctness:** 0.50

**Relevance to Query:** 0.75

**Memory Groundedness:** 1.00