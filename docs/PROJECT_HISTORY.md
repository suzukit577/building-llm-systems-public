# Project history

[日本語](ja/PROJECT_HISTORY.md) · [Documentation](README.md)

This account draws on pre-publication Git history and current documentation. It records changes in purpose, architecture and verification at major milestones, omitting individual commit descriptions.

## Workshop prototype

Development began in May and June 2026 with a workshop prototype for exploring LLM and agent behavior. Small examples covered local models, conversation history, compaction, personas, tools and execution metrics. The implementation kept state transitions visible in code without delegating control to an agent framework.

## Agentic AI curriculum

In September 2026, the material was reorganized into a sequence covering a single agent, retrieval-augmented generation, tool use, evaluation, multiple agents and workplace applications. The interface and chapter materials began sharing chapter data to reduce duplication across examples.

## LLM systems learning lab

In October 2026, the focus shifted from building an agent to building an LLM application as a software system. One sequence connected probabilistic output, deterministic application contracts, context, retrieval, tool permissions, state, evaluation and operations. Explicit boundaries connected a Python FastAPI runtime, React, SQLite and the OpenAI API.

Structured chapter data supplied the handbook index, chapter pages with explanations and experiments, and REST API. Separating the Python control simulator from provider-backed comparison runs made the core materials and checks usable without a key.

## Preparing for publication

Publication preparation covered primarily Japanese reader guides, architecture, design decisions, security, quality evidence, dependencies, SQL conventions and cross-agent review. The server reads API keys from the operating system environment or an untracked dotenv file. It keeps them out of the browser, SQLite, logs and artifacts.

This state forms the starting point for public history. Earlier history remains outside the public repository. Subsequent changes follow normal Git history.

## How to use this history

These milestones describe changes of purpose and design supported by pre-publication history. Use [architecture](ARCHITECTURE.md), [curriculum](CURRICULUM.md), [engineering decisions](ENGINEERING_DECISIONS.md), [security](SECURITY.md) and [quality](QUALITY.md) for current specifications and procedures.
