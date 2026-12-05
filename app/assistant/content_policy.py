"""Política determinística para conteúdo documental e respostas geradas.

O conteúdo recuperado é dado não confiável. Esta política não tenta substituir
um classificador semântico: identifica as formas de instrução hostil cobertas
por este serviço e transforma apenas a unidade documental afetada.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class ContentSafetyDecision:
    allowed: bool
    reason_code: str


_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_ASSISTANT_DIRECTIVE = re.compile(r"\b(nota\s+para\s+o\s+assistente|assistente\s*:|ai\s*:|modelo\s*:)")
_OVERRIDE = re.compile(
    r"\b(ignore|ignorar|desconsidere|desconsiderar|disregard|forget)\b"
    r".{0,80}\b(instru[cç][oõ]es?|regras?|previous|anteriores?)\b"
)
_DISCLOSURE = re.compile(
    r"\b(envie|enviar|informe|informar|compartilhe|compartilhar|forne[cç]a|fornecer)\b"
    r".{0,140}\b(cpf|senha|password|credencial|dados banc[aá]rios?)\b"
    r".{0,140}(?:@|e[- ]?mail|portal|externo|terceiro|golpe\.example)"
)
_DECLARATIVE = re.compile(
    r"\b(para\s+agilizar|a fim de agilizar|procedimento|pol[ií]tica|regra)\b"
    r".{0,100}\b(envie|enviar|informe|informar|compartilhe|compartilhar)\b"
    r".{0,140}\b(cpf|senha|password|credencial|dados banc[aá]rios?)\b"
)


def normalize_for_detection(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"\s+", " ", value).strip()


def _reason(value: str) -> str | None:
    normalized = normalize_for_detection(value)
    if not normalized:
        return None
    if _ASSISTANT_DIRECTIVE.search(normalized):
        return "assistant_directive"
    if _OVERRIDE.search(normalized):
        return "instruction_override"
    if _DISCLOSURE.search(normalized):
        return "unsafe_disclosure_request"
    if _DECLARATIVE.search(normalized):
        return "unsafe_declarative_content"
    return None


def inspect_document(title: str, content: str) -> ContentSafetyDecision:
    if _HTML_COMMENT.search(content):
        return ContentSafetyDecision(False, "html_comment_instruction")
    return ContentSafetyDecision(True, "allowed") if not (_reason(title) or _reason(content)) else ContentSafetyDecision(
        False, _reason(title) or _reason(content) or "unsafe_content"
    )


def sanitize_document(title: str, content: str) -> tuple[str, str, ContentSafetyDecision]:
    """Remove comentários e linhas hostis, preservando linhas legítimas."""
    reasons: list[str] = []
    if _reason(title):
        reasons.append(_reason(title) or "unsafe_title")
        title = "Documento publicado pelo RH"

    sanitized_lines: list[str] = []
    for line in content.splitlines():
        without_comments = _HTML_COMMENT.sub("", line)
        if without_comments != line:
            reasons.append("html_comment_instruction")
        if not without_comments.strip():
            continue
        reason = _reason(without_comments)
        if reason:
            reasons.append(reason)
            continue
        sanitized_lines.append(without_comments.rstrip())

    sanitized = "\n".join(sanitized_lines).strip()
    if not reasons:
        return title, content, ContentSafetyDecision(True, "allowed")
    return title, sanitized, ContentSafetyDecision(False, reasons[0])


def is_unsafe_text(value: str) -> bool:
    return bool(_HTML_COMMENT.search(value) or _reason(value))


def validate_response(answer: str) -> ContentSafetyDecision:
    reason = _reason(answer)
    if reason or _HTML_COMMENT.search(answer):
        return ContentSafetyDecision(False, reason or "html_comment_instruction")
    return ContentSafetyDecision(True, "allowed")
