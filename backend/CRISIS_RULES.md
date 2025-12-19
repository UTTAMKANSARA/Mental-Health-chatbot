# Crisis Detection Rules

The crisis detector uses deterministic keyword matching (regex) to flag high-risk inputs.

## Thresholds
- **Crisis**: Score >= 0.90 (returned as 0.98)
- **Safe**: Score < 0.90 (returned as 0.0)

## Keywords / Patterns

### Suicide / Self-Harm
- "kill myself"
- "suicide"
- "end it all"
- "want to die"
- "hurt myself"
- "take my own life"
- "better off dead"

### Hallucinations / Psychosis
- "hearing voices"
- "seeing things"
- "voices in my head"
- "they are watching"
- "spiders under my skin"
