"""Ponto de entrada do Laboratório de Entregas."""

import streamlit as st

from armazenamento import carregar_entregas, carregar_trechos
from telas import classificacao, entregas, experimentos, rotas

st.set_page_config(page_title="Laboratório de Entregas", layout="wide")

st.html("""
<style>
    .stMainBlockContainer { max-width: 82rem; padding-top: 2.75rem; }
    .cabecalho { border-bottom: 1px solid #d5ddd5; padding: 0 0 1.1rem; }
    .cabecalho h1 { font-size: 2.65rem; line-height: 1.1; letter-spacing: -.033em; padding: 0; }
    .cabecalho p { color: #496057; margin: .55rem 0 0; }
    [data-testid="stTabs"] [role="tablist"] { gap: .9rem; overflow-x: auto; }
    [data-testid="stTabs"] [role="tabpanel"] { padding-top: .85rem; }
    [data-testid="stCaptionContainer"] { color: #4e6359; opacity: 1; }
    [data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; }
    ::selection { color: #12403a; background: #c7e8db; }
    @media (max-width: 600px) {
        .stMainBlockContainer { padding-top: 2.5rem; }
        .cabecalho h1 { font-size: 2rem; }
        [data-testid="stTabs"] [role="tablist"] { gap: .5rem; }
    }
</style>
<header class="cabecalho">
    <h1>Laboratório de Entregas</h1>
    <p>Cadastro, classificação de prioridades e análise de rotas e ordenações.</p>
</header>
""")

registros = carregar_entregas()
trechos = carregar_trechos()
localidades = list(dict.fromkeys(local for trecho in trechos for local in (trecho.origem, trecho.destino)))

aba_entregas, aba_classificacao, aba_rotas, aba_experimentos = st.tabs(
    ["Entregas", "Classificação", "Rotas", "Experimentos"]
)
with aba_entregas:
    entregas.renderizar(registros, localidades)
with aba_classificacao:
    classificacao.renderizar(carregar_entregas(historico=True))
with aba_rotas:
    rotas.renderizar(trechos)
with aba_experimentos:
    experimentos.renderizar()
