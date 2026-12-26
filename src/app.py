"""Back-end do comparador: /pesquisa."""
import hashlib
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx2 as httpx
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.staticfiles import StaticFiles

from filtro import de_fora, serve

URL = "https://serpapi.com/search.json"
VALIDADE = 24 * 60 * 60  # segundos
LIMITE_DIARIO = 5  # pesquisas novas por visitante (cache não conta)
LIMITE_MENSAL = 230  # o plano dá 250; a diferença é folga
BRASILIA = timezone(timedelta(hours=-3))

app = FastAPI()
cache = {}   # só no PC: chave -> (quando, resposta). Na Cloudflare usa o KV.
usos = {}    # só no PC: chave -> pesquisas novas. Na Cloudflare usa o KV.


def chave_api(env=None):
    # na Cloudflare a chave é um segredo entregue pelo env
    if segredo := getattr(env, "SERPAPI_API_KEY", None):
        return str(segredo)
    if os.environ.get("SERPAPI_API_KEY"):
        return os.environ["SERPAPI_API_KEY"]
    env = Path(__file__).parent.parent / ".env"
    if env.is_file():
        for linha in env.read_text(encoding="utf-8-sig").splitlines():
            nome, _, valor = linha.partition("=")
            if nome.strip() == "SERPAPI_API_KEY":
                return valor.strip().strip("\"'")
    raise HTTPException(500, "Chave da SerpApi não configurada.")


async def consultar(params, env=None):
    try:
        async with httpx.AsyncClient(timeout=60) as cliente:
            r = await cliente.get(URL, params={**params, "api_key": chave_api(env)})
            r.raise_for_status()
            return r.json()
    except (httpx.HTTPError, ValueError):
        # sem repassar o erro original: a URL dele contém a chave
        raise HTTPException(502, "Não foi possível consultar os preços agora.")


def banco(request):
    """KV "CACHE" da Cloudflare. No PC não existe e devolve None."""
    return getattr(request.scope.get("env"), "CACHE", None)


async def do_cache(kv, chave):
    if kv is None:
        quando, resposta = cache.get(chave, (0, None))
        return resposta if time.time() - quando < VALIDADE else None
    try:
        texto = await kv.get(chave)
        return json.loads(str(texto)) if texto else None
    except Exception as erro:  # falha no cache não pode derrubar a busca
        print("KV: falha ao ler:", type(erro).__name__)
        return None


async def guardar(kv, chave, resposta):
    if kv is None:
        cache[chave] = (time.time(), resposta)
        return
    try:
        # o próprio KV apaga a chave quando a validade acaba
        await kv.put(chave, json.dumps(resposta), expirationTtl=VALIDADE)
    except Exception as erro:
        print("KV: falha ao gravar:", type(erro).__name__)


def ip_de(request, kv):
    # o cabeçalho só é confiável quando quem o escreve é a Cloudflare
    if kv is not None and (ip := request.headers.get("cf-connecting-ip")):
        return ip
    return request.client.host if request.client else "desconhecido"


async def ler_uso(kv, chave):
    if kv is None:
        return usos.get(chave, 0)
    try:
        texto = await kv.get(chave)
        return int(str(texto)) if texto else 0
    except Exception as erro:  # sem contador não dá para proteger a cota
        print("KV: falha ao ler o uso:", type(erro).__name__)
        raise HTTPException(503, "Pesquisas novas indisponíveis agora. Tente mais tarde.")


async def gravar_uso(kv, chave, total, validade):
    if kv is None:
        usos[chave] = total
        return
    try:
        await kv.put(chave, str(total), expirationTtl=validade)
    except Exception as erro:
        print("KV: falha ao gravar o uso:", type(erro).__name__)


async def contar_uso(kv, ip):
    """Soma 1 no dia do visitante e no mês do site. Devolve o necessário para desfazer."""
    hoje = datetime.now(BRASILIA).date()
    visitante = hashlib.sha256(f"{hoje}:{ip}".encode()).hexdigest()[:20]  # não guarda o IP
    contadores = [
        (f"u:{hoje}:{visitante}", LIMITE_DIARIO, 2 * 86400,
         "Limite de pesquisas novas de hoje atingido. Volte amanhã."),
        (f"m:{hoje:%Y-%m}", LIMITE_MENSAL, 40 * 86400,
         "Limite de pesquisas do mês atingido. Buscas recentes continuam disponíveis."),
    ]
    totais = []
    for chave, limite, validade, aviso in contadores:
        total = await ler_uso(kv, chave)
        if total >= limite:
            raise HTTPException(429, aviso)
        totais.append((chave, total + 1, validade))
    for chave, total, validade in totais:
        await gravar_uso(kv, chave, total, validade)
    return totais


async def desfazer_uso(kv, totais):
    for chave, total, validade in totais:
        await gravar_uso(kv, chave, total - 1, validade)


@app.get("/pesquisa")
async def pesquisa(request: Request, q: str = Query(min_length=3, max_length=80)):
    termo = " ".join(q.lower().split())
    kv, chave = banco(request), f"p:{termo}"
    if (pronto := await do_cache(kv, chave)) is not None:
        return pronto
    uso = await contar_uso(kv, ip_de(request, kv))
    try:
        dados = await consultar({"engine": "google_shopping", "q": termo, "gl": "br",
                                 "hl": "pt-br", "google_domain": "google.com.br"},
                                request.scope.get("env"))
    except HTTPException:
        await desfazer_uso(kv, uso)  # consulta que falhou não conta
        raise
    itens = []
    for item in dados.get("shopping_results", []):
        if not serve(item.get("title"), termo):
            continue
        itens.append({"titulo": item.get("title"),
                      "loja": item.get("source"), "preco": item.get("extracted_price"),
                      "imagem": item.get("thumbnail"),
                      "link": item.get("product_link"),
                      "usado": bool(item.get("second_hand_condition")),
                      "importado": de_fora(item.get("source"))})
    if itens:
        await guardar(kv, chave, itens)
    return itens


# por último, para não encobrir as rotas acima
PAGINA = Path(__file__).parent.parent / "public"
if PAGINA.is_dir():
    app.mount("/", StaticFiles(directory=PAGINA, html=True))
