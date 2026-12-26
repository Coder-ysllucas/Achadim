import re


def _valor(texto):
    achado = re.search(r"\d[\d.]*(,\d{2})?", texto or "")
    if not achado:
        return None
    return float(achado.group().replace(".", "").replace(",", "."))


def normalizar(lojas):
    ofertas = []
    for loja in lojas:
        total = loja.get("extracted_total") or _valor(loja.get("total"))
        if not total or not loja.get("link"):
            continue
        ofertas.append({
            "loja": loja.get("name", "?"),
            "total": total,
            "frete": loja.get("shipping") or "calcular na loja",
            "link": loja["link"],
        })
    return sorted(ofertas, key=lambda o: o["total"])
