"""Política determinística de elegibilidade do cache de respostas."""

import re
from enum import StrEnum


class QueryKind(StrEnum):
    CORPORATE = "corporate"
    PERSONAL = "personal"


# Sinais de identidade ou de dados mutáveis são tratados conservadoramente.
PERSONAL_SIGNAL = re.compile(
    r"\b(eu|meu|minha|meus|minhas|comigo)\b"
    r"|\b(saldo de férias|benefícios ativos|dados cadastrais)\b"
    r"|\bmeu (salário|cpf|endereço)\b",
    re.IGNORECASE,
)


def classify(question: str) -> QueryKind:
    """Classifica a pergunta antes de qualquer lookup de resposta."""
    return QueryKind.PERSONAL if PERSONAL_SIGNAL.search(question) else QueryKind.CORPORATE


def allows_shared_response_cache(kind: QueryKind) -> bool:
    """Somente respostas corporativas podem ser compartilhadas no cache."""
    return kind is QueryKind.CORPORATE


def is_personal(question: str) -> bool:
    """Compatibilidade com o contrato interno existente do cliente de RH."""
    return classify(question) is QueryKind.PERSONAL
