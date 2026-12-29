# AGENTS.md — CaloLens Development Agent Operating Guide

This file is mandatory reading for every AI coding agent working in the **CaloLens** repository.

## 1. Session Startup Checklist

1. Read `AGENTS.md` (this file).
2. Read `docs/CaloLens-Vault/00-Home/Current-Progress.md` and `docs/CaloLens-Vault/00-Home/Next-Actions.md`.
3. Inspect the **Graphify** knowledge graph (`graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`) via `graphify query`, `graphify outline`, or `graphify path` before significant architectural changes.
4. Activate this project in **Serena MCP** (`initial_instructions` → `activate_project`) and use symbol-level navigation/editing whenever available.
5. Check relevant ADRs and specs inside `docs/CaloLens-Vault/` before editing shared interfaces.

## 2. Three-Tool Development Workflow

```text
Read Obsidian Vault -> Query Graphify -> Inspect Symbols via Serena -> Plan Change
-> Implement -> Test/Verify -> Update Graphify -> Update Obsidian & Serena Memories
```

- **Serena MCP**: Semantic symbol inspection, reference lookup before editing shared functions, targeted edits, and persistent project memories (`.serena/`).
- **Graphify**: Structural + semantic knowledge graph (`graphify-out/`). Run `./scripts/update_graph.ps1` after significant code changes. Always keep `EXTRACTED` (code AST) distinct from `INFERRED` relationships.
- **Obsidian Vault (`docs/CaloLens-Vault/`)**: Pure Markdown with 9 required YAML frontmatter fields (`title`, `status`, `phase`, `created`, `updated`, `tags`, `dependencies`, `related_files`, `verification_status`) and `[[WikiLinks]]`. Must remain readable without Obsidian installed.

## 3. Hard Architectural Invariants

- **Deterministic Nutrition Engine**: All calorie and macro calculations live in `backend/app/services/nutrition_calculator.py` using Python `Decimal` arithmetic. Never let an LLM invent calorie numbers when a database record exists.
- **Missing Nutrients Stay `None`**: Never silently coerce missing nutrient values (`null` / `None`) to `0`.
- **No Fabricated Results**: Never generate fake AI food detections, random calorie numbers, fake progress percentages, or fabricated research metrics.
- **Honest Uncertainty**: Always label estimated weights/calories as estimates with `[min, max]` ranges; never call them measured values or statistical confidence intervals unless validated on a benchmark dataset.
- **No Double Counting**: For composite dishes (e.g., *cơm tấm*), choose one strategy per dish — either the composite record or its individual components, never both.
- **Strict Separation**: Keep production app code (`backend/`, `apps/mobile/`) decoupled from research experiments (`ai/`, `datasets/`).
- **Security & Privacy**:
  - Never commit `.env`, API keys, tokens, personal user photographs, or raw database dumps.
  - Never place `SUPABASE_SERVICE_ROLE_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `USDA_FDC_API_KEY` inside Flutter (`apps/mobile/`).
  - Never save unconfirmed AI predictions into the confirmed meal diary (`meals` / `meal_items`).
  - Enforce RLS for every private user table in Supabase PostgreSQL (Phase 03+).

## 4. 30 Mandatory Development Rules

1. Read `AGENTS.md` before starting work.
2. Read `Current-Progress.md` and `Next-Actions.md`.
3. Inspect the Graphify knowledge graph before making significant architectural changes.
4. Use Serena for semantic code analysis whenever available.
5. Maintain the Obsidian knowledge vault.
6. Keep application code and AI research experiments separate.
7. Never place API keys inside mobile application code.
8. Never fabricate food recognition results.
9. Never fabricate calorie values.
10. Never silently overwrite user-confirmed information.
11. Never treat predicted weight as measured weight.
12. Implement all important calculations as deterministic, reusable and independently testable functions.
13. Maintain consistent nutrition units (`g`, `ml`, `kcal`, `kJ`, `mg`).
14. Prevent duplicate food counting.
15. Support user correction at every important AI stage.
16. Keep model version and nutrition source information.
17. Implement loading, empty, offline and error states.
18. Test each phase before marking it as completed.
19. Keep mock data restricted to development and tests.
20. Preserve backward compatibility for existing records (including meal nutrition snapshots).
21. Protect personal photographs and health-related data.
22. Do not add unnecessary frameworks or dependencies.
23. Do not train models on personal data without explicit informed consent.
24. Do not make unsupported medical recommendations.
25. Report limitations honestly.
26. Do not publish or deploy external paid services without explicit authorization.
27. Do not commit secrets or personal datasets.
28. Optimize token usage by retrieving only relevant documents, code symbols and knowledge graph sections.
29. Record important architectural decisions as ADRs in `docs/CaloLens-Vault/09-Decisions/`.
30. Maintain a reproducible development environment.

## 5. Verification Commands (Windows PowerShell 5.1)

```powershell
# Backend tests & lint
backend/.venv/Scripts/pytest.exe backend/tests -v
backend/.venv/Scripts/ruff.exe check backend/app backend/tests ai/inference

# Graphify update & health check
powershell -ExecutionPolicy Bypass -File scripts/update_graph.ps1

# Flutter (once Flutter SDK is installed)
cd apps/mobile; flutter analyze; flutter test
```

## 6. Phase Completion Report Template

At the end of every phase, report:
- Phase name
- Implemented functionality
- Created files
- Modified files
- Database changes
- API changes
- Tests executed
- Test results
- Known limitations
- Serena usage status
- Graphify update status
- Obsidian documentation status
- Next recommended implementation step

Never mark a phase as completed solely because its source files have been generated.
