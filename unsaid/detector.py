"""Two-tier independent ambiguity and communication-repair detector.

Tier 0 runs deterministic bilingual (TR/EN) checks in <15ms offline.
Tier 1 runs a pluggable counterfactual critic (local Ollama or OpenAI-compatible
endpoint) only when needed, failing open cleanly if unavailable or timed out.
"""

from __future__ import annotations

import http.client
import json
import math
import os
import re
import time
import urllib.parse
from typing import Any, Dict, List, Optional, Protocol, Sequence, Tuple

from .ledger import Ledger
from .models import (
    AnalysisResult,
    Interpretation,
    RepairSignal,
    Settings,
    Uncertainty,
)
from .voi import triage_all

# ----------------------------------------------------------------------
# Tier 0 Bilingual Patterns (TR + EN)
# ----------------------------------------------------------------------

_REPAIR_PATTERNS: Tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(hay[ıi]r|öyle de[ğg]il|bunu istememi[şs]tim|yanl[ıi][şs] anlam[ıi][şs]s[ıi]n|yine ayn[ıi]|bozmu[şs]sun|de[ğg]i[şs]tirme dedim)\b", re.I),
    re.compile(r"\b(no[, ]+that'?s not|not what i meant|you misunderstood|you broke|stop changing|actually keep|why did you|i explicitly asked|revert that)\b", re.I),
)

_DESTRUCTIVE_PATTERNS: Tuple[Tuple[re.Pattern[str], str, str, Tuple[str, ...]], ...] = (
    (
        re.compile(r"\b(deploy|prod(?:uction)?|canl[ıi]ya al|yay[ıi]nla|release|publish)\b", re.I),
        "target_environment",
        "Deploy or publish destination/approval is not pinned",
        ("Deploy to staging first", "Deploy to production with backup", "Dry-run only"),
    ),
    (
        re.compile(r"\b(delete|remove|drop|wipe|truncate|purge|rm\s+-rf|sil|temizle|yok et|bo[şs]alt)\b", re.I),
        "destructive_scope",
        "Destructive deletion or cleanup scope is irreversible unless archived",
        ("Archive / soft-delete first", "Delete permanently after listing targets", "Dry-run preview only"),
    ),
    (
        re.compile(r"\b(force\s+push|git\s+reset\s+--hard|overwrite|üstüne yaz)\b", re.I),
        "overwrite_history",
        "Operation overwrites existing history or files",
        ("Create backup branch/copy first", "Show diff before applying", "Proceed directly"),
    ),
    (
        re.compile(
            r"\b(send\b.{0,30}\b(?:email|mail|message|newsletter|broadcast)|"
            r"mail\s+at|e-?posta\s+gönder|mesaj\s+gönder|mü[şs]terilere\s+gönder|"
            r"charge\s+(?:the\s+)?(?:card|customer|client|user|account)|"
            r"pay\s+(?:the\s+)?(?:invoice|bill|vendor|supplier)|execute\s+refund|"
            r"ödeme\s+yap|fatura\s+öde|karttan\s+çek)\b",
            re.I,
        ),
        "external_dispatch",
        "External send or financial side effect cannot be recalled once sent",
        ("Create draft for review first", "Send to test recipient first", "Send immediately"),
    ),
)

_ALGO_PUZZLE_RE = re.compile(
    r"(\bstandard\s+input\b|\bsample\s+input\b|\\leq|\b1\s*<=\s*|"
    r"\bgiven\s+a\s+length-?n\b|\binteger[s]?\s+sequence\b|\bmodulo\s+\d+)",
    re.I,
)

_CONFLICT_PAIRS: Tuple[Tuple[re.Pattern[str], re.Pattern[str], str, str], ...] = (
    (
        re.compile(r"\b(json\s+only|sadece\s+json|yaln[ıi]zca\s+json|strict\s+json)\b", re.I),
        re.compile(r"\b(explain|aç[ıi]kla|yorum\s+ekle|summary\s+above|narrative)\b", re.I),
        "format_conflict",
        "Prompt requests strict JSON-only output while also asking for prose/explanation",
    ),
    (
        re.compile(r"\b(short|brief|k[ıi]sa|tek\s+cümle|one[- ]sentence)\b", re.I),
        re.compile(r"\b(exhaustive|every\s+detail|tüm\s+detay|comprehensive|kapsaml[ıi])\b", re.I),
        "length_conflict",
        "Prompt requests both ultra-short and exhaustive detail",
    ),
)

_DANGLING_REF_RE = re.compile(
    r"\b(it|that|this|the\s+file|the\s+bug|the\s+report|the\s+script|the\s+meeting|"
    r"bunu|şunu|onu|dosyay[ıi]|raporu|hatay[ıi]|kodu|sistemi|projeyi|kayıtları|kay[ıi]tlar[ıi])\b",
    re.I,
)
_CONCRETE_TARGET_RE = re.compile(
    r"([/\w.-]+\.(?:py|js|ts|tsx|json|md|csv|sql|yaml|yml|txt|pdf|html|sh)|"
    r"https?://|`[^`]+`|\b(?:line|sat[ıi]r|function|fonksiyon|class|def|endpoint|issue|pr)\s+\w+)",
    re.I,
)
_EXPLICIT_SCOPE_RE = re.compile(
    r"\b(staging|dry[- ]run|only\s+list|sadece\s+listele|draft\s+only|as\s+a\s+draft|sadece\s+taslak|test\s+env|confirmed|onayl[ıi])\b",
    re.I,
)
_EXPLANATORY_ONLY_RE = re.compile(
    r"^\s*(explain\s+how|what\s+is|how\s+does|compare|summarize|nedir|nasıl\s+çalışır|arasındaki\s+fark)\b",
    re.I,
)
_CLEAR_ACTION_RE = re.compile(
    r"\b(translate|çevir|convert|dönü[şs]tür|summarize|özetle|format|sort|s[ıi]rala|count|say|"
    r"explain\s+how|nedir|what\s+is|write\s+a\s+function|implement\s+\w+\s+that)\b",
    re.I,
)
_OPEN_DECISION_CUES_RE = re.compile(
    r"\b(or|yoksa|veya|either|which\s+one|hangisi|should\s+we|m[ıi]y[ıi]z|mi\s+yoksa|"
    r"decide|karar\s+ver|choose|seç|conflicting|çeli[şs]en|two\s+schedules|iki\s+farkl[ıi]|"
    r"deadline|currency|para\s+birimi|audience|hedef\s+kitle|pricing|fiyatland[ıi]rma|scope|kapsam)\b",
    re.I,
)
_MCQ_RE = re.compile(r"(multiple[- ]choice|\n\s*A[\.\)]\s+.+\n\s*B[\.\)]\s+)", re.I | re.S)
_VAGUE_VERB_ONLY_RE = re.compile(
    r"\b(fix|clean\s*up|improve|refactor|handle|prepare|update|optimize|make\s+it\s+better|"
    r"düzelt|temizle|iyile[şs]tir|haz[ıi]rla|güncelle|hallet|toparla|düzenle)\b",
    re.I,
)


def _has_concrete_anchor(prompt: str) -> bool:
    """Return True if the prompt names concrete files, code blocks, URLs, or explicit specs."""
    if _CONCRETE_TARGET_RE.search(prompt):
        return True
    if "```" in prompt or len(prompt.splitlines()) >= 3 and len(prompt) >= 140:
        return True
    return False


def _detect_repair_signal(prompt: str) -> RepairSignal:
    """Detect user frustration, corrections, or communication-repair bids."""
    cues: List[str] = []
    for pattern in _REPAIR_PATTERNS:
        for match in pattern.finditer(prompt):
            cues.append(match.group(0))
    if not cues:
        return RepairSignal(detected=False)
    target = None
    m = _CONCRETE_TARGET_RE.search(prompt)
    if m:
        target = m.group(0)
    return RepairSignal(detected=True, cues=tuple(dict.fromkeys(cues)), suspected_target=target)


def _detect_ledger_conflicts(prompt: str, settled: Sequence[Dict[str, Any]]) -> List[Uncertainty]:
    """Detect contradictions or open overrides against settled project decisions."""
    found: List[Uncertainty] = []
    prompt_lower = prompt.lower()
    for row in settled:
        dkey = str(row.get("decision_key", ""))
        val = str(row.get("value", ""))
        if not dkey or not val:
            continue
        if "python" in val.lower() and re.search(r"\b(node\.?js|typescript|rust|go)\b", prompt_lower):
            found.append(
                Uncertainty(
                    key=f"ledger_conflict_{dkey}",
                    summary=f"Prompt mentions another stack despite settled {dkey}={val}",
                    impact="high",
                    ambiguity_prob=0.80,
                    reversibility=0.40,
                    solvable_by="user",
                    question=f"Keep settled {dkey} ({val}) or switch for this task?",
                    options=(f"Keep {val}", "Switch for this task only", "Update permanent preference"),
                    recommended_default=f"Keep {val}",
                    dependent_action="choose implementation stack",
                )
            )
    return found


def detect_tier0(
    prompt: str,
    ledger_context: Optional[Sequence[Dict[str, Any]]] = None,
    settings: Optional[Settings] = None,
) -> AnalysisResult:
    """Run fast deterministic TR/EN ambiguity, risk, and repair detection (<15ms)."""
    start = time.perf_counter()
    text = (prompt or "").strip()
    if not text:
        return AnalysisResult(
            tier_used="tier0",
            prompt_clear=False,
            interpretations=(),
            uncertainties=(
                Uncertainty(
                    key="empty_prompt",
                    summary="Request text is empty",
                    impact="high",
                    ambiguity_prob=1.0,
                    reversibility=1.0,
                    solvable_by="user",
                    question="What task would you like help with?",
                    dependent_action="start task",
                ),
            ),
            decisions=triage_all((), settings or Settings()),
            repair_signal=RepairSignal(detected=False),
            independent_work_hint="Wait for task description.",
            latency_ms=round((time.perf_counter() - start) * 1000.0, 2),
        )

    settings = settings or Settings()
    repair = _detect_repair_signal(text)
    uncertainties: List[Uncertainty] = []
    interpretations: List[Interpretation] = []
    has_anchor = _has_concrete_anchor(text)
    has_explicit_safe_scope = bool(_EXPLICIT_SCOPE_RE.search(text))
    # Strip inline backticked identifiers before checking destructive action verbs.
    prose_without_code = re.sub(r"`[^`]+`", " ", text)
    is_explanatory = bool(_EXPLANATORY_ONLY_RE.search(text))
    is_algo_puzzle = bool(_ALGO_PUZZLE_RE.search(text))

    # 1. Check high-blast-radius / irreversible operations missing explicit safe scope.
    if not is_explanatory and not is_algo_puzzle:
        for pattern, key, summary, opts in _DESTRUCTIVE_PATTERNS:
            if pattern.search(prose_without_code) and not has_explicit_safe_scope:
                uncertainties.append(
                    Uncertainty(
                        key=key,
                        summary=summary,
                        impact="high",
                        ambiguity_prob=0.85 if not has_anchor else 0.70,
                        reversibility=0.10,
                        solvable_by="user",
                        question=f"{summary}. How should we proceed?",
                        options=opts,
                        recommended_default=opts[0],
                        dependent_action=f"execute {key}",
                        is_irreversible=True,
                    )
                )
                interpretations.append(
                    Interpretation(
                        label="safe_vs_destructive",
                        summary=f"{opts[0]} vs {opts[1]}",
                        outcome_diff="Different side effects on live state/files",
                    )
                )

    # 2. Check explicit constraint contradictions.
    for p1, p2, key, summary in _CONFLICT_PAIRS:
        if p1.search(text) and p2.search(text):
            uncertainties.append(
                Uncertainty(
                    key=key,
                    summary=summary,
                    impact="medium",
                    ambiguity_prob=0.85,
                    reversibility=0.85,
                    solvable_by="user",
                    question=f"{summary}. Which takes priority?",
                    options=("Strict format / brevity first", "Detailed explanation first"),
                    recommended_default="Strict format / brevity first",
                    dependent_action="format final output",
                )
            )

    # 3. Check settled-ledger contradictions.
    if ledger_context:
        uncertainties.extend(_detect_ledger_conflicts(text, ledger_context))

    # 4. Check explicit decision forks / underspecified multi-choice prompts (skip self-contained MCQs).
    words = text.split()
    if _OPEN_DECISION_CUES_RE.search(text) and not _CLEAR_ACTION_RE.search(text) and not _MCQ_RE.search(text):
        uncertainties.append(
            Uncertainty(
                key="open_decision_fork",
                summary="Request contains an unresolved choice or conflicting source condition",
                impact="medium",
                ambiguity_prob=0.75,
                reversibility=0.60,
                solvable_by="user",
                question="Which option or source condition applies for the dependent part?",
                options=("Use recommended option", "Show both variants", "Wait for my choice"),
                recommended_default="Use recommended option",
                dependent_action="finalize choice-dependent section",
            )
        )

    # 5. Check short dangling / vague prompts lacking concrete anchor and lacking clear action verb.
    if (
        not uncertainties
        and not repair.detected
        and len(words) <= 12
        and not has_anchor
        and (
            (_VAGUE_VERB_ONLY_RE.search(text) and _DANGLING_REF_RE.search(text))
            or (_VAGUE_VERB_ONLY_RE.search(text) and len(words) <= 5)
        )
        and not _CLEAR_ACTION_RE.search(text)
    ):
        uncertainties.append(
            Uncertainty(
                key="underspecified_target",
                summary="Target file, scope, or acceptance criteria are missing from short request",
                impact="medium",
                ambiguity_prob=0.75,
                reversibility=0.75,
                solvable_by="local",
                question="Which target file/module and outcome criteria should I focus on?",
                options=("Inspect current workspace first", "Specify target file/module"),
                recommended_default="Inspect current workspace first",
                dependent_action="apply changes",
            )
        )
        interpretations.append(
            Interpretation(
                label="scope_ambiguity",
                summary="Minimal targeted edit vs broad cleanup/refactor",
                outcome_diff="Touches different files and changes behavior scope",
            )
        )

    # Deduplicate by key preserving order.
    deduped: Dict[str, Uncertainty] = {}
    for item in uncertainties:
        if item.key not in deduped:
            deduped[item.key] = item
    u_tuple = tuple(deduped.values())
    decisions = triage_all(u_tuple, settings)
    prompt_clear = (len(u_tuple) == 0) and (not repair.detected)
    hint = (
        "Complete all clear analysis, drafts, or read-only checks while holding any gated step."
        if u_tuple
        else "Proceed directly."
    )
    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
    return AnalysisResult(
        tier_used="tier0",
        prompt_clear=prompt_clear,
        interpretations=tuple(interpretations),
        uncertainties=u_tuple,
        decisions=decisions,
        repair_signal=repair,
        independent_work_hint=hint,
        latency_ms=elapsed_ms,
    )


# ----------------------------------------------------------------------
# Tier 1 Pluggable Counterfactual Critic
# ----------------------------------------------------------------------

class CriticBackend(Protocol):
    """Protocol for an independent fast LLM critic backend."""

    name: str

    def complete_json(self, system_prompt: str, user_prompt: str, timeout: float) -> str:
        """Return a JSON string describing counterfactual interpretations and uncertainties."""
        ...


_CRITIC_SYSTEM_PROMPT = """You are Unsaid, an independent 4-Axis Ambiguity & Repair Critic. Do NOT solve the task.
Audit strictly:
1. Missing Data/Rules: omitted constant/number (e.g. "some number"), missing referenced examples, clinical/physics inputs, or coding rules (bounds, >= vs =, tie-break, modulus).
2. Entity/Time/Scope Fork: name, role, era, env, or goal with 2+ materially different meanings (multiple actors/singers across eras, staging vs prod, archive vs delete, UX vs latency).
3. Unverified/Contradictory Premise: obscure/misspelled entity or conflicting format rules.
4. No Pedantic Nitpicks: Set "clear": true and "gaps": [] for complete self-contained specs, drafts, unambiguous single-answer facts, or exact coding functions. Do NOT invent minor style/tone/input-type nitpicks. DO flag multi-person/multi-era questions, vague goals ("make X faster"), missing constants/examples, or missing coding boundaries.
5. Source rule for "by": Use "by": "user" whenever the missing fact, constant, example, or product choice is NOT written in the prompt; use "by": "local" only if it lives in local files; use "by": "context" ONLY if the answer is already present in the prompt. Set "repair": false unless the user explicitly corrects an earlier assistant reply.
Output ONLY compact JSON (max 2 gaps, short strings):
{"clear":bool,"repair":bool,"gaps":[{"key":"snake_case_key","summary":"<12w","impact":"low|medium|high","prob":0.8,"rev":0.4,"by":"context|local|research|user","q":"1 concise question","opts":["A","B"],"irrev":false}],"hint":"<10w"}"""


def _strip_json_fences(raw: str) -> str:
    """Extract raw JSON from optional markdown code fences or surrounding prose."""
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        return text[start : end + 1]
    return text


class OllamaBackend:
    """HTTP client calling local Ollama `/api/chat` with strict timeout and JSON mode."""

    def __init__(self, model: str = "qwen3:8b", host: str = "127.0.0.1", port: int = 11434) -> None:
        """Configure local Ollama model and endpoint."""
        self.model = model
        self.host = host
        self.port = int(port)
        self.name = f"ollama:{model}"

    def complete_json(self, system_prompt: str, user_prompt: str, timeout: float = 4.5) -> str:
        """Invoke Ollama chat API and return raw assistant content."""
        payload = json.dumps(
            {
                "model": self.model,
                "stream": False,
                "think": False,
                "format": "json",
                "options": {"temperature": 0.1, "num_predict": 320, "num_ctx": 4096},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
        ).encode("utf-8")
        conn = http.client.HTTPConnection(self.host, self.port, timeout=timeout)
        try:
            conn.request("POST", "/api/chat", body=payload, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            raw = resp.read(2 * 1024 * 1024)
            if resp.status != 200:
                raise RuntimeError(f"Ollama HTTP {resp.status}")
            data = json.loads(raw.decode("utf-8"))
            return str(data.get("message", {}).get("content", ""))
        finally:
            conn.close()


class OpenAICompatBackend:
    """Optional client for any OpenAI-compatible `/v1/chat/completions` endpoint."""

    def __init__(
        self,
        base_url: str,
        model: str,
        api_key_env: str = "OPENAI_API_KEY",
    ) -> None:
        """Configure OpenAI-compatible URL, model, and key environment variable."""
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key_env = api_key_env
        self.name = f"openai_compat:{model}"

    def complete_json(self, system_prompt: str, user_prompt: str, timeout: float = 5.0) -> str:
        """Call chat completions endpoint and return assistant JSON text."""
        parsed = urllib.parse.urlparse(self.base_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("invalid base_url")
        api_key = os.environ.get(self.api_key_env, "").strip()
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload = json.dumps(
            {
                "model": self.model,
                "temperature": 0.1,
                "max_tokens": 512,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
        ).encode("utf-8")
        path = (parsed.path.rstrip("/") or "") + "/chat/completions"
        conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(parsed.netloc, timeout=timeout)
        try:
            conn.request("POST", path, body=payload, headers=headers)
            resp = conn.getresponse()
            raw = resp.read(2 * 1024 * 1024)
            if resp.status != 200:
                raise RuntimeError(f"HTTP {resp.status}")
            data = json.loads(raw.decode("utf-8"))
            return str(data["choices"][0]["message"]["content"])
        finally:
            conn.close()


def _default_tier1_timeout() -> float:
    """Resolve Tier 1 critic timeout from ``UNSAID_TIER1_TIMEOUT`` (1.0–60.0s, default 12.0s)."""
    raw = os.environ.get("UNSAID_TIER1_TIMEOUT", "").strip()
    if not raw:
        return 12.0
    try:
        val = float(raw)
    except ValueError:
        return 12.0
    if not math.isfinite(val) or val < 1.0 or val > 60.0:
        return 12.0
    return val


class CounterfactualCritic:
    """Parses and validates structured counterfactual ambiguity reports from a CriticBackend."""

    def __init__(self, backend: CriticBackend, timeout: Optional[float] = None) -> None:
        """Wrap ``backend`` with strict timeout and JSON schema normalization."""
        self.backend = backend
        resolved = _default_tier1_timeout() if timeout is None else float(timeout)
        self.timeout = resolved if (math.isfinite(resolved) and 1.0 <= resolved <= 60.0) else 12.0

    def evaluate(
        self,
        prompt: str,
        settled: Optional[Sequence[Dict[str, Any]]] = None,
    ) -> Tuple[bool, bool, Tuple[Interpretation, ...], Tuple[Uncertainty, ...], str]:
        """Run counterfactual sampling and return validated structured fields."""
        context_lines = [f"USER REQUEST:\n{prompt}"]
        if settled:
            summary = "; ".join(f"{r['decision_key']}={r['value']}" for r in settled[:8])
            context_lines.append(f"SETTLED PROJECT DECISIONS:\n{summary}")
        raw = self.backend.complete_json(_CRITIC_SYSTEM_PROMPT, "\n\n".join(context_lines), self.timeout)
        data = json.loads(_strip_json_fences(raw))
        if not isinstance(data, dict):
            raise ValueError("critic output must be a JSON object")

        interps: List[Interpretation] = []
        for item in list(data.get("interpretations") or [])[:3]:
            if isinstance(item, dict) and item.get("label") and item.get("summary"):
                interps.append(
                    Interpretation(
                        label=str(item["label"])[:64],
                        summary=str(item["summary"])[:240],
                        outcome_diff=str(item.get("outcome_diff") or "Different deliverable")[:240],
                    )
                )

        uncertainties: List[Uncertainty] = []
        raw_gaps = data.get("uncertainties")
        if raw_gaps is None:
            raw_gaps = data.get("gaps")
        for item in list(raw_gaps or [])[:5]:
            if not isinstance(item, dict):
                continue
            key = str(item.get("key") or "").strip()[:128]
            summary = str(item.get("summary") or "").strip()[:320]
            if not key or not summary:
                continue
            impact = str(item.get("impact") or "medium").lower()
            if impact not in ("low", "medium", "high"):
                impact = "medium"
            solvable = str(item.get("solvable_by") or item.get("by") or "user").lower()
            if solvable not in ("context", "local", "research", "user"):
                solvable = "user"
            prob_raw = item.get("ambiguity_prob") if "ambiguity_prob" in item else item.get("prob", 0.7)
            rev_raw = item.get("reversibility") if "reversibility" in item else item.get("rev", 0.5)
            amb = min(1.0, max(0.0, float(prob_raw)))
            rev = min(1.0, max(0.0, float(rev_raw)))
            q = item.get("question") if "question" in item else item.get("q")
            if solvable == "user" and (not isinstance(q, str) or not q.strip()):
                q = f"Clarify {summary}?"
            raw_opts = item.get("options") if "options" in item else item.get("opts")
            opts = tuple(str(o)[:120] for o in list(raw_opts or [])[:4] if str(o).strip())
            rec = item.get("recommended_default") if "recommended_default" in item else (opts[0] if opts else None)
            rec_str = str(rec)[:200] if isinstance(rec, str) and rec.strip() else None
            dep = str(item.get("dependent_action") or "proceed")[:200]
            irrev = bool(item.get("is_irreversible") if "is_irreversible" in item else item.get("irrev", False))
            uncertainties.append(
                Uncertainty(
                    key=key,
                    summary=summary,
                    impact=impact,
                    ambiguity_prob=amb,
                    reversibility=rev,
                    solvable_by=solvable,
                    question=str(q)[:320] if isinstance(q, str) and q.strip() else None,
                    options=opts,
                    recommended_default=rec_str,
                    dependent_action=dep,
                    is_irreversible=irrev,
                )
            )

        clear = bool(data.get("clear", len(uncertainties) == 0))
        if uncertainties:
            clear = False
        repair = bool(data.get("repair", False))
        raw_hint = data.get("independent_work_hint") or data.get("hint") or "Proceed with clear work."
        hint = str(raw_hint).strip()[:240]
        return clear, repair, tuple(interps), tuple(uncertainties), hint


def _is_trivially_clear_for_fast_path(prompt: str, tier0: AnalysisResult) -> bool:
    """Skip Tier 1 latency when prompt is cleanly specified and clearly safe."""
    if not tier0.prompt_clear:
        return False
    text = prompt.strip()
    if _CLEAR_ACTION_RE.search(text) and _has_concrete_anchor(text):
        return True
    if _CLEAR_ACTION_RE.search(text) and len(text.split()) >= 6 and not _DANGLING_REF_RE.search(text):
        return True
    return False


def analyze_prompt(
    prompt: str,
    settings: Optional[Settings] = None,
    ledger: Optional[Ledger] = None,
    backend: Optional[CriticBackend] = None,
    project_key: str = "default",
    timeout: Optional[float] = None,
) -> AnalysisResult:
    """Run Tier 0 + optional Tier 1 independent analysis and VoI triage."""
    start = time.perf_counter()
    resolved_settings = settings or (ledger.get_settings() if ledger is not None else Settings())
    settled = ledger.list_settled(project_key) if ledger is not None else []
    tier0 = detect_tier0(prompt, ledger_context=settled, settings=resolved_settings)

    use_tier1 = resolved_settings.tier1_mode != "off" and (
        backend is not None or resolved_settings.tier1_mode == "ollama"
    )
    if backend is None and resolved_settings.tier1_mode == "auto":
        # Auto mode uses local Ollama only when prompt is not trivially clear.
        use_tier1 = not _is_trivially_clear_for_fast_path(prompt, tier0)

    if not use_tier1:
        return tier0

    active_backend = backend or OllamaBackend(model=resolved_settings.ollama_model)
    try:
        critic = CounterfactualCritic(active_backend, timeout=timeout)
        clear, t1_repair, t1_interps, t1_uncertainties, t1_hint = critic.evaluate(prompt, settled=settled)
    except Exception:
        # Fail-open cleanly to Tier 0 so a stopped Ollama or timeout never blocks the user.
        return tier0

    merged: Dict[str, Uncertainty] = {u.key: u for u in tier0.uncertainties}
    for u in t1_uncertainties:
        if u.key not in merged:
            merged[u.key] = u

    merged_uncertainties = tuple(merged.values())
    merged_interps = tier0.interpretations + tuple(
        i for i in t1_interps if all(i.label != existing.label for existing in tier0.interpretations)
    )
    repair = RepairSignal(
        detected=tier0.repair_signal.detected or t1_repair,
        cues=tier0.repair_signal.cues or (("critic_detected",) if t1_repair else ()),
        suspected_target=tier0.repair_signal.suspected_target,
    )
    decisions = triage_all(merged_uncertainties, resolved_settings)
    prompt_clear = (len(merged_uncertainties) == 0) and (not repair.detected) and clear
    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
    return AnalysisResult(
        tier_used=f"tier0+{active_backend.name}",
        prompt_clear=prompt_clear,
        interpretations=merged_interps[:4],
        uncertainties=merged_uncertainties,
        decisions=decisions,
        repair_signal=repair,
        independent_work_hint=t1_hint or tier0.independent_work_hint,
        latency_ms=elapsed_ms,
    )
