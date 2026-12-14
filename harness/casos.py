"""Leitura de um caso: cases/NN-nome/{setup,teardown,before,after}.sql."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CASOS = RAIZ / "cases"
VARIANTES = ("before", "after")


@dataclass(frozen=True)
class Caso:
    id: str
    pasta: Path

    def sql(self, nome: str) -> str:
        arquivo = self.pasta / f"{nome}.sql"
        return arquivo.read_text() if arquivo.exists() else ""

    def variante(self, nome: str) -> tuple[list[str], str]:
        """Separa os comandos de preparo (SET, etc.) da consulta medida, que é a última."""
        comandos = dividir(self.sql(nome))
        if not comandos:
            raise ValueError(f"{self.id}: {nome}.sql vazio")
        return comandos[:-1], comandos[-1]


def dividir(sql: str) -> list[str]:
    """Divide em comandos por ';' fora de aspas, comentários e blocos $$ (suficiente para os casos)."""
    comandos, atual, i, n = [], [], 0, len(sql)
    aspas = dolar = None
    while i < n:
        c = sql[i]
        if dolar:
            if sql.startswith(dolar, i):
                atual.append(dolar)
                i += len(dolar)
                dolar = None
                continue
        elif aspas:
            if c == aspas:
                aspas = None
        elif sql.startswith("--", i):
            fim = sql.find("\n", i)
            i = n if fim < 0 else fim
            continue
        elif c in "'\"":
            aspas = c
        elif c == "$":
            fim = sql.find("$", i + 1)
            if fim > 0 and (sql[i + 1 : fim].isidentifier() or fim == i + 1):
                dolar = sql[i : fim + 1]
                atual.append(dolar)
                i = fim + 1
                continue
        elif c == ";":
            texto = "".join(atual).strip()
            if texto:
                comandos.append(texto)
            atual = []
            i += 1
            continue
        atual.append(c)
        i += 1
    texto = "".join(atual).strip()
    if texto:
        comandos.append(texto)
    return comandos


def listar(filtro: list[str] | None = None) -> list[Caso]:
    casos = [Caso(p.name, p) for p in sorted(CASOS.iterdir()) if p.is_dir() and (p / "before.sql").exists()]
    if filtro:
        casos = [c for c in casos if any(c.id.startswith(f) for f in filtro)]
    return casos
