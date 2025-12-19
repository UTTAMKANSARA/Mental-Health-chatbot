# Known Issues & Bugs

## 1. Safety Filter False Positives
- **Severity**: Low
- **Description**: The safety filter uses simple keyword matching (regex). It might block legitimate discussions about medication if the user uses phrases like "take a dose of reality" (metaphorical) or discusses past prescriptions harmlessly.
- **Mitigation**: Move to a context-aware safety classifier (LLM-based or BERT-based).

## 2. RAG Latency
- **Severity**: Medium
- **Description**: The retrieval step adds ~200-500ms latency. On CPU, the embedding generation is the bottleneck.
- **Mitigation**: Cache embeddings for frequent queries or use a lighter model (e.g., ONNX quantized).

## 3. Triage Queue Persistence
- **Severity**: Medium
- **Description**: Triage queue is file-based (`triage.json`). High concurrency writes will cause race conditions and data loss.
- **Mitigation**: Migrate to Redis or a database (PostgreSQL) for production.

## 4. Mobile App Networking
- **Severity**: High (for dev)
- **Description**: Android Emulator localhost mapping (`10.0.2.2`) is hardcoded. Will fail on physical devices.
- **Mitigation**: Make API URL configurable via settings.
