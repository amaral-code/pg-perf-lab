import unittest

from harness.casos import dividir, listar


class DividirTest(unittest.TestCase):
    def test_separa_por_ponto_e_virgula(self):
        self.assertEqual(dividir("set work_mem = '64MB'; select 1;"), ["set work_mem = '64MB'", "select 1"])

    def test_ignora_ponto_e_virgula_em_aspas_comentario_e_dolar(self):
        sql = "select ';' as a; -- fim; não\nselect $$x;y$$; select $f$a;b$f$"
        self.assertEqual(dividir(sql), ["select ';' as a", "select $$x;y$$", "select $f$a;b$f$"])

    def test_todo_caso_tem_before_e_after(self):
        for caso in listar():
            for variante in ("before", "after"):
                with self.subTest(caso=caso.id, variante=variante):
                    _, consulta = caso.variante(variante)
                    self.assertTrue(consulta.lower().lstrip().startswith(("select", "with", "insert", "update")))


if __name__ == "__main__":
    unittest.main()
