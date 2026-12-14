import json
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock

import pyarrow as pa
import pyarrow.parquet as pq

from harness import baseline


def execucoes(caminho: Path, after_shape: str, after_ms: float, indices: str) -> Path:
    linhas = []
    variantes = (("before", "Seq Scan[events]", 100.0, ""), ("after", after_shape, after_ms, indices))
    for variante, shape, ms, idx in variantes:
        for run in range(4):
            linhas.append({"case_id": "02-x", "variant": variante, "run": run, "cold": run == 0, "exec_ms": ms,
                           "shape": shape, "fingerprint": str(hash(shape)), "indexes": idx,
                           "dataset_rows": 5_000_000, "measured_at": datetime.now(UTC)})
    pq.write_table(pa.Table.from_pylist(linhas), caminho)
    return caminho


class BaselineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.patch = mock.patch.object(baseline, "PASTA", self.tmp / "baselines")
        self.patch.start()
        bom = execucoes(self.tmp / "bom.parquet", "Index Scan[idx_fila]", 0.5, "idx_fila")
        baseline.gravar(bom)

    def tearDown(self):
        self.patch.stop()

    def test_grava_por_tamanho(self):
        dados = json.loads((self.tmp / "baselines" / "M" / "02-x.json").read_text())
        self.assertEqual(dados["speedup"], 200.0)

    def test_mesmo_plano_passa(self):
        falhas, _ = baseline.comparar(execucoes(self.tmp / "igual.parquet", "Index Scan[idx_fila]", 0.6, "idx_fila"))
        self.assertEqual(falhas, [])

    def test_indice_removido_falha_dizendo_qual(self):
        falhas, _ = baseline.comparar(execucoes(self.tmp / "sem.parquet", "Seq Scan[events]", 90.0, ""))
        self.assertEqual(len(falhas), 2)
        self.assertIn("idx_fila", falhas[0])

    def test_ruido_em_speedup_alto_nao_falha(self):
        falhas, _ = baseline.comparar(execucoes(self.tmp / "ruido.parquet", "Index Scan[idx_fila]", 2.0, "idx_fila"))
        self.assertEqual(falhas, [])  # 50x contra 200x de baseline: acima do teto de 20x


if __name__ == "__main__":
    unittest.main()
