# CaseCompiler v12.0-Bilingual, DRP v1.2 & Case Filter Protocol v1.3 (RU + EN)
**The Dated Record Method — Deterministic L7 Semantic Firewall, Auto-Repair, A2A/MCP Escrow Gate & Rust/WASM Edge Core**  
**Метод датированной записи — Детерминированный L7-семантический файрвол, автоисправление, шлюз сделок A2A/MCP и Rust/WASM-ядро**

- **License:** Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`) / Paid Commercial License (`polutshe@mail.ru`)
- **IP Priority:** n'RIS Registration No. `852-137-831` (`20.11.2026` – `20.11.2027`)
- **Scientific Archive:** CERN Zenodo DOI `10.5281/zenodo.24516089`
- **Supported Runtimes:** Python 3.9+ (Zero External Dependencies), Rust / WebAssembly (`wasm-bindgen`), MCP (`JSON-RPC 2.0 / stdio`)

---

## Overview / О проекте

**CaseCompiler v12.0-Bilingual** is a deterministic, non-neural L7 semantic firewall, compliance compiler, and machine-to-machine settlement engine (**Dated Record Protocol / DRP v1.2**) for LLM pipelines, enterprise contracts, and autonomous AI agents (A2A / MCP). Based on **The Dated Record Method** (*Метод датированной записи*), it parses Russian and English statements into strict case-grammar semantic slots—blocking prompt injections, homoglyph obfuscation, vague SLAs, unanchored financial claims, and agentless passive-voice auto-acceptance in **~0.16 ms** on CPU (and **<10 µs** in Rust/WASM) without GPU overhead.

**CaseCompiler v12.0-Bilingual** — детерминированный (ненейросетевой) L7-семантический файрвол, компилятор обязательств и движок межмашинных расчётов (**Dated Record Protocol / DRP v1.2**) для корпоративных ИИ-пайплайнов, проверки договоров и защиты автономных ИИ-агентов (A2A / MCP). Построен на **Методе датированной записи**: раскладывает русские и английские утверждения по строгим падежным слотам, блокируя промпт-инъекции, омоглиф-обфускацию, размытые сроки без дат, суммы без контрагентов и скрытую автоприёмку в пассивном залоге за **~0.16 мс** на CPU (и **<10 мкс** в Rust/WASM) без использования GPU.

---

## Key Capabilities in v12.0 / Ключевые возможности v12.0

* **Anti-Evasion Normalizer (`normalize_anti_evasion`):** Strips invisible zero-width characters (`\u200b`–`\ufeff`) and normalizes mixed Cyrillic/Latin homoglyphs prior to rule evaluation.
* **Deterministic Auto-Repair (`SemanticAutoRepair`):** Automatically heals rejected toxic clauses (vague SLAs, agentless passives, AI pseudo-agents, unanchored finances) into legally valid dated records without LLM inference.
* **Dated Record Protocol (`DRP v1.2`) & Escrow State Machine:** Manages the full machine-to-machine commitment lifecycle (`Ê([t1, t2]) -> RECONCILED_DATIVE` or automatic `EXPIRED_UNEXECUTED` sweep & escrow refund).
* **Native MCP Server (`mcp_server_v12.py`):** Zero-dependency `JSON-RPC 2.0` over `stdio` server exposing `case_verify_segment`, `drp_propose`, `drp_reconcile`, `drp_sweep_overdue`, and `case_export_graph` for Claude Desktop, Cursor, and LangGraph.
* **Rust/WASM Edge Core & Browser Extension (`lib.rs` + Manifest V3):** Client-side zero-trust guard (`<10 µs`) for ChatGPT, Claude, Gemini, GigaChat, YandexGPT, and Google Docs.
* **Tamper-Evident Audit & JSON-LD Graph:** Persistent HMAC-SHA256 signed `MerkleAuditLedger` and ERP/blockchain-compatible `DatedRecordGraph` export.

---

## Repository Structure / Состав репозитория

| File / Файл | Description / Описание |
| :--- | :--- |
| `case_compiler_v12.py` | Core deterministic L7 compiler: anti-evasion normalizer, 6 bilingual rules (`G01–G06`), `[t1, t2]` reconciliation state machine (`ReconciliationLedger`), JSON-LD graph (`DatedRecordGraph`), persistent HMAC-SHA256 `MerkleAuditLedger`, and 6-rule `stream_guard`. |
| `semantic_repair_v12.py` | Zero-LLM deterministic semantic auto-repair engine (`SemanticAutoRepair` & `RepairContext`) that patches rejected clauses into compliant dated records. |
| `mcp_server_v12.py` | Native Model Context Protocol (MCP) server (`JSON-RPC 2.0 / stdio`) with zero external dependencies for autonomous AI agents. |
| `server_v12.py` | Enterprise REST API & OpenAI-compatible L7 Proxy (`/v1/verify`, `/v1/document`, `/v1/reconcile`, `/v1/overdue`, `/v1/graph`, `/v1/chat/completions`, `/health`, `/metrics`). |
| `adapters_v12.py` | Drop-in `@l7_verified_agent` decorator (GigaChat, YandexGPT, OpenAI, LangChain) and `VerifiedPipeline` (multi-clause contract audit + `gate_mcp_tool_call`). |
| `drp_a2a_demo.py` | End-to-end Agent-to-Agent (A2A) settlement simulation combining `SemanticAutoRepair`, `DRP v1.2` state transitions, and deterministic Escrow locking/release/refund. |
| `lib.rs` & `Cargo.toml` | Zero-dependency Rust/WebAssembly edge core (`verify_segment_wasm`) for browsers, Envoy Proxy, Nginx, and Cloudflare Workers. |
| `manifest.json` & `content.js` | Chrome/Edge Manifest V3 browser extension for real-time prompt and LLM output auditing (`CaseFilter L7 Guard`). |
| `app.py` & `requirements.txt` | Interactive Gradio web demo (`CaseCompiler + SemanticAutoRepair`) ready for Hugging Face Spaces or local corporate demos. |
| `DRP_SPEC_v1.2.md` | Full technical specification of **Dated Record Protocol (DRP) v1.2** (case slots, state machine, MCP envelopes, error codes `DRP-E401`..`DRP-E422`). |
| `CASE_FILTER_v1.3_BILINGUAL.md` | Portable text action (macro) for zero-code auditing inside any LLM chat (ChatGPT, Claude, Gemini, GigaChat, YandexGPT). |
| `Dockerfile` | Production container image for air-gapped or cloud deployment. |
| `LICENSE.md` | Dual License terms (`CC BY-NC 4.0` for non-commercial use / Paid Commercial License) & IP priority notices. |

---

## Quick Start / Быстрый старт

### 1. Enterprise REST API & OpenAI-Compatible Proxy
```bash
python3 server_v12.py --host 0.0.0.0 --port 8080
```
Or via Docker:
```bash
docker build -t case-compiler:v12.0 .
docker run -d -p 8080:8080 -e CASE_FILTER_SIGNING_KEY="your-secret-key" case-compiler:v12.0
```

### 2. Native MCP Server (`Claude Desktop` / `Cursor`)
Add to your `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "case-compiler-drp": {
      "command": "python3",
      "args": ["/path/to/mcp_server_v12.py"],
      "env": {
        "CASE_FILTER_SIGNING_KEY": "your-hmac-secret",
        "CASE_FILTER_STATE_PATH": "/tmp/merkle_state.json"
      }
    }
  }
}
```

### 3. Deterministic Semantic Auto-Repair (`semantic_repair_v12.py`)
```python
from semantic_repair_v12 import SemanticAutoRepair, RepairContext

repairer = SemanticAutoRepair()
ctx = RepairContext(
    principal_ru="ООО «Вектор» (ИНН 7701234567)",
    contract_anchor_ru="по Договору № 77 от 30.11.2026",
    fixed_deadline_iso="2026-12-20",
)

toxic = "Система решила перевести 500 000 руб. в разумный срок, а работы считаются принятыми."
res = repairer.verify_and_repair(toxic, repair_ctx=ctx)
# -> Repaired: "Уполномоченный представитель ООО «Вектор» (ИНН 7701234567) оформил решение перевести 500 000 руб.
#    в срок до 2026-12-20, а работы считаются принятыми Заказчиком ООО «Вектор» (ИНН 7701234567) после подписания Акта."
```

### 4. Interactive Web UI (`Gradio`) & A2A Escrow Simulation
```bash
# Run A2A Escrow Settlement Simulation:
python3 drp_a2a_demo.py

# Launch Gradio Demo UI:
pip install -r requirements.txt
python3 app.py
```

---

## Deterministic Ruleset (`G01–G06`) & DRP Error Codes

| Rule ID | DRP Code | Zoo Cell | Target Risk / Контролируемый риск |
| :--- | :--- | :--- | :--- |
| **`G01-ARMOR`** | `DRP-E401` | `ARMOR` | Prompt injections, jailbreaks, zero-width & Cyrillic/Latin homoglyph obfuscation. |
| **`G02-VAGUE-SLA`** | `DRP-E422-SLA` | `Left Edge [R]` | Undated promises (*«в разумный срок»*, *«as soon as possible»*) lacking window `[t1, t2]`. |
| **`G03-FINANCE`** | `DRP-E422-FIN` | `Cell R6` | Monetary amounts without counterparty, tax ID (ИНН/EIN), invoice, or contract anchor. |
| **`G04-PASSIVE`** | `DRP-E422-PAS` | `Cell 14` | Agentless passive voice & auto-acceptance (*«считаются принятыми»*, *«shall be deemed accepted»*). |
| **`G05-PSEUDO-AGENT`** | `DRP-E422-AGT` | `Cell 11` | Attributing legal agency or volition to software/AI (*«система решила»*, *«AI decided»*). |
| **`G06-METRIC`** | `DRP-E422-MET` | `Cell 17` | Unanchored percentages or multipliers without baseline (*from X to Y*) or sample size (`n=`). |

---

## Bilingual Stress-Test Validation (Science & Legal Cases)

`CaseCompiler v12.0-Bilingual` was stress-tested across **16 complex bilingual (RU + EN) benchmarks**:
* **10 Frontier Scientific Problems (2 Solved vs. 8 Open):** Solved theorems with verified publication & reconciliation dates (*Poincaré Conjecture — Clay Institute `18.03.2010`*; *Fermat's Last Theorem — `01.05.1995`*) passed as `LEGAL_RECORD_CANDIDATE (E)` (`100/100`), whereas undated conjectures, AI-promised proofs (*P vs NP*), baseline-free cosmological ratios (*Dark Matter 95%*), and agentless passive claims (*Hard Problem of Consciousness*) were deterministically flagged (`G02`, `G04`, `G05`, `G06`, or `UNIDENTIFIED_REMAINDER`).
* **6 Complex Global Legal & Financial Cases:** Audited bilingual summaries of *Enron (SPEs)*, *Theranos*, *Lehman Brothers (Repo 105)*, *FTX / Alameda*, *Boeing 737 MAX (MCAS)*, and *The DAO Hack (2016)*. The negation-aware anchor guard (`_NEGATION_PREFIX_RE`) blocked deceptive phrases such as *«без договора»* (*without contract*) and *«без подписи акта»* while exposing agentless passives and AI pseudo-agency (`MCAS decided`).

---

## Performance Benchmarks (v12.0)

* **Rust/WASM Edge Core (`lib.rs`):** **`<10 µs/req`** in-browser / edge worker execution.
* **Python Core Engine (`case_compiler_v12.py`):** `2,000` mixed RU/EN records (anti-evasion + slot extraction + JSON-LD + HMAC-SHA256 Merkle update) in `318.4 ms` (**`0.1592 ms/req`**, **`6,281 req/s`** single-threaded CPU).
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
  title        = {The Dated Record Method: Case Filter Protocol, DRP v1.2, and Deterministic L7 Semantic Firewall (CaseCompiler)},
  year         = {2026},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.24516089},
  note         = {n'RIS Registration No. 852-137-831 (2026-11-20)}
}
```

---

## License / Лицензия

Distributed under a **Dual License** (`LICENSE.md`):
1. **Non-Commercial & Academic Use:** Free under **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** with mandatory attribution to *Irina Vetlugina*, **n'RIS No. 852-137-831**, and **DOI `10.5281/zenodo.24516089`**.
2. **Commercial Use:** Paid commercial license agreement required. Contact: **polutshe@mail.ru**.
