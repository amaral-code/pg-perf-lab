"""Métricas e "formato" de um plano do EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)."""

from __future__ import annotations

import hashlib
from typing import Any

# o que define o formato do plano: tipo de nó e o objeto que ele usa. Custos, linhas e
# número de workers ficam de fora, porque variam entre máquinas sem o plano ter mudado.
CHAVES_FORMATO = ("Node Type", "Strategy", "Join Type", "Index Name", "Relation Name", "Scan Direction")


def formato(no: dict[str, Any]) -> str:
    partes = [str(no[k]) for k in CHAVES_FORMATO if k in no and k != "Node Type"]
    rotulo = no["Node Type"] + (f"[{','.join(partes)}]" if partes else "")
    filhos = no.get("Plans", [])
    return rotulo + (" (" + " | ".join(formato(f) for f in filhos) + ")" if filhos else "")


def impressao_digital(no: dict[str, Any]) -> str:
    return hashlib.sha1(formato(no).encode()).hexdigest()[:12]


def nos(no: dict[str, Any]):
    yield no
    for f in no.get("Plans", []):
        yield from nos(f)


# nós cujo "Actual Rows" não é comparável com a estimativa
SEM_CONTAGEM = {"BitmapAnd", "BitmapOr"}  # sempre reportam 0 linhas
PARADA_CEDO = {"Limit"}                   # os filhos param de produzir antes do fim


def erro_estimativa(no: dict[str, Any]) -> float:
    """Pior razão entre linhas estimadas e reais na árvore (1 = perfeito, 10 = errou 10x).

    `Actual Rows` é média por loop, como `Plan Rows`. Ficam de fora: nós nunca executados,
    nós sem contagem (BitmapOr/And), tudo abaixo de um Limit e o lado interno de semi/anti
    join, que param no primeiro resultado e por isso "erram" sem o planejador ter errado.
    """
    pior = 1.0
    pilha = [no]
    while pilha:
        n = pilha.pop()
        if n.get("Actual Loops", 0) == 0:
            continue
        if n["Node Type"] not in SEM_CONTAGEM:
            estimado, real = max(n.get("Plan Rows", 0), 1), max(n.get("Actual Rows", 0), 1)
            pior = max(pior, estimado / real, real / estimado)
        if n["Node Type"] in PARADA_CEDO:
            continue
        filhos = n.get("Plans", [])
        if n.get("Join Type") in ("Semi", "Anti"):
            filhos = filhos[:1]
        pilha.extend(filhos)
    return round(pior, 2)


def metricas(explain: list[dict[str, Any]]) -> dict[str, Any]:
    raiz = explain[0]
    topo = raiz["Plan"]
    return {
        "exec_ms": raiz["Execution Time"],
        "planning_ms": raiz["Planning Time"],
        # BUFFERS do nó raiz já é cumulativo sobre a árvore
        "shared_hit": topo.get("Shared Hit Blocks", 0),
        "shared_read": topo.get("Shared Read Blocks", 0),
        "temp_read": topo.get("Temp Read Blocks", 0),
        "temp_written": topo.get("Temp Written Blocks", 0),
        "rows": topo.get("Actual Rows", 0),
        "estimate_error": erro_estimativa(topo),
        "shape": formato(topo),
        "fingerprint": impressao_digital(topo),
        "indexes": sorted({n["Index Name"] for n in nos(topo) if "Index Name" in n}),
    }
