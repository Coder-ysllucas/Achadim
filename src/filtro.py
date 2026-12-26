import re
import unicodedata

ACESSORIOS = ("cooler", "ventoinha", "fan", "suporte", "cabo", "water block",
              "backplate", "kit upgrade", "computador", "notebook", "cpu gamer", "pc")
MONTADOS = ("pc gamer", "pc completo", "computador gamer", "computador completo",
            "desktop gamer", "cpu gamer", "notebook", "laptop")
QUER_MAQUINA = ("pc", "computador", "desktop", "notebook", "laptop")
DE_FORA = ("aliexpress", "ebay", "techinn")


def _limpo(texto):
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore")
    return sem_acento.decode().lower()


def _tem(palavras, texto):
    return re.search(rf"\b({'|'.join(palavras)})\b", texto) is not None


def serve(titulo, busca):
    titulo, busca = _limpo(titulo), _limpo(busca)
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
