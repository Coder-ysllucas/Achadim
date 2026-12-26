"""Decide o que é mesmo o produto pesquisado."""
import re
import unicodedata

# Só no começo do título: "placa com 2 coolers" não pode sumir.
ACESSORIOS = ("cooler", "ventoinha", "fan", "suporte", "cabo", "water block",
              "backplate", "kit upgrade", "computador", "notebook", "cpu gamer", "pc")
# Em qualquer parte do título: indica máquina pronta, não a peça.
MONTADOS = ("pc gamer", "pc completo", "computador gamer", "computador completo",
            "desktop gamer", "cpu gamer", "notebook", "laptop")
# Se a busca tiver uma destas, a pessoa quer a máquina.
QUER_MAQUINA = ("pc", "computador", "desktop", "notebook", "laptop")
DE_FORA = ("aliexpress", "ebay", "techinn")


def _limpo(texto):
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore")
    return sem_acento.decode().lower()


def _tem(palavras, texto):
    return re.search(rf"\b({'|'.join(palavras)})\b", texto) is not None


def serve(titulo, busca):
    titulo, busca = _limpo(titulo), _limpo(busca)
    # todo número da busca precisa estar no título; "6gb" não casa com "GDDR6"
    for numero, unidade in re.findall(r"(\d+)\s*(gb|tb)?", busca):
        fim = rf"\s*{unidade}" if unidade else r"(?!\d)"
        if not re.search(rf"(?<!\d){numero}{fim}", titulo):
            return False
    for palavra in ACESSORIOS:
        if re.match(rf"{palavra}\b", titulo) and not _tem((palavra,), busca):
            return False
    return _tem(QUER_MAQUINA, busca) or not _tem(MONTADOS, titulo)


def de_fora(loja):
    return _limpo(loja).startswith(DE_FORA)
