"""Gravação das execuções em Parquet (uma linha por execução medida)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

from .casos import RAIZ

PASTA = RAIZ / "results"


def gravar(linhas: list[dict[str, Any]]) -> Path:
    PASTA.mkdir(exist_ok=True)
    sha = linhas[0]["git_sha"] if linhas else "vazio"
    arquivo = PASTA / f"execucoes-{datetime.now(UTC):%Y%m%dT%H%M%S}-{sha}.parquet"
    pq.write_table(pa.Table.from_pylist(linhas), arquivo, compression="zstd")
    return arquivo
