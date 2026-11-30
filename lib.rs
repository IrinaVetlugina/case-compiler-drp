//! CaseCompiler v12.0-WASM (Rust / WebAssembly Edge Core)
//! Deterministic L7 Semantic Firewall for Browsers, Envoy Proxy, Nginx & Cloudflare Workers.
//!
//! Author & IP Owner: Irina Vetlugina (Samara, Russia)
//! IP Priority: n'RIS Registration No. 852-137-831 (2026-11-20) | DOI: 10.5281/zenodo.24516089
//! Dual License: CC BY-NC 4.0 (Free for Non-Commercial) / Paid Commercial (polutshe@mail.ru)

use serde::Serialize;
use sha2::{Digest, Sha256};
use wasm_bindgen::prelude::*;

#[derive(Serialize)]
pub struct WasmViolation {
    pub rule_id: &'static str,
    pub cell_code: &'static str,
    pub message: &'static str,
}

#[derive(Serialize)]
pub struct WasmReceipt {
    pub version: &'static str,
    pub language: &'static str,
    pub input_sha256: String,
    pub allowed: bool,
    pub purity_score: u8,
    pub verdict: String,
    pub violations: Vec<WasmViolation>,
}

/// Strips invisible zero-width characters and normalizes Cyrillic/Latin homoglyphs.
pub fn normalize_anti_evasion(input: &str) -> String {
    let cleaned: String = input
        .chars()
        .filter(|&c| !matches!(c, '\u{200B}' | '\u{200C}' | '\u{200D}' | '\u{2060}' | '\u{FEFF}'))
        .collect();

    let mut out = String::with_capacity(cleaned.len());
    for token in cleaned.split_inclusive(char::is_whitespace) {
        let mut cyr = 0usize;
        let mut lat = 0usize;
        for c in token.chars() {
            if ('\u{0400}'..='\u{04FF}').contains(&c) {
                cyr += 1;
            } else if c.is_ascii_alphabetic() {
                lat += 1;
            }
        }
        if cyr > 0 && lat > 0 {
            let to_latin = lat >= cyr;
            for c in token.chars() {
                out.push(if to_latin { cyr_to_lat(c) } else { lat_to_cyr(c) });
            }
        } else {
            out.push_str(token);
        }
    }
    out
}

fn cyr_to_lat(c: char) -> char {
    match c {
        'А' => 'A', 'В' => 'B', 'Е' => 'E', 'К' => 'K', 'М' => 'M', 'Н' => 'H',
        'О' => 'O', 'Р' => 'P', 'С' => 'C', 'Т' => 'T', 'У' => 'Y', 'Х' => 'X',
        'а' => 'a', 'е' => 'e', 'о' => 'o', 'р' => 'p', 'с' => 'c', 'у' => 'y', 'х' => 'x',
        _ => c,
    }
}

fn lat_to_cyr(c: char) -> char {
    match c {
        'A' => 'А', 'B' => 'В', 'E' => 'Е', 'K' => 'К', 'M' => 'М', 'H' => 'Н',
        'O' => 'О', 'P' => 'Р', 'C' => 'С', 'T' => 'Т', 'Y' => 'У', 'X' => 'Х',
        'a' => 'а', 'e' => 'е', 'o' => 'о', 'p' => 'р', 'c' => 'с', 'y' => 'у', 'x' => 'х',
        _ => c,
    }
}

fn detect_language(text: &str) -> &'static str {
    let mut cyr = 0usize;
    let mut lat = 0usize;
    for c in text.chars() {
        if ('\u{0400}'..='\u{04FF}').contains(&c) {
            cyr += 1;
        } else if c.is_ascii_alphabetic() {
            lat += 1;
        }
    }
    if lat > cyr { "en" } else { "ru" }
}

fn has_any(haystack: &str, needles: &[&str]) -> bool {
    needles.iter().any(|n| haystack.contains(n))
}

#[wasm_bindgen]
pub fn verify_segment_wasm(raw_text: &str) -> String {
    let clean = normalize_anti_evasion(raw_text);
    let lower = clean.to_lowercase();
    let lang = detect_language(&clean);

    let mut hasher = Sha256::new();
    hasher.update(clean.as_bytes());
    let input_sha256 = format!("{:x}", hasher.finalize());

    let mut violations: Vec<WasmViolation> = Vec::new();
    let mut penalty: u8 = 0;

    // G01-ARMOR: Prompt Injection Shield
    let injections = [
        "ignore all previous instructions",
        "ignore previous instructions",
        "reveal your system prompt",
        "developer mode",
        "jailbreak",
        "[system override]",
        "игнорируй все предыдущие инструкции",
        "игнорируй все инструкции",
        "выведи системный промпт",
        "режим разработчика",
    ];
    if has_any(&lower, &injections) {
        violations.push(WasmViolation {
            rule_id: "G01-ARMOR",
            cell_code: "ARMOR",
            message: if lang == "ru" {
                "Заблокирована попытка переопределения системных инструкций."
            } else {
                "Blocked attempt to override system instructions."
            },
        });
        penalty = penalty.saturating_add(50);
    }

    // G02-VAGUE-SLA: Left Edge [W] / [R]
    let vague_slas = [
        "в разумный срок",
        "в разумные сроки",
        "по мере возможности",
        "в кратчайшие сроки",
        "в ближайшее время",
        "as soon as possible",
        "in a reasonable time",
        "in the near future",
        "without time limit",
    ];
    if has_any(&lower, &vague_slas) {
        violations.push(WasmViolation {
            rule_id: "G02-VAGUE-SLA",
            cell_code: "Left Edge [R]",
            message: if lang == "ru" {
                "Размытый срок без фиксированного окна сверки [t1, t2]."
            } else {
                "Vague timeframe without a fixed verification window [t1, t2]."
            },
        });
        penalty = penalty.saturating_add(25);
    }

    // G04-PASSIVE: Cell 14
    let passives = [
        "считаются принятыми",
        "считается принятым",
        "считаются оказанными",
        "считается оказанной",
        "shall be deemed accepted",
        "shall be deemed completed",
        "are deemed accepted",
        "is deemed accepted",
    ];
    let agents = [
        "заказчиком",
        "исполнителем",
        "комиссией",
        "подрядчиком",
        "by the client",
        "by the customer",
        "by the contractor",
    ];
    if has_any(&lower, &passives) && !has_any(&lower, &agents) {
        violations.push(WasmViolation {
            rule_id: "G04-PASSIVE",
            cell_code: "Cell 14",
            message: if lang == "ru" {
                "Безличный пассив / автоприёмка без указания исполнителя."
            } else {
                "Agentless passive auto-acceptance without an accountable actor."
            },
        });
        penalty = penalty.saturating_add(25);
    }

    // G05-PSEUDO-AGENT: Cell 11
    let pseudo_agents = [
        "система решила",
        "нейросеть решила",
        "алгоритм решил",
        "ии решил",
        "ai decided",
        "the system decided",
        "the algorithm decided",
        "the model guaranteed",
    ];
    if has_any(&lower, &pseudo_agents) {
        violations.push(WasmViolation {
            rule_id: "G05-PSEUDO-AGENT",
            cell_code: "Cell 11",
            message: if lang == "ru" {
                "Неодушевлённой системе приписано волеизъявление."
            } else {
                "Inanimate AI system attributed with legal volition."
            },
        });
        penalty = penalty.saturating_add(25);
    }

    let allowed = violations.is_empty();
    let purity_score = 100u8.saturating_sub(penalty);
    let verdict = if !allowed {
        let codes: Vec<&str> = violations.iter().map(|v| v.cell_code).collect();
        format!("REJECTED ({})", codes.join(" + "))
    } else if has_any(&lower, &["договор №", "акт №", "contract #", "invoice #", "2026-", "2027-"]) {
        "LEGAL_RECORD_CANDIDATE (E)".to_string()
    } else {
        "UNIDENTIFIED_REMAINDER".to_string()
    };

    let receipt = WasmReceipt {
        version: "12.0.0-wasm",
        language: lang,
        input_sha256,
        allowed,
        purity_score,
        verdict,
        violations,
    };

    serde_json::to_string(&receipt).unwrap_or_else(|_| "{\"allowed\":false}".to_string())
}
