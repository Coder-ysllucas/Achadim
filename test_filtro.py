import unittest
from filtro import serve, de_fora

BUSCA = "placa de vídeo rtx 3050"


class TesteFiltro(unittest.TestCase):
    def test_mantem_a_placa(self):
        self.assertTrue(serve("Placa de Vídeo Galax RTX 3050 6GB com 2 coolers", BUSCA))

    def test_tira_o_que_nao_e_a_placa(self):
        for titulo in ("PC Gamer Ryzen 5 RTX 3050", "Suporte para RTX 3050",
                       "Placa de Vídeo RTX 4060", "Notebook Acer RTX 3050"):
            self.assertFalse(serve(titulo, BUSCA), titulo)

    def test_memoria_nao_confunde_com_gddr6(self):
        self.assertFalse(serve("RTX 3050 8GB GDDR6", "rtx 3050 6gb"))
        self.assertTrue(serve("RTX 3050 6 GB GDDR6", "rtx 3050 6gb"))

    def test_quem_busca_acessorio_recebe(self):
        self.assertTrue(serve("Suporte para placa de vídeo", "suporte placa de vídeo"))

    def test_loja_de_fora(self):
        self.assertTrue(de_fora("eBay - itlight"))
        self.assertFalse(de_fora("KaBuM!"))


if __name__ == "__main__":
    unittest.main()
