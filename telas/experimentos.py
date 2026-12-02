"""Gráfico e dados dos experimentos reproduzíveis de ordenação."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from experimentos.comparar_ordenacoes import CENARIOS, RESULTADOS

CORES = {"Heap Sort": "#075f53", "Quick Sort": "#9b451d", "Merge Sort": "#3d59a2"}
METRICAS = {
    "Tempo (ms)": "tempo_ms",
    "Comparações": "comparacoes",
    "Movimentações": "movimentacoes",
}


def renderizar() -> None:
    st.subheader("Desempenho das ordenações")
    if not RESULTADOS.exists():
        st.info("Gere as medições com python -m experimentos.comparar_ordenacoes.")
        return

    dados = pd.read_csv(RESULTADOS)
    filtros, grafico = st.columns([0.75, 2.25], gap="large")
    with filtros:
        cenarios = [cenario for cenario in CENARIOS if cenario in dados["cenario"].values]
        cenario = st.selectbox("Ordem de entrada", cenarios)
        rotulo = st.selectbox("Métrica", tuple(METRICAS))
        metrica = METRICAS[rotulo]
        st.caption(
            "Mesmas chaves de prazo para os três algoritmos. "
            "O tempo mostra a mediana das repetições com contadores ativos."
        )
        st.markdown("**Hipótese do experimento**")
        st.write("Com o último elemento como pivô, o Quick Sort fará mais comparações em entradas já ordenadas.")

    selecionados = dados[dados["cenario"] == cenario]
    tamanhos = list(dict.fromkeys(selecionados["registros"]))
    with grafico:
        figura = go.Figure()
        for algoritmo, grupo in selecionados.groupby("algoritmo", sort=False):
            figura.add_trace(go.Scatter(
                x=grupo["registros"],
                y=grupo[metrica],
                name=algoritmo,
                mode="lines+markers",
                line=dict(color=CORES[algoritmo], width=2.5),
                marker=dict(size=8),
                hovertemplate=f"%{{x}} registros<br>{rotulo}: %{{y:,.4g}}<extra>%{{fullData.name}}</extra>",
            ))
        figura.update_layout(
            height=330,
            margin=dict(l=12, r=15, t=18, b=25),
            xaxis_title="Quantidade de registros",
            yaxis_title=rotulo,
            xaxis=dict(
                type="log", tickmode="array", tickvals=tamanhos,
                ticktext=[f"{n:,}".replace(",", ".") for n in tamanhos], gridcolor="#dce5dc",
            ),
            yaxis=dict(type="log" if metrica == "tempo_ms" else "linear", gridcolor="#dce5dc"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            font=dict(color="#263c34"),
            paper_bgcolor="#f7f8f5",
            plot_bgcolor="#f7f8f5",
        )
        st.plotly_chart(figura, width="stretch", key="grafico_experimentos", config={"displayModeBar": False})
        eixos_log = "O volume e o tempo usam" if metrica == "tempo_ms" else "O volume usa"
        st.caption(f"{eixos_log} escala logarítmica.")

    st.subheader("Medições por volume")
    tabela = selecionados[["registros", "algoritmo", *METRICAS.values(), "repeticoes"]].rename(columns={
        "registros": "Registros",
        "algoritmo": "Algoritmo",
        "tempo_ms": "Tempo (ms)",
        "comparacoes": "Comparações",
        "movimentacoes": "Movimentações",
        "repeticoes": "Repetições",
    })
    st.dataframe(
        tabela, hide_index=True, width="stretch",
        column_config={"Tempo (ms)": st.column_config.NumberColumn(format="%.4f")},
    )

    with st.expander("Ver memória auxiliar medida"):
        memoria = dados.loc[dados["memoria_kib"].notna(), ["algoritmo", "registros", "memoria_kib"]]
        st.caption("Pico de alocações Python em execução separada, no maior cenário aleatório. A lista de entrada fica fora da medição.")
        st.dataframe(
            memoria.rename(columns={"algoritmo": "Algoritmo", "registros": "Registros", "memoria_kib": "Pico (KiB)"}),
            hide_index=True, width="stretch",
        )
    st.download_button(
        "Baixar medições (CSV)",
        data=RESULTADOS.read_bytes(),
        file_name="resultados-ordenacao.csv",
        mime="text/csv",
        on_click="ignore",
    )
