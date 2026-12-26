"""Transforma as lojas da SerpApi no formato que o site vai usar."""
import re


def _valor(texto):
    """'R$ 1.899,99' -> 1899.99; None se não houver número."""
    achado = re.search(r"\d[\d.]*(,\d{2})?", texto or "")
    if not achado:
        return None
    return float(achado.group().replace(".", "").replace(",", "."))


def normalizar(lojas):
    """Ofertas ordenadas pelo total. No Brasil, 'price' veio como parcela."""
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
