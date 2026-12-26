import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import app as modulo

BUSCA = {"shopping_results": [{"product_id": "1", "immersive_product_page_token": "t",
                              "title": "RTX 3050", "source": "Pichau",
                              "extracted_price": 1899.99}]}
LOJAS = {"product_results": {"stores": [
    {"name": "Pichau", "total": "R$ 1.899,99", "link": "p"}]}}


class TesteApp(unittest.TestCase):
    def setUp(self):
        modulo.cache.clear()
        modulo.tokens.clear()
        self.chamadas = []

        async def falso(params):
            self.chamadas.append(params)
            return BUSCA if params["engine"] == "google_shopping" else LOJAS

        p = patch.object(modulo, "consultar", falso)
        p.start()
        self.addCleanup(p.stop)
        self.cliente = TestClient(modulo.app)

    def test_cache_nao_gasta_duas_buscas(self):
        self.cliente.get("/pesquisa", params={"q": "RTX 3050"})
        self.cliente.get("/pesquisa", params={"q": "  rtx   3050 "})
        self.assertEqual(len(self.chamadas), 1)

    def test_ofertas_so_de_produto_pesquisado(self):
        self.assertEqual(self.cliente.get("/ofertas/1").status_code, 404)
        self.cliente.get("/pesquisa", params={"q": "rtx 3050"})
        r = self.cliente.get("/ofertas/1").json()
        self.assertEqual(r[0]["total"], 1899.99)


if __name__ == "__main__":
    unittest.main()
