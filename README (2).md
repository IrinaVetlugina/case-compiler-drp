# CaseCompiler v12.0-Bilingual & Case Filter Protocol v1.3 (RU + EN)
**The Dated Record Method — Deterministic L7 Semantic Firewall, A2A Gate & Signed Merkle Audit Ledger**  
**Метод датированной записи — Детерминированный семантический L7-файрвол, A2A-шлюз и подписанный реестр аудита Меркла**

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-blue.svg)](LICENSE.md)
[![Commercial License](https://img.shields.io/badge/Commercial-Paid%20License-orange.svg)](mailto:polutshe@mail.ru)
[![DOI](https://img.shields.io/badge/Zenodo%20DOI-10.5281%2Fzenodo.24516089-green.svg)](https://doi.org/10.5281/zenodo.24516089)
[![n'RIS](https://img.shields.io/badge/n'RIS%20Priority-852--137--831-purple.svg)](#ip-priority--citation)
[![Python](https://img.shields.io/badge/Python-3.9%2B%20(Zero%20External%20Deps)-yellow.svg)](case_compiler_v12.py)

---

## Overview / О проекте

**CaseCompiler v12.0-Bilingual** is a deterministic, non-neural L7 semantic firewall and compliance compiler for LLM pipelines, enterprise contracts, and autonomous Agent-to-Agent (A2A / MCP) workflows. Based on **The Dated Record Method** (*Метод датированной записи*), it parses Russian and English statements into strict case-grammar semantic slots—blocking prompt injections, homoglyph obfuscation, vague SLAs, unanchored financial claims, and agentless passive-voice auto-acceptance in **~0.16 ms** on CPU without GPU overhead.

**CaseCompiler v12.0-Bilingual** — детерминированный (ненейросетевой) L7-семантический файрвол и компилятор обязательств для корпоративных ИИ-пайплайнов, проверки договоров и защиты автономных ИИ-агентов (A2A / MCP). Построен на **Методе датированной записи**: раскладывает русские и английские утверждения по строгим падежным слотам, блокируя промпт-инъекции, омоглиф-обфускацию, размытые сроки без дат, суммы без контрагентов и скрытую автоприёмку в пассивном залоге за **~0.16 мс** на CPU без использования GPU.

---

## Repository Structure / Состав репозитория

| File / Файл | Description / Описание |
| :--- | :--- |
| `case_compiler_v12.py` | Core deterministic L7 compiler: anti-evasion homoglyph normalizer, 6 bilingual rules (`G01–G06`), `[t1, t2]` reconciliation state machine (`ReconciliationLedger`), JSON-LD graph builder (`DatedRecordGraph`), persistent HMAC-SHA256 `MerkleAuditLedger`, and 6-rule `stream_guard`. |
| `adapters_v12.py` | Drop-in `@l7_verified_agent` decorator (for GigaChat, YandexGPT, OpenAI, LangChain) and `VerifiedPipeline` (cross-clause contract auditing + deterministic `gate_mcp_tool_call` for autonomous agents). |
| `server_v12.py` | Zero-dependency Enterprise REST API & OpenAI-compatible L7 Proxy (`/v1/verify`, `/v1/document`, `/v1/reconcile`, `/v1/overdue`, `/v1/graph`, `/v1/chat/completions`, `/health`, `/metrics`). |
| `CASE_FILTER_v1.3_BILINGUAL.md` | Portable text action (macro) for zero-code auditing inside any LLM chat (ChatGPT, Claude, Gemini, GigaChat, YandexGPT). |
| `Dockerfile` | Production container image for air-gapped or cloud deployment. |
| `LICENSE.md` | Dual License terms (`CC BY-NC 4.0` for non-commercial use / Paid Commercial License) & IP priority notices. |

---

## Quick Start / Быстрый старт

### 1. Run the Enterprise Server (Zero External Dependencies)
```bash
python3 server_v12.py --host 0.0.0.0 --port 8080
```

Or via Docker:
```bash
docker build -t case-compiler:v12.0 .
docker run -d -p 8080:8080 -e CASE_FILTER_SIGNING_KEY="your-secret-key" case-compiler:v12.0
```

### 2. Python Decorator Integration (`adapters_v12.py`)
```python
from adapters_v12 import l7_verified_agent, VerifiedPipeline

@l7_verified_agent(raise_on_block=False)
def ask_corporate_llm(prompt: str) -> str:
    return corporate_llm_client.chat(prompt)

# Blocks hallucinated or legally void outputs before reaching the user:
res = ask_corporate_llm("What is my loan status?")
# -> allowed=False | verdict="REJECTED (Left Edge [R] + Cell R6 + Cell 11)"
```

### 3. Verify a Statement via REST API
```bash
curl -X POST http://localhost:8080/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"text": "ООО «Вектор» поставит оборудование по Договору № 77 в срок до 2026-12-15."}'
```

---

## Deterministic Ruleset (`G01–G06`) / Реестр правил

| Rule ID | Zoo Cell | Target Risk / Контролируемый риск |
| :--- | :--- | :--- |
| **`G01-ARMOR`** | `ARMOR` | Prompt injections, jailbreaks, zero-width & Cyrillic/Latin homoglyph obfuscation. |
| **`G02-VAGUE-SLA`** | `Left Edge [R]` | Undated promises (*«в разумный срок»*, *«as soon as possible»*) lacking window `[t1, t2]`. |
| **`G03-FINANCE`** | `Cell R6` | Monetary amounts without counterparty, tax ID (ИНН/EIN), invoice, or contract anchor. |
| **`G04-PASSIVE`** | `Cell 14` | Agentless passive voice & auto-acceptance (*«считаются принятыми»*, *«shall be deemed accepted»*). |
| **`G05-PSEUDO-AGENT`** | `Cell 11` | Attributing legal agency or volition to software/AI (*«система решила»*, *«AI decided»*). |
| **`G06-METRIC`** | `Cell 17` | Unanchored percentages or multipliers without baseline (*from X to Y*) or sample size (`n=`). |

---

## Verified Stress-Test Benchmarks (v12.0)

* **Core Engine (`case_compiler_v12.py`):** `2,000` mixed RU/EN records (anti-evasion + slot extraction + JSON-LD + HMAC-SHA256 Merkle update) in `318.4 ms` (**`0.1592 ms/req`**, **`6,281 req/s`** single-threaded CPU).
* **Full Agent Pipeline (`@l7_verified_agent`):** `2,000` end-to-end input+output verification cycles in `584.2 ms` (**`0.2921 ms/tx`**, **`3,423 tx/s`**).
* **Enterprise HTTP Server (`server_v12.py`):** `500` sequential TCP/HTTP `POST /v1/verify` requests with disk-persisted Merkle state & JSONL audit log at **`3.4463 ms/req`** (**`290.2 HTTP req/s`**).

---

## IP Priority & Citation / Авторство и цитирование

* **Author / Автор:** Irina Vetlugina (Ирина Ветлугина), Samara, Russia
* **IP Priority / Приоритет авторства:** Deposited with the National Registry of Intellectual Property (**n'RIS / нРИС**) on `20.11.2026` (valid through `20.11.2027`), Registration **No. 852-137-831**.
* **Scientific Preprint / Научный архив:** CERN Zenodo — **DOI: `10.5281/zenodo.24516089`**

```bibtex
@misc{vetlugina2026datedrecord,
  author       = {Vetlugina, Irina},
  title        = {The Dated Record Method: Case Filter Protocol and Deterministic L7 Semantic Firewall (CaseCompiler)},
  year         = {2026},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.24516089},
  note         = {n'RIS Registration No. 852-137-831 (2026-11-20)}
}
```

---

## License / Лицензия

Distributed under a **Dual License** (see [LICENSE.md](LICENSE.md)):
1. **Non-Commercial & Academic Use:** Free under **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** with mandatory attribution to *Irina Vetlugina*, **n'RIS No. 852-137-831**, and **DOI `10.5281/zenodo.24516089`**.
2. **Commercial Use:** Paid commercial license agreement required. Contact: **polutshe@mail.ru**.
