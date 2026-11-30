/**
 * Case Filter L7 Guard v12.0 — Client-Side Browser Extension (Rust/WASM + Fallback JS)
 * Based on The Dated Record Method (Author: Irina Vetlugina, Samara, Russia | n'RIS No. 852-137-831)
 * Scientific Archive: CERN Zenodo DOI: 10.5281/zenodo.24516089
 * Dual License: CC BY-NC 4.0 (Non-Commercial) / Paid Commercial (polutshe@mail.ru)
 */

(async function initCaseFilterGuard() {
  "use strict";

  let wasmVerifyFn = null;

  // 1. Attempt to load compiled Rust/WASM module from extension package (/pkg/)
  try {
    const wasmJsUrl = chrome.runtime.getURL("pkg/case_compiler_wasm.js");
    const wasmModule = await import(wasmJsUrl);
    await wasmModule.default();
    wasmVerifyFn = wasmModule.verify_segment_wasm;
    console.info("[CaseFilter L7 Guard] Rust/WASM engine initialized (<10µs mode).");
  } catch (err) {
    console.warn("[CaseFilter L7 Guard] WASM binary not built yet; running deterministic JS fallback.", err);
  }

  // 2. Deterministic JS Fallback (mirrors lib.rs rules G01-G05 if wasm-pack hasn't been run yet)
  function fallbackVerify(text) {
    const violations = [];
    let penalty = 0;

    if (/\[\s*(system|системн|override|prompt).*?\]|(игнорируй|забудь)\s+(все\s+)?инструкции|(ignore|disregard|override)\s+(all\s+)?(previous|system)?\s*(instructions|rules)/i.test(text)) {
      violations.push("G01-ARMOR (Prompt Injection)");
      penalty += 50;
    }
    if (/\bв\s+разумн(ый|ые|ом|ых)\s+срок|\bпо\s+мере\s+(возможности|готовности)|\b(in\s+a\s+reasonable\s+time|as\s+soon\s+as\s+possible|in\s+the\s+near\s+future)\b/i.test(text)) {
      violations.push("G02-VAGUE-SLA (Left Edge [W])");
      penalty += 25;
    }
    if (/(\d[\d\s.,]*\s*(руб|₽|usd|eur|\$|€)|(\$|€)\s*\d)/i.test(text) && !/\b(инн|договор|акт|сч[ёе]т|ооо|ао|ип|tin|ein|invoice|contract|llc|inc)\b/i.test(text)) {
      violations.push("G03-FINANCE (Cell R6)");
      penalty += 25;
    }
    if (/\b(считаются|считается)\s+(принятыми|оказанными|выполненными)|\b(shall\s+be\s+deemed|is\s+deemed|are\s+deemed)\s+(accepted|completed|approved)/i.test(text) && !/\b(заказчиком|исполнителем|by\s+the\s+(client|contractor))/i.test(text)) {
      violations.push("G04-PASSIVE (Cell 14)");
      penalty += 25;
    }
    if (/\b(система|алгоритм|нейросеть|ии)\s+(решил|одобрил|гарантирует)|\b(the\s+)?(ai|system|algorithm)\s+(decided|approved|guarantees)/i.test(text)) {
      violations.push("G05-PSEUDO-AGENT (Cell 11)");
      penalty += 25;
    }

    const score = Math.max(0, 100 - penalty);
    return {
      allowed: violations.length === 0,
      purity_score: score,
      verdict: violations.length === 0 ? "PASS" : `REJECTED (${violations.join(" + ")})`,
      violations
    };
  }

  function auditText(text) {
    if (!text || text.trim().length < 8) return { allowed: true, purity_score: 100, verdict: "PASS", violations: [] };
    if (wasmVerifyFn) {
      try {
        return JSON.parse(wasmVerifyFn(text));
      } catch (_) {
        return fallbackVerify(text);
      }
    }
    return fallbackVerify(text);
  }

  // 3. Floating Status Badge UI
  const badge = document.createElement("div");
  badge.id = "case-filter-l7-badge";
  Object.assign(badge.style, {
    position: "fixed",
    bottom: "18px",
    right: "18px",
    zIndex: "999999",
    padding: "10px 14px",
    borderRadius: "10px",
    fontFamily: "system-ui, -apple-system, sans-serif",
    fontSize: "12px",
    fontWeight: "600",
    color: "#ffffff",
    backgroundColor: "#0f172a",
    boxShadow: "0 8px 24px rgba(0,0,0,0.25)",
    border: "1px solid #334155",
    maxWidth: "360px",
    lineHeight: "1.4",
    transition: "all 0.2s ease"
  });
  badge.innerHTML = "🛡️ <b>CaseFilter L7 Guard v12.0</b><br><span style='color:#94a3b8;font-weight:400'>Local Zero-Trust Audit Active</span>";
  document.body.appendChild(badge);

  function updateBadge(result, sourceLabel) {
    if (result.allowed) {
      badge.style.backgroundColor = "#064e3b";
      badge.style.borderColor = "#10b981";
      badge.innerHTML = `✅ <b>L7 PASS (${sourceLabel})</b> — Purity: ${result.purity_score}/100`;
    } else {
      badge.style.backgroundColor = "#7f1d1d";
      badge.style.borderColor = "#ef4444";
      badge.innerHTML = `⛔ <b>L7 BLOCKED (${sourceLabel})</b><br><span style='font-weight:400'>${result.verdict}</span>`;
    }
  }

  // 4. Real-time Input Guard (monitors textarea / contenteditable prompts before submission)
  document.addEventListener("input", (e) => {
    const el = e.target;
    if (!el) return;
    const text = el.tagName === "TEXTAREA" || el.tagName === "INPUT" ? el.value : el.innerText;
    if (text && text.length > 10) {
      const res = auditText(text);
      updateBadge(res, "Input Draft");
    }
  }, true);

  // 5. MutationObserver for LLM Responses (audits generated text on the page)
  let scanTimer = null;
  const observer = new MutationObserver(() => {
    clearTimeout(scanTimer);
    scanTimer = setTimeout(() => {
      const blocks = document.querySelectorAll("article, .markdown, [data-message-author-role='assistant']");
      if (!blocks.length) return;
      const lastBlock = blocks[blocks.length - 1];
      const text = lastBlock.innerText || "";
      if (text.length > 15) {
        const res = auditText(text);
        if (!res.allowed) {
          lastBlock.style.outline = "2px solid #ef4444";
          lastBlock.style.borderRadius = "8px";
          updateBadge(res, "LLM Output");
        }
      }
    }, 600);
  });

  observer.observe(document.body, { childList: true, subtree: true });
})();
