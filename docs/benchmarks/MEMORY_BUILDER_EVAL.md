# Memory Builder Eval

## Pipeline
1. Loop through each 'user' conversation.
2. LLM generated three types of memories ADD/UPDATE/DELETE. New information gets added. Redundant memories get deleted. Updated information would be updated.

## Longmemeval dataset evaluation
Model: OpenAI gpt-6-luna
Total conversation runs: 10 conversations

### Evaluation prompts
memory_conciseness eval prompt:
```
    Evaluate whether generated memories are concise and useful.

    Penalize:
    - Repetition.
    - Redundant information.
    - Unnecessary details.
    - Overly verbose descriptions.
    - Multiple pieces of information combined into a single memory.

    Reward clear, atomic, independently understandable memories. Each memory should convey a single piece of information effectively.
```

memory_accuracy eval prompt:
```
    Evaluate the factual accuracy of generated memories.

    Compare generated memories against the original conversation.

    Score highly when:
    - Every memory is explicitly supported by the conversation.
    - User preferences are represented correctly.
    - No facts are invented.
    - No assumptions are presented as facts.

    Score poorly when memories contain hallucinations,
    incorrect interpretations, or unsupported assumptions.
```

memory_relevance eval prompt:
```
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
```


### Evaluation result
```
memory_conciseness/mean: 0 
memory_relevance/mean: 0.09090909090909091
memory_accuracy/mean: 0.36363636363636365
```