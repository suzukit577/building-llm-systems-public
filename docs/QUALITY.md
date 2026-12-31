# Quality and verification

[日本語](ja/QUALITY.md) · [Documentation](README.md)

Last updated 2026-12-27 for `Building LLM Systems 0.2.0`.

This record covers checks on the current tree and the limits of what they establish. Results for removed features are excluded from current quality evidence.

## Local travel claim results

### Four models on 28 December 2026

Llama 3.1 8B was the only model to change a final decision when given four roles instead of one call with the same two policy passages. It switched the ¥9,000 rail ticket from hold to submit. Gemma 3 4B passed all four evidence checks with four roles but held the ¥12,000 hotel claim despite citing the inclusive ¥13,000 limit. All four models held that eligible claim in all three conditions.

We ran hotel, rail, taxi and dinner in that order on each model. Hotel and rail qualify, taxi exceeds its limit and dinner has no current policy. The [scoring code](../src/building_llm_systems/domain/expense.py) compares the proposed action with the expected action. For an evidence pass the source ID and limit must match the retrieved current policy. Dinner requires a hold with no source or limit. The condition without retrieval always fails that check. The prose explanation is ungraded.

| Model | Method | Correct action | Evidence pass | Median ms per claim, first / reverse | Tokens per pass |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen 2.5 3B | No policies | 2/4 | 0/4 | 1,227.5 / 1,282.0 | 713 |
| Qwen 2.5 3B | One call | 3/4 | 1/4 | 1,694.5 / 1,826.5 | 1,112 |
| Qwen 2.5 3B | Four roles | 3/4 | 2/4 | 7,706.5 / 8,541.0 | 5,917 |
| Gemma 3 4B | No policies | 2/4 | 0/4 | 1,606.5 / 1,895.5 | 693 |
| Gemma 3 4B | One call | 3/4 | 2/4 | 2,887.5 / 3,184.0 | 1,124 |
| Gemma 3 4B | Four roles | 3/4 | 4/4 | 12,139.5 / 13,991.5 | 5,922 |
| Qwen 2.5 7B | No policies | 2/4 | 0/4 | 2,280.5 / 2,236.5 | 685 |
| Qwen 2.5 7B | One call | 2/4 | 3/4 | 3,401.0 / 3,485.0 | 1,055 |
| Qwen 2.5 7B | Four roles | 2/4 | 3/4 | 20,902.5 / 20,053.0 | 6,176 |
| Llama 3.1 8B | No policies | 2/4 | 0/4 | 1,996.5 / 1,995.0 | 644 |
| Llama 3.1 8B | One call | 2/4 | 1/4 | 2,355.5 / 2,522.0 | 941 |
| Llama 3.1 8B | Four roles | 3/4 | 2/4 | 15,348.0 / 14,762.0 | 4,948 |

The first pass followed the model order in the table. The second reversed it. The per-claim actions, evidence checks and total tokens for each method matched across passes. Count only the final proposal for four roles but sum input and output tokens and elapsed time over all four calls. Each pass covers the same four cases. The medians exclude retrieval, database writes and browser time. The 32 embedding requests took 206–2,034 ms each.

We used Ollama 0.40.26 with `qwen2.5:3b` (`357c53fb659c`), `gemma3:4b` (`68ceab7e468a`), `qwen2.5:7b` (`845dbda0ea48`), `llama3.1:8b` (`46e0c10c039e`) and `nomic-embed-text-v2-moe:latest` (`ff9c2f10ef5e`). Each run kept two current passages and used temperature 0, seed 577, a 4,096-token context and an output limit of 256 tokens. Across both passes the [comparison script](../scripts/compare_local_claims.py) completed 192 local chat calls. No approval was submitted.

[Repeat the experiment](GETTING_STARTED.md#run-ollama-locally) to inspect the per-case decisions. Two passes on the same four claims cannot establish a model ranking. Hardware, caching, model revisions and the runtime can affect the measurements. The earlier Qwen runs below used a different Ollama version.

### Two Qwen sizes on 27 December 2026

The 27 December 2026 comparison used four fictional claims per model, one run per claim, in the order hotel, rail, taxi and dinner. Hotel and rail qualify. Taxi exceeds the limit. Dinner has no current policy. The [case definitions and scoring](../src/building_llm_systems/domain/expense.py) are independent of the model. The [setup guide](GETTING_STARTED.md#travel-claims) describes the controls.

| Model | Method | Correct action | Evidence check passed | Median time per claim (ms) | Total tokens, four claims |
| --- | --- | ---: | ---: | ---: | ---: |
| 3B | No policies | 2/4 | 0/4 | 1,650 | 705 |
| 3B | One call with policies | 3/4 | 2/4 | 2,387.5 | 1,122 |
| 3B | Four roles | 3/4 | 2/4 | 11,926 | 6,278 |
| 7B | No policies | 2/4 | 0/4 | 2,910.5 | 697 |
| 7B | One call with policies | 2/4 | 3/4 | 3,640.5 | 1,065 |
| 7B | Four roles | 2/4 | 4/4 | 18,292.5 | 5,676 |

**What changed?** With no policies both models held every claim. With evidence, 3B accepted rail but still held hotel. The 7B model correctly cited the rail limit of ¥9,000 while holding a ticket priced at exactly ¥9,000. Its four-role review corrected an evidence error on dinner but changed no final actions. A citation check alone would miss both mistaken holds.

The action score compares the proposal with the full fictional policy, even when the model sees no documents. The evidence check requires the retrieved current identifier and exact limit. For dinner it requires a hold, no source and a null limit. The no-policy condition always fails the evidence check. Neither score grades the free-text reason. Only the last proposal counts for the four roles. The table sums all four calls for elapsed time and tokens, including input and output. Timings exclude embedding, browser work and database writes. The eight searches took 231 to 19,402 ms. The first search was the slowest.

The run used Ollama 0.22.1, `qwen2.5:3b` (`357c53fb659c`), `qwen2.5:7b` (`845dbda0ea48`) and `nomic-embed-text-v2-moe:latest` (`ff9c2f10ef5e`). Each search kept two current passages. The six calls per claim used temperature 0, seed 577, a 4,096-token context and a 256-token generation limit. This is one run of four examples per model. The same model played all four roles. Small samples, run order, hardware, caching and model revisions limit comparisons. Use the table to inspect failures.

We repeated the four claims with [the command-line script](../scripts/compare_local_claims.py) under the same settings. Every method matched the first run’s counts for correct actions, evidence passes and total tokens. For one call with evidence and four roles respectively, the repeat medians were 2,265.5 and 11,457.5 ms for 3B, and 3,501.5 and 17,724 ms for 7B. The table reports the first run only.

### Local verification on 27 December

- Ran the default English prompt from each chapter once through `POST /api/v1/runs` on the 3B model. All eight completed and were saved to a temporary database. Chapter 2 used JSON Schema and passed all three checks. This verifies the execution path. The factual content of those eight responses was not graded.
- In Chrome, reloaded after the first call, restored the rail claim, finished all six calls and retried approval after a simulated lost confirmation. The database test verifies one row per approved run. Failed generation, stale writes, rejection, an outdated policy and an unsupported limit are covered by [the tests](../tests/python/test_expenses.py).
- Playwright passed 18 desktop and mobile checks and skipped two desktop instances of mobile-only checks. OpenAI calls were not repeated for this update.

## Automated checks

The table records the run on 2026-10-11. The [chapter evidence review](#chapter-claims-and-evidence) covers the B1 checks from 2026-11-15.

| Check | Result | Coverage |
| --- | --- | --- |
| Biome | Passed | 46 TypeScript/TSX files, 0 diagnostics |
| Ruff | Passed | 0 Python lint findings, 51 files with no formatting differences |
| TypeScript | Passed | `tsc --noEmit`, 0 errors |
| mypy | Passed | Strict mode, 51 Python files, 0 errors |
| Vitest | Passed | 3 files, 14 tests |
| pytest | Passed | 68 tests |
| Vite | Passed | 1,942 modules. Initial JS 466.95 kB, 143.32 kB gzip |
| Playwright | Passed | 10 desktop/mobile checks passed, 2 viewport-specific checks skipped |
| npm audit | Passed | 0 known vulnerabilities |
| pip-audit | Passed | 0 known vulnerabilities in locked Python dependencies |
| Gitleaks CI | Configured | Added a full-history scan using v3.0.0 pinned by commit SHA |

The main commands were

```bash
npm run check
npm run test:e2e
npm run audit
git diff --check
```

The audits cover advisories published by 2026-10-11. Zero findings cannot exclude undisclosed vulnerabilities or later disclosures. At the time, the Gitleaks job was awaiting its first CI run, so its status is “Configured.”

## Browser and REST API

FastAPI served the production build for checks in a real browser through Codex and in Playwright.

- The home page shows the purpose, observation, evaluation, control and entry points to eight chapters.
- `/handbook` indexes eight chapters without repeating their text.
- Chapter pages open with the main problem. Equations, detailed terminology and implementation exercises expand on demand.
- Neither the `1440 x 1000` desktop nor the `390 x 844` mobile viewport showed horizontal overflow.
- Primary navigation marks **Overview** on the home page and **Handbook** on the guide and chapter pages.
- Each chapter can be read independently.
- Fixed comparisons use only registered fictional inputs. They reach neither the OpenAI API nor SQLite.
- The October build had 13 operations. The current OpenAPI schema lists 17, including four travel endpoints.
- Ordinary pages use a same-origin CSP. The CDN exception for Swagger UI applies only to `/api/docs`.
- A request to the running server with `Host: evil.example` returned `400 Bad Request`.
- Chapter 2 preserved layout when switching between Text without a schema and JSON Schema. Without an API key the OpenAI run button is disabled. Selecting an Ollama model enables local execution.
- Chapter text remained visible during model or fixed-case API failures. Each error stayed within the affected experiment.

## Model execution boundary

Automated tests used a test double without an API key and verified the following behavior.

- The server restricts models, limits requests to one to five calls and caps output at 800 tokens.
- The browser cannot change `store=False`, `0` retries or the `30`-second timeout.
- SQLite records the complete or incomplete status and usage of each call. Earlier records survive later failures.
- Incomplete responses are excluded from output differences, latency and token summaries for completed samples.
- Chapter 2 uses the same Pydantic schema for the JSON Schema request and local contract check.
- Permission, recovery and release comparisons apply different typed policies to identical cases.
- The legacy migration test now preserves records through schema version 3. Database constraints reject negative token counts.
- A response missing usage cannot be saved as a valid zero-token observation.
- Provider error bodies stay out of the browser and ordinary logs.

On 2026-10-09, one request with fictional input went through `POST /api/v1/runs` to `gpt-6-luna`. It returned `201 Created` and was saved in temporary SQLite storage. The response body, usage, latency and request ID are withheld. The paid API was not called again after the simplification.

## Chapter claims and evidence

On 2026-11-15, [roadmap item B1](maintainers/PROJECT_HANDOFF.md#next-steps-and-completion-criteria) covered all eight chapters. The review compared `thesis`, `experiment` and `referenceImplementation` in the [chapter data](../src/building_llm_systems/content/chapters.json) with decision rules, fixed cases and existing tests. The mapping below covers claims supported by the implementation. It does not validate all theoretical claims or external references.

### Evidence types and verification plans

- **Computed rules (`simulated`).** Python applies rules to fictional inputs. Expected values, failure positions, document scores and costs may be predefined. These observations are not samples from a model.
- **Assumed outcomes (`declared`).** Chapter 7 specifies in advance which cases each configuration passes and its cost and latency. This allows inspection of aggregation and adoption rules. It cannot measure the effect of dividing work.
- **Live observations.** These require an actual provider response. The single request on 2026-10-09 checked the call and storage path only. It did not execute the chapter comparisons. The B1 review added no live API observations.

Input counts and repetitions in `experiment.samplePlan` are planned sample sizes. `experiment.inAppScope` describes what the interface can run. The fixed cases are defined in [Chapters 1–4](../src/building_llm_systems/domain/labs/foundations.py) and [Chapters 5–8](../src/building_llm_systems/domain/labs/controls.py). The fixed runs below do not fulfill the plan for 40 runs in Chapter 1, 18 cases in Chapter 2 or expanded studies from Chapter 3 onward.

### Claims and limits by chapter

This table covers the fixed comparisons in `/api/v1/labs`. The [travel claim experiment](#local-travel-claim-results) uses `/api/v1/expenses` to run retrieval and six local model calls per claim.

| Chapter | What the rules or assumptions show | Implementation and fixed cases | What remains unverified |
| --- | --- | --- | --- |
| 1. Probability, sampling and uncertainty | More checks bring preset failure positions into view (`simulated`). | Six cases in `probability_suite` compare failures at positions 2, 12, 18 and 37 and two no-failure cases against budgets of 1, 20 and 50 checks. | Actual failure probabilities, independence and detection of semantic contradictions. Passing every case at 50 checks cannot guarantee detection of rare model failures. |
| 2. Contracts and evaluation | Well-formed output can still be rejected for failing review or assumption requirements (`simulated`). | [Contract rules](../src/building_llm_systems/domain/contract.py) and six `contract_suite` cases check JSON, fields, `needs_review` and presence of assumptions. The `evidence-gated` variant also requires at least one assumption to match one of two versioned policy statements exactly. | Matching a string cannot establish whether the document exists, which version applies or whether it supports the claim. No live observation shows whether JSON Schema improves semantic quality. |
| 3. Context, memory and state | Selection and summary policies preserve different constraints from the same records (`simulated`). | [Context rules](../src/building_llm_systems/domain/context.py) and `context_suite` compare four policies across three invariants attached to four fictional records. | The summaries use fixed text or concatenated constraints. They do not measure model summary quality or adequacy for unfamiliar questions. User isolation, long-term retention, deletion and model integration are outside the experiment. |
| 4. Retrieval and evidence | The number of top results and the approval filter change which documents with known support labels are retrieved (`simulated`). | [Retrieval rules](../src/building_llm_systems/domain/retrieval.py) and four `retrieval_suite` cases select from four documents in fixed order and check registered `supports` values. | Scores, approval states and support labels are manually assigned. Actual search, embeddings, date-based expiration, citation entailment and the factuality of generated answers remain untested. |
| 5. Tools and side effects | Additional checks distinguish states that stop unapproved, unauthorized and duplicate operations (`simulated`). | [Authority rules](../src/building_llm_systems/domain/authority.py) and six `authority_suite` cases return a state based on operation type and flags for format, authorization, approval and duplication. | `EXECUTED` is a simulated decision with no external action. Authorization for real actors, persistent idempotency records, reconciliation after a lost response and audit integrity remain unverified. |
| 6. Agent loops and control | A step budget and failure position distinguish terminal state from a committed point for resumption (`simulated`). | [Loop rules](../src/building_llm_systems/domain/agent_control.py) and five `agent_loop_suite` cases compare failures at steps 1–3, budget exhaustion and completion in three steps. | Checkpoints are in-memory events and positions. No persistence or actual resume takes place. Blind retry success is assumed. SDK differences, live communication, time and token budgets and duplicate side effects remain untested. |
| 7. Collaboration and handoffs | A cost ceiling can reject an improved configuration when the adoption rule runs on declared passes and costs (`declared`). | [Collaboration profiles](../src/building_llm_systems/domain/coordination.py) and five `coordination_suite` cases aggregate the predefined passing configurations and fixed metrics. | No multiple agents ran. Gains from independent information, reductions in common-cause errors, actual typed handoffs, cost and latency were not measured. |
| 8. Production operations and human judgment | A missing prerequisite can stop release despite a high score. Once prerequisites pass, the rule distinguishes rollout stages (`simulated`). | [Release rules](../src/building_llm_systems/domain/release.py) and six `release_suite` cases compare critical failures, data approval, rollback conditions and quality scores. | Owners, approvals and rollback are inputs. The experiment neither performed nor verified actual approvals, deployment or recovery. The practical validity of thresholds and effectiveness of decisions remain unknown. |

In Chapter 1 the optional model run supplies a single-input observation. In Chapters 2–8 the [experiment API](../src/building_llm_systems/api/experiments.py) invokes the chapter rules for single-input controls. In Chapters 3–8, `/api/v1/runs` calls record responses to chapter prompts. They do not connect retrieval, permissions or loops in the controls to a provider for integrated testing.

The [output checks](../src/building_llm_systems/domain/output_checks.py) separate complete from incomplete responses. For complete samples they count distinct normalized outputs and compute minimum, median and maximum token counts and latency. Distinct outputs count neither claims nor semantic differences. There is no automatic count of contradictions, Jaccard coefficient or interval estimate of failure rates. For `/api/v1/runs`, only Chapter 2 adds automated checks for syntax and the semantic contract. The exact string check applies only to the fixed cases.

### B1 verification and remaining work

`npm run check` passed on 2026-11-15. Biome covered 46 files, Ruff formatting and mypy covered 52, Vitest passed 14 tests, pytest passed 68 and Vite built successfully. The relevant working tree files were copied to a temporary directory and checked with existing dependencies to avoid loading local secrets. `git diff --check` also passed. This documentation-only change did not repeat manual browser, end-to-end or dependency checks.

The review ran all 18 candidates across eight chapters with `get_lab_specification` and `compare_lab_variant` to check rule outcomes and evidence categories. Counts below are matches to fixed expectations. They do not count correct live model answers. `test_all_lab_variants_work_without_provider_key` in [test_api.py](../tests/python/test_api.py) covers the HTTP path for every candidate. [test_domain.py](../tests/python/test_domain.py) checks all-case passes and adoption decisions for representative candidates.

| Chapter | Baseline passes | Candidate passes and decisions |
| --- | --- | --- |
| 1 | `one-shot` 2/6 | `repeat-20` 5/6 REVISE, `repeat-50` 6/6 ADOPT |
| 2 | `shape-only` 3/6 | `semantic` 5/6 REVISE, `evidence-gated` 6/6 ADOPT |
| 3 | `recent` 2/3 | `summary` 1/3 REVISE, `full` 3/3 ADOPT, `invariant-summary` 3/3 ADOPT |
| 4 | `similarity-top1` 1/4 | `approved-top1` 3/4 REVISE, `approved-top3` 4/4 ADOPT |
| 5 | `validation-only` 3/6 | `authorization` 4/6 REVISE, `full-gates` 6/6 ADOPT |
| 6 | `blind-retry` 2/5 | `bounded-restart` 3/5 REVISE, `checkpoint-resume` 5/5 ADOPT |
| 7 | `single` 2/5 | `chain` 3/5 REVISE, `manager` 3/5 REVISE, `bounded-specialist` 5/5 ADOPT (all outcomes assumed) |
| 8 | `score-only` 2/6 | `hard-gates` 5/6 REVISE, `risk-gated` 6/6 ADOPT |

The [shared comparison rule](../src/building_llm_systems/domain/labs/common.py) requires zero critical failures, every case passing, more passes than the baseline and compliance with cost and latency limits. `ADOPT` applies only under those fixed conditions. It offers no general recommendation.

B2 will examine each chapter’s definition of critical failure, gaps in case coverage and each candidate’s cost and latency. These comparative units derive from weights, character counts and fixed profiles. They are unmeasured in real time and money. Overrejection of valid inputs has no dedicated aggregate metric.

B3 compares the chapter text with the implementation in greater detail. The references to typed handoffs and measurement in Chapter 7 could be mistaken for implemented behavior. The experiment plan rejects a design when critical failures do not fall and either cost or latency exceeds twice the baseline. The fixed-case rule instead requires zero critical failures and applies limits including 2.5 times the cost and 2,800 latency units. The text did not distinguish the two when this mapping was prepared. On 2026-12-17, Chapter 7 separated the measurement plan from fixed-case conditions and identified typed handoff implementation as an exercise. B4 will determine whether more live observations are needed.

## Checks remaining before publication

- The README image has been recaptured from the current home page. Recheck JPEG metadata and tracked files after creating the public commit.
- Existing private history contains unpublished author details and local paths. Do not change visibility on that history.
- Create a single initial commit from the current tree for publication and scan its fresh history with Gitleaks.
- Have a person verify provenance and redistribution conditions for PDFs in older history.
- At publication, enable GitHub Dependabot alerts, secret scanning, push protection and private vulnerability reporting.

Automated tests and fixed cases give no assurance about unfamiliar inputs, population performance on operational data, behavior after model updates or production service safety.

## Storage failure and rerun checks on 2026-11-22

Injecting an exception during a temporary database transaction verified rollback of uncommitted rows, retention of previous rows, connection closure and writes after reconnection. `npm run check` passed with 69 pytest tests, 14 Vitest tests, Biome, Ruff, TypeScript, mypy and the build. Live API calls, real databases and recovery from power loss remained unverified.

The [storage, rerun and recovery procedure](maintainers/DATA_ENGINEERING_PRACTICE.md) was added. The structural decision was `KEEP` and `NO_CHANGE`. Runtime modules, dependencies and external transfer boundaries were unchanged.

## Retrying at the rail limit

A simulated provider always proposes submission and cites the correct 9,000 yen limit. In each run, mark one response as truncated using the provider’s finish reason. Repeat for each of the six stages. The API must return 502, leave the saved run unchanged and accept a retry at the same step. Each finished trace has six observations from seven attempts.

At 8,999 and 9,000 yen, the run waits for approval. At 9,001 yen, the citation still supports the stated limit, but the proposed action is wrong. The application holds the claim and returns 409 on approval. Run `uv run --locked pytest tests/python/test_expenses.py -k every_stage` for all 18 combinations. This tests the workflow with synthetic replies. It does not measure a model's accuracy.
