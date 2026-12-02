"""Demonstra os percursos e seu custo sobre uma rede esquemática."""

from math import cos, pi, sin

import plotly.graph_objects as go
import streamlit as st

from algoritmos.grafos import Trecho, bfs, dfs, dijkstra, montar_grafo

POSICOES = {
    "Campinas": (5.80, 4.90),
    "Sorocaba": (3.25, 0.85),
    "Indaiatuba": (4.75, 3.75),
    "Jundiaí": (7.25, 2.00),
    "Americana": (3.20, 5.65),
    "Itu": (4.90, 1.45),
    "Salto": (3.15, 2.90),
    "Porto Feliz": (1.60, 2.30),
    "Itatiba": (7.50, 4.00),
    "Santa Bárbara d’Oeste": (1.65, 4.70),
}


def desenhar_rede(trechos: list[Trecho], locais: list[str], caminho: list[str]) -> go.Figure:
    posicoes = POSICOES.copy()
    novos = [local for local in locais if local not in posicoes]
    for indice, local in enumerate(novos):
        angulo = 2 * pi * indice / len(novos)
        posicoes[local] = (4.5 + 4 * cos(angulo), 3.2 + 3 * sin(angulo))

    destaques = {
        frozenset((origem, destino))
        for origem, destino in zip(caminho, caminho[1:])
    }
    figura = go.Figure()
    for trecho in trechos:
        x1, y1 = posicoes[trecho.origem]
        x2, y2 = posicoes[trecho.destino]
        ativo = frozenset((trecho.origem, trecho.destino)) in destaques
        figura.add_trace(go.Scatter(
            x=[x1, (x1 + x2) / 2, x2],
            y=[y1, (y1 + y2) / 2, y2],
            mode="lines",
            line=dict(color="#075f53" if ativo else "#a1b5a9", width=4 if ativo else 1.5),
            text=f"{trecho.origem} → {trecho.destino} · {trecho.minutos} min",
            hovertemplate="%{text}<extra></extra>",
            showlegend=False,
        ))

    figura.add_trace(go.Scatter(
        x=[posicoes[local][0] for local in locais],
        y=[posicoes[local][1] for local in locais],
        mode="markers+text",
        text=[local.replace(" d’Oeste", "<br>d’Oeste") for local in locais],
        customdata=locais,
        textposition=["bottom right" if local == "Itu" else "top center" for local in locais],
        textfont=dict(size=11, color="#182923"),
        marker=dict(
            size=11,
            color=["#075f53" if local in caminho else "#f7f8f5" for local in locais],
            line=dict(color="#075f53", width=2),
        ),
        hovertemplate="%{customdata}<extra></extra>",
        showlegend=False,
    ))
    figura.update_layout(
        height=320,
        margin=dict(l=8, r=8, t=10, b=4),
        dragmode=False,
        plot_bgcolor="#ebefea",
        paper_bgcolor="#f7f8f5",
        xaxis=dict(visible=False, fixedrange=True, range=[0, 9]),
        yaxis=dict(visible=False, fixedrange=True, range=[0.1, 6.5]),
    )
    return figura


def renderizar(trechos: list[Trecho]) -> None:
    grafo = montar_grafo(trechos)
    locais = list(grafo)
    if not locais:
        st.info("Adicione trechos à base para explorar a rede.")
        return

    destino_padrao = locais.index("Sorocaba") if "Sorocaba" in grafo else min(1, len(locais) - 1)
    controles, rede = st.columns([1, 1.9], gap="large")
    with controles:
        st.subheader("Calcular rota")
        with st.form("buscar_rota"):
            origem = st.selectbox("Origem", locais, key="rota_origem")
            destino = st.selectbox("Destino", locais, index=destino_padrao, key="rota_destino")
            calcular = st.form_submit_button("Calcular rota", type="primary", width="stretch")
        if calcular or "rota_selecionada" not in st.session_state:
            st.session_state["rota_selecionada"] = origem, destino

        origem, destino = st.session_state["rota_selecionada"]
        if origem not in grafo or destino not in grafo:
            origem, destino = locais[0], locais[destino_padrao]
            st.session_state["rota_selecionada"] = origem, destino
        largura = bfs(grafo, origem)
        profundidade = dfs(grafo, origem)
        menor = dijkstra(grafo, origem, destino)
        if menor.minutos is not None:
            st.metric("Menor tempo · Dijkstra", f"{menor.minutos} min")
            st.write(" → ".join(menor.caminho))
        else:
            st.warning("O destino não é alcançável a partir da origem selecionada.")

    with rede:
        st.subheader("Rede de localidades")
        st.plotly_chart(
            desenhar_rede(trechos, locais, menor.caminho),
            key="grafo_rotas",
            width="stretch",
            config={"displayModeBar": False},
        )
        st.caption("Mapa esquemático com tempos simulados. Passe o cursor sobre um trecho para ver o tempo.")

    st.subheader("Comparar as buscas")
    comparacao = []
    for nome, caminho, resultado in (
        ("BFS", largura.caminho_ate(destino), largura),
        ("DFS", profundidade.caminho_ate(destino), profundidade),
        ("Dijkstra", menor.caminho, menor),
    ):
        comparacao.append({
            "Algoritmo": nome,
            "Caminho até o destino": " → ".join(caminho) or "Inalcançável",
            "Locais visitados": len(resultado.visitados),
            "Arestas examinadas": resultado.arestas_examinadas,
        })
    st.dataframe(comparacao, hide_index=True, width="stretch")
    with st.expander("Ver ordem de visita"):
        for nome, resultado in (("BFS", largura), ("DFS", profundidade), ("Dijkstra", menor)):
            st.markdown(f"**{nome}**")
            st.write(" → ".join(resultado.visitados))
    st.caption(
        "BFS e DFS exploram toda a parte alcançável. Dijkstra para ao atingir o destino. "
        "Cada inspeção na lista de adjacência conta como uma aresta examinada."
    )
