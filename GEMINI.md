# Vault Schema & Knowledge Compiler Protocol (GEMINI.md)

Welcome to the **Knowledge Compiler** vault. This repository is maintained collaboratively where **Obsidian is the IDE, the LLM is the maintenance programmer, and the markdown wiki is the persistent codebase**.

This vault follows the open standard defined by the **Open Knowledge Format (OKF v0.3)** and Andrej Karpathy's compiled LLM-wiki paradigm.

---

## 🏛 Architecture & Layering

1. **`raw/` (Raw Sources)**:
   - Immutable source materials (clipped web articles, papers, transcripts, PDFs, raw notes).
   - The LLM reads from these files as the source of truth, but **never modifies them**.
   - `raw/assets/`: Downloaded local images, diagrams, and attachments.

2. **`wiki/` (Persistent Knowledge Base)**:
   - Structured, interlinked markdown pages completely maintained by the LLM.
   - `wiki/sources/`: Distilled summaries of ingested sources with key takeaways, quotes, and metadata.
   - `wiki/entities/`: Entity dossiers (people, organizations, platforms, products, tools).
   - `wiki/concepts/`: Topic/concept deep-dives, theories, architectural patterns.
   - `wiki/synthesis/`: Cross-cutting analyses, comparisons, thesis documents, and durable query answers.

3. **Navigation & Audit**:
   - `index.md`: Content-oriented master index declaring `okf_version: "0.3"` and categorizing all wiki pages with one-line summaries (supporting progressive disclosure).
   - `log.md`: Chronological audit log (no frontmatter, `## YYYY-MM-DD` date headings newest-first per OKF v0.3 §9) tracking all vault operations (`ingest`, `query`, `lint`, `refactor`).

---

## 📐 Note Formatting & OKF v0.3 Metadata Standard

Every note created in `wiki/` must include YAML frontmatter compliant with **OKF v0.3**:

```yaml
---
title: "Note Title"
type: entity | concept | source-summary | synthesis
description: "One-sentence summary of this concept."
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
tags:
  - domain/topic
status: stable # draft | stable | deprecated (add superseded_by: "/wiki/..." when deprecated)
sources:
  - id: source-slug
    resource: "/raw/source.md"
generated: { by: knowledge-compiler/gemini-pro, at: YYYY-MM-DDTHH:MM:SSZ }
aliases: []
---
```

> **Trust-Tier Integrity (OKF v0.3 §5.3)**: Omit `verified:` on agent-authored notes until explicit human review (`vault-lint --approve-human <note>`). Only verification events with `verified[].at >= generated.at` confer `human-reviewed` or `machine-confirmed` trust.

### Linking Rules
- Prefer standard **OKF v0.3 relative Markdown links** (`[Label](../concepts/Target%20Name.md)`) for cross-tool portability across generic OKF consumers, GitHub, and Obsidian. Obsidian `[[wikilinks]]` remain fully supported and can be converted deterministically via `vault-lint --fix --portable-links`.
- For typed epistemic relationships in frontmatter, use OKF v0.3 §4.1 `x-kc-*` extension keys (`x-kc-corroborates`, `x-kc-complements`, `x-kc-extends`, `x-kc-contradicts`, `x-kc-supersedes`) with bundle-root paths (`"/wiki/concepts/Target.md"`).
- For OKF path fields (`resource`, `sources[].resource`, `superseded_by`, `computation`, `executor.resource`, `attester.resource`), start bundle-root paths with `/` (e.g. `"/raw/deck.pptx"`).
- Ensure reciprocal connections: when note A links to note B as a key dependency/relation, verify note B reflects the relationship.
- **Table Formatting Invariant**: Inside Markdown tables, NEVER escape the pipe character within a wikilink alias (always use `[[Target|Alias]]`, never `[[Target\|Alias]]`). Escaped pipes break Obsidian link graph resolution and vault linters.

---

<!-- BEGIN: VAULT_EXTENSIONS (Append project-specific rules below; NEVER delete, compress, or overwrite the upstream OKF v0.3 protocol above) -->

## 🧩 `teamai-vault` Project Extensions

### 1. Dual-Audience Tags (Human Depth × Diátaxis Quadrant)
- **Depth**: `depth/l1-quickstart` | `depth/l2-operations` | `depth/l3-principles`
- **Diátaxis**: `diataxis/tutorial` | `diataxis/howto` | `diataxis/reference` | `diataxis/explanation`

### 2. Per-Type Body Writing Contract (Cross-LLM Quality Floor)
To keep quality consistent across different LLMs and serve both Humans and Agents simultaneously:
1. **Top TL;DR (Mandatory)**: Every note opens with `## TL;DR` containing **3–5 crisp bullet points** (respecting Cowan's 3–5 chunk limit for humans and countering Lost-in-the-Middle for LLMs).
2. **Per-Type Skeleton**:
   - `source-summary`: `## TL;DR` → `## 核心条款与要点` (with verbatim quotes & provenance) → `## 关联知识节点`
   - `entity`: `## TL;DR` → `## 定位与核心组件` → `## 边界与实证` → `## 关联知识节点`
   - `concept`: `## TL;DR` → `## 第一性原理与定义` → `## 核心机制（表/Mermaid）` → `## 实操约束与反例` → `## 关联知识节点`
   - `pattern`: `## TL;DR` → `## 适用场景` → `## 症状/参数速查矩阵` → `## 预防不变量` → `## 关联知识节点`
   - `synthesis`: `## TL;DR` → `## 全景架构图（Mermaid）` → `## 跨域对照与边界审计` → `## 开放论题验证` → `## 关联知识节点`

### 3. Clean-Room & Protocol Maintenance Guardrails
- **Clean-Room Rule**: Zero private company names, customer dossiers, employee names, internal domains, or local workstation absolute paths anywhere in this repository. All primary sources in `raw/` must come strictly from public open-source repositories (`Tencent/teamai-cli`).
- **Append-Only Customization Rule**: Never replace `GEMINI.md` via full-file overwrite. Always read this file first and apply incremental edits below `<!-- BEGIN: VAULT_EXTENSIONS ... -->` so upstream OKF v0.3 invariants remain intact.
