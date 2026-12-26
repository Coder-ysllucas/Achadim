# 🛒 Achadim

Comparador de preços: você digita um produto (ex.: “placa de vídeo RTX 3050”) e vê ofertas de várias lojas brasileiras em um só lugar.

**Acesse:** https://achadim.lz21salles.workers.dev/

<img width="1900" height="905" alt="tela" src="https://github.com/user-attachments/assets/565d8945-f307-40bf-890a-2155b5ebdda1" />

## Funcionalidades

- Busca de produtos com preços do Google Shopping Brasil
- Filtro por loja, ordenação e filtros de produtos usados e compras de fora
- Favoritos
- Botão “Ver na loja”, que abre a página do produto no Google Shopping
- Filtro de resultados para separar o produto buscado de notebooks e PCs montados

## Tecnologias

- **Back-end:** Python, FastAPI e httpx2
- **Front-end:** HTML, CSS e JavaScript puro
- **Hospedagem:** Cloudflare Workers (Python) e Workers KV
- **Dados:** SerpApi (Google Shopping)

## Como funciona

O plano grátis da SerpApi tem 250 buscas por mês, então o projeto protege essa cota:

- cada resultado fica em cache por 24 horas;
- cada visitante pode fazer 5 pesquisas novas por dia (as que vêm do cache não contam);
- o site faz no máximo 230 pesquisas novas por mês;
- o IP do visitante não é guardado, apenas um código (hash) gerado a partir dele e da data;
- a chave da API fica como segredo no servidor, fora do código.

## Desafios

- **HTTPS no Worker:** o `httpx` falhava com `SSL is not supported in Pyodide`. A solução foi trocar para o `httpx2`, compatível com o ambiente da Cloudflare.
- **Cota limitada:** resolvida com cache no KV e limites de uso.

## Rodando no seu computador

Pré-requisitos: [uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org/) e uma chave da [SerpApi](https://serpapi.com/).

1. Clone o repositório e entre na pasta.
2. Crie um arquivo `.env` na raiz:

   ```
   SERPAPI_API_KEY=sua_chave
   ```

3. Instale as dependências e rode:

   ```bash
   uv sync
   uv run pywrangler dev
   ```

4. Abra `http://localhost:8787`.

Para rodar sem o ambiente da Cloudflare:

```bash
uv run uvicorn app:app --app-dir src --reload
```

Nesse caso, o endereço é `http://127.0.0.1:8000`, e o cache e os limites ficam só na memória.

## Publicação

Para publicar na sua própria conta, crie um namespace KV, coloque o `id` dele no `wrangler.jsonc` e rode:

```bash
npx wrangler kv namespace create CACHE
uv run pywrangler deploy
npx wrangler secret put SERPAPI_API_KEY
```

## Estrutura

```
├── docs/            # captura de tela
├── public/          # página e imagens
├── src/
│   ├── app.py       # API, cache e limites
│   ├── filtro.py    # filtro dos resultados
│   └── worker.py    # entrada da Cloudflare
├── pyproject.toml
└── wrangler.jsonc
```

## Limitações

- O frete não é exibido; confira na loja.
- As lojas que aparecem dependem do retorno do Google Shopping.
- Os preços dos destaques da tela inicial são apenas exemplos.
- Os limites de uso são aproximados quando há muitos acessos ao mesmo tempo.

## Autor

Lucas Amaral Sales, estudante de Análise e Desenvolvimento de Sistemas.
