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


class ErroEstimativaTest(unittest.TestCase):
    def test_pior_no_da_arvore(self):
        from harness.plano import erro_estimativa

        arvore = {"Node Type": "Hash Join", "Plan Rows": 10, "Actual Rows": 10, "Actual Loops": 1,
                  "Plans": [{"Node Type": "Seq Scan", "Plan Rows": 63, "Actual Rows": 1618, "Actual Loops": 2},
                            {"Node Type": "Hash", "Plan Rows": 5, "Actual Rows": 0, "Actual Loops": 0}]}
        self.assertEqual(erro_estimativa(arvore), round(1618 / 63, 2))

    def test_ignora_o_que_para_cedo(self):
        from harness.plano import erro_estimativa

        limite = {"Node Type": "Limit", "Plan Rows": 50, "Actual Rows": 50, "Actual Loops": 1,
                  "Plans": [{"Node Type": "Index Scan", "Plan Rows": 9000, "Actual Rows": 50, "Actual Loops": 1}]}
        self.assertEqual(erro_estimativa(limite), 1.0)


if __name__ == "__main__":
    unittest.main()
