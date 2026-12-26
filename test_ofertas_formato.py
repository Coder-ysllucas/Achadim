import unittest
from ofertas_formato import normalizar


class TesteOfertas(unittest.TestCase):
    def test_usa_o_total_e_ordena(self):
        lojas = [
            {"name": "KaBuM!", "price": "R$ 305,88", "total": "R$ 2.287,99", "link": "k"},
            {"name": "Pichau", "price": "R$ 186,28", "total": "R$ 1.899,99", "link": "p"},
        ]
        r = normalizar(lojas)
        self.assertEqual([o["loja"] for o in r], ["Pichau", "KaBuM!"])
        self.assertEqual(r[0]["total"], 1899.99)
        self.assertEqual(r[0]["frete"], "calcular na loja")

    def test_ignora_sem_total_ou_sem_link(self):
        self.assertEqual(normalizar([{"name": "a", "link": "x"},
                                     {"name": "b", "total": "R$ 10,00"}]), [])


if __name__ == "__main__":
    unittest.main()
