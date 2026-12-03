"""Extrai pedidos reais da Olist para as localidades do grafo do projeto."""

import argparse
from collections import Counter
from csv import DictReader
from datetime import datetime
from io import TextIOWrapper
from pathlib import Path
from re import sub
from unicodedata import normalize
from zipfile import ZipFile

from armazenamento import DIRETORIO_DADOS, PRAZO_MAXIMO_HORAS, Entrega, _gravar_entregas, carregar_trechos

CATEGORIAS = {
    "bebes": "Bebês",
    "utilidades_domesticas": "Utilidades domésticas",
    "esporte_lazer": "Esporte e lazer",
    "moveis_decoracao": "Móveis e decoração",
    "perfumaria": "Perfumaria",
    "beleza_saude": "Beleza e saúde",
}


def normalizar_cidade(nome: str) -> str:
    ascii_nome = normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return sub(r"[^a-z0-9]", "", ascii_nome)


def linhas(zip_olist: ZipFile, tabela: str):
    with zip_olist.open(f"olist_{tabela}_dataset.csv") as arquivo:
        yield from DictReader(TextIOWrapper(arquivo, encoding="utf-8", newline=""))


def importar(arquivo: Path) -> list[Entrega]:
    localidades = {normalizar_cidade(cidade): cidade for trecho in carregar_trechos()
                   for cidade in (trecho.origem, trecho.destino)}
    entregas = []
    with ZipFile(arquivo) as fonte:
        clientes = {r["customer_id"]: localidades.get(normalizar_cidade(r["customer_city"]))
                    for r in linhas(fonte, "customers") if r["customer_state"] == "SP"}
        vendedores = {r["seller_id"]: localidades.get(normalizar_cidade(r["seller_city"]))
                      for r in linhas(fonte, "sellers") if r["seller_state"] == "SP"}
        produtos = {r["product_id"]: r for r in linhas(fonte, "products")}
        itens = {}
        contagem = Counter()
        for item in linhas(fonte, "order_items"):
            pedido_id = item["order_id"]
            contagem[pedido_id] += 1
            itens[pedido_id] = item

        for pedido in linhas(fonte, "orders"):
            pedido_id = pedido["order_id"]
            if pedido["order_status"] != "delivered" or contagem[pedido_id] != 1:
                continue
            item = itens[pedido_id]
            origem = vendedores.get(item["seller_id"])
            destino = clientes.get(pedido["customer_id"])
            if not origem or not destino or origem == destino:
                continue

            produto = produtos.get(item["product_id"])
            if not produto or not produto["product_category_name"] or not produto["product_weight_g"]:
                continue
            try:
                peso = float(produto["product_weight_g"]) / 1000
                compra = datetime.fromisoformat(pedido["order_purchase_timestamp"]).date()
                real = datetime.fromisoformat(pedido["order_delivered_customer_date"]).date()
                prevista = datetime.fromisoformat(pedido["order_estimated_delivery_date"]).date()
            except ValueError:
                continue

            prazo = (prevista - compra).days * 24
            if real < compra or not (0 < peso <= 200) or not (1 <= prazo <= PRAZO_MAXIMO_HORAS):
                continue
            categoria = CATEGORIAS.get(produto["product_category_name"], "Outras categorias")
            prioridade = "Alta" if real > prevista else "Normal"
            entregas.append(Entrega(
                f"ENT{len(entregas) + 1:03d}", origem, destino, peso, prazo, categoria, prioridade
            ))
    return entregas


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("zip_olist", type=Path)
    cli.add_argument("--saida", type=Path, default=DIRETORIO_DADOS / "entregas.csv")
    cli.add_argument("--substituir", action="store_true", help="Permite substituir o CSV de saída.")
    args = cli.parse_args()
    if args.saida.exists() and not args.substituir:
        cli.error("O arquivo de destino já existe. Use --substituir se desejar sobrescrevê-lo.")
    recorte = importar(args.zip_olist)
    if len(recorte) < 50:
        cli.error("O recorte tem menos de 50 registros. Confira a versão da base e as localidades.")
    _gravar_entregas(recorte, destino=args.saida)
    print(f"{len(recorte)} entregas em {args.saida}")
