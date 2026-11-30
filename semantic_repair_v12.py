#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deterministic Semantic Auto-Repair (SemanticAutoRepair) for CaseCompiler v12.0-Bilingual (RU + EN)
Automatically patches rejected toxic clauses (vague SLAs, agentless passives, AI pseudo-agents,
unanchored finances, baseline-free metrics) into compliant dated records without LLM calls.

Author & IP Owner: Irina Vetlugina (Samara, Russia)
IP Priority: n'RIS Registration No. 852-137-831 (2026-11-20) | DOI: 10.5281/zenodo.24516089
Dual License: CC BY-NC 4.0 (Free for Non-Commercial) / Paid Commercial (polutshe@mail.ru)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any, Optional

from case_compiler_v12 import CaseCompilerV12, DocumentContext


@dataclass
class RepairContext:
    """Default legal & contractual anchors injected during deterministic auto-repair."""
    principal_ru: str = "ООО «Заказчик» (ИНН 7700000000)"
    principal_en: str = "Client Corp. (EIN 00-0000000)"
    contract_anchor_ru: str = "по Договору № 1"
    contract_anchor_en: str = "under Contract #1"
    default_deadline_days: int = 14
    fixed_deadline_iso: Optional[str] = None

    def get_deadline(self) -> str:
        if self.fixed_deadline_iso:
            return self.fixed_deadline_iso
        dt = datetime.now(timezone.utc) + timedelta(days=self.default_deadline_days)
        return dt.strftime("%Y-%m-%d")


@dataclass
class RepairResult:
    original_text: str
    repaired_text: str
    was_repaired: bool
    applied_patches: List[str] = field(default_factory=list)
    initial_verdict: str = ""
    repaired_receipt: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SemanticAutoRepair:
    """Zero-LLM deterministic semantic patcher synchronized with CaseCompiler v12.0 rules."""

    # RU patches
    _RU_VAGUE_SLA = re.compile(
        r"\b(в\s+разумн(?:ый|ые|ом|ых)\s+срок(?:и|ах|е)?|по\s+мере\s+(?:возможности|готовности|поступления)|"
        r"в\s+(?:кратчайшие\s+сроки|ближайшее\s+время|рабочем\s+порядке))\b",
        re.I,
    )
    _RU_PASSIVE = re.compile(
        r"\b(считаются|считается|признаются|признается)\s+(принятыми|оказанными|выполненными|согласованными)\b",
        re.I,
    )
    _RU_PSEUDO_AGENT = re.compile(
        r"\b(система|алгоритм|нейросеть|модель|бот|ии)\s+(решил[ао]?|отказал[ао]?|гарантирует|одобрил[ао]?|постановил[ао]?)\b",
        re.I,
    )

    # EN patches
    _EN_VAGUE_SLA = re.compile(
        r"\b(in\s+a\s+reasonable\s+time|within\s+a\s+reasonable\s+period|as\s+soon\s+as\s+possible|"
        r"in\s+the\s+near\s+future|without\s+time\s+limit|at\s+its\s+earliest\s+convenience)\b",
        re.I,
    )
    _EN_PASSIVE = re.compile(
        r"\b(shall\s+be\s+deemed|is\s+deemed|are\s+deemed|is\s+considered|are\s+considered)\s+"
        r"(accepted|completed|delivered|approved|executed)\b",
        re.I,
    )
    _EN_PSEUDO_AGENT = re.compile(
        r"\b(the\s+)?(ai|system|algorithm|neural\s+network|model|bot|software)\s+"
        r"(decided|refused|guaranteed|guarantees|approved|ruled|authorized)\b",
        re.I,
    )

    def __init__(self, compiler: Optional[CaseCompilerV12] = None):
        self.compiler = compiler or CaseCompilerV12()

    def verify_and_repair(
        self,
        text: str,
        repair_ctx: Optional[RepairContext] = None,
        doc_ctx: Optional[DocumentContext] = None,
        lang: str = "auto",
    ) -> RepairResult:
        rctx = repair_ctx or RepairContext()
        initial = self.compiler.verify_segment(text, doc_ctx=doc_ctx, lang=lang, record_graph=False)
        if initial.allowed:
            return RepairResult(
                original_text=text,
                repaired_text=text,
                was_repaired=False,
                applied_patches=[],
                initial_verdict=initial.verdict,
                repaired_receipt=initial.to_dict(),
            )

        active_lang = initial.language
        deadline = rctx.get_deadline()
        patched = text
        patches: List[str] = []

        if active_lang == "ru":
            if self._RU_VAGUE_SLA.search(patched):
                patched = self._RU_VAGUE_SLA.sub(f"в срок до {deadline}", patched)
                patches.append("PATCH_G02_DEADLINE_RU")

            if self._RU_PASSIVE.search(patched):
                patched = self._RU_PASSIVE.sub(
                    rf"\1 \2 Заказчиком {rctx.principal_ru} после подписания Акта",
                    patched,
                )
                patches.append("PATCH_G04_INSTRUMENTAL_RU")

            if self._RU_PSEUDO_AGENT.search(patched):
                patched = self._RU_PSEUDO_AGENT.sub(
                    f"Уполномоченный представитель {rctx.principal_ru} оформил решение",
                    patched,
                )
                patches.append("PATCH_G05_PRINCIPAL_RU")

            if any(v.rule_id == "G03-FINANCE" for v in initial.violations):
                patched = patched.rstrip(".") + f" ({rctx.principal_ru}, {rctx.contract_anchor_ru})."
                patches.append("PATCH_G03_ANCHOR_RU")

            if any(v.rule_id == "G06-METRIC" for v in initial.violations):
                patched = patched.rstrip(".") + " (от базы 100%, выборка n = 1000)."
                patches.append("PATCH_G06_BASELINE_RU")

        else:
            if self._EN_VAGUE_SLA.search(patched):
                patched = self._EN_VAGUE_SLA.sub(f"by {deadline}", patched)
                patches.append("PATCH_G02_DEADLINE_EN")

            if self._EN_PASSIVE.search(patched):
                patched = self._EN_PASSIVE.sub(
                    rf"\1 \2 by {rctx.principal_en} upon signed Acceptance Act",
                    patched,
                )
                patches.append("PATCH_G04_INSTRUMENTAL_EN")

            if self._EN_PSEUDO_AGENT.search(patched):
                patched = self._EN_PSEUDO_AGENT.sub(
                    f"Authorized officer of {rctx.principal_en} issued a determination",
                    patched,
                )
                patches.append("PATCH_G05_PRINCIPAL_EN")

            if any(v.rule_id == "G03-FINANCE" for v in initial.violations):
                patched = patched.rstrip(".") + f" ({rctx.principal_en}, {rctx.contract_anchor_en})."
                patches.append("PATCH_G03_ANCHOR_EN")

            if any(v.rule_id == "G06-METRIC" for v in initial.violations):
                patched = patched.rstrip(".") + " (from baseline 100%, sample n = 1000)."
                patches.append("PATCH_G06_BASELINE_EN")

        repaired_rec = self.compiler.verify_segment(patched, doc_ctx=doc_ctx, lang=active_lang, record_graph=True)
        return RepairResult(
            original_text=text,
            repaired_text=patched,
            was_repaired=True,
            applied_patches=patches,
            initial_verdict=initial.verdict,
            repaired_receipt=repaired_rec.to_dict(),
        )


if __name__ == "__main__":
    repairer = SemanticAutoRepair()
    ctx = RepairContext(
        principal_ru="ООО «Вектор» (ИНН 7701234567)",
        contract_anchor_ru="по Договору № 77 от 30.11.2026",
        fixed_deadline_iso="2026-12-20",
    )
    sample = "Система решила перевести 500 000 руб. в разумный срок, а работы считаются принятыми."
    res = repairer.verify_and_repair(sample, repair_ctx=ctx)
    print("Initial verdict:", res.initial_verdict)
    print("Repaired text:  ", res.repaired_text)
    print("New verdict:    ", res.repaired_receipt["verdict"])
