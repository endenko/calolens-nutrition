# AI Pipeline & Nutrition Rules
- Pipeline: Image QC -> Preprocess -> YOLO Segmentation / VLM / Depth Estimation -> Fuse -> Portion Estimation -> Clarification Questions -> Nutrition DB Lookup -> Deterministic Decimal Calculation -> User Confirmation -> Save.
- Provider seam: `FoodRecognitionProvider` ABC, `PortionEstimator` Protocol, `ClarificationEngine` Protocol in `backend/app/services/ai_provider.py`.
- Research interfaces: `ai/inference/interfaces.py` (`BoundingBox`, `DetectedFoodInstance`, `DepthSummary`, `VLMFoodHypothesis`, `PortionEstimate`, `HybridInferenceResult`).
- Hard Rules: Decimal arithmetic only; missing nutrients stay `None` (never 0); `ml -> g` requires `density_g_per_ml`; household units require documented `ServingConversion`; never double-count composite dish + ingredients; never fabricate AI predictions or calorie numbers; never save unconfirmed scans to `meals`.
