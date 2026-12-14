import unittest

from harness.plano import formato, impressao_digital, metricas

EXPLAIN = [{
    "Plan": {
        "Node Type": "Limit", "Actual Rows": 50, "Shared Hit Blocks": 10, "Shared Read Blocks": 2,
        "Plans": [{"Node Type": "Index Scan", "Index Name": "events_tenant_created_id_idx",
                   "Relation Name": "events", "Scan Direction": "Forward", "Total Cost": 12.3}],
    },
    "Planning Time": 0.1, "Execution Time": 0.05,
}]


class PlanoTest(unittest.TestCase):
    def test_formato_ignora_custos(self):
        outro = {**EXPLAIN[0]["Plan"], "Plans": [{**EXPLAIN[0]["Plan"]["Plans"][0], "Total Cost": 999}]}
        self.assertEqual(impressao_digital(EXPLAIN[0]["Plan"]), impressao_digital(outro))

    def test_formato_muda_quando_o_indice_some(self):
        sem_indice = {"Node Type": "Limit", "Plans": [{"Node Type": "Seq Scan", "Relation Name": "events"}]}
        self.assertNotEqual(impressao_digital(EXPLAIN[0]["Plan"]), impressao_digital(sem_indice))

    def test_metricas(self):
        m = metricas(EXPLAIN)
        self.assertEqual((m["shared_hit"], m["shared_read"], m["rows"]), (10, 2, 50))
        self.assertEqual(m["indexes"], ["events_tenant_created_id_idx"])
        self.assertEqual(m["shape"], formato(EXPLAIN[0]["Plan"]))


if __name__ == "__main__":
    unittest.main()
