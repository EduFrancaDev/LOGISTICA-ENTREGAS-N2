"""Simulação e validação do classificador de prioridade."""

import streamlit as st

from algoritmos.id3 import classificar, representar_arvore, separar_treino_teste, treinar_id3
from armazenamento import Entrega, PRAZO_MAXIMO_HORAS, TIPOS_CARGA


def renderizar(entregas: list[Entrega]) -> None:
    if not entregas:
        st.info("Cadastre entregas com prioridade registrada para treinar a árvore.")
        return

    registros = [({"Código": entrega.id, **entrega.atributos_classificacao()}, entrega.prioridade) for entrega in entregas]
    treino, teste = separar_treino_teste(registros)
    arvore = treinar_id3(treino, ("Prazo", "Carga", "Peso"))
    validacao = [
        {**dados, "Registrada": classe, "Prevista": classificar(arvore, dados).classe}
        for dados, classe in teste
    ]
    acertos = sum(linha["Registrada"] == linha["Prevista"] for linha in validacao)
    atrasos = [linha for linha in validacao if linha["Registrada"] == "Alta"]
    atrasos_detectados = sum(linha["Prevista"] == "Alta" for linha in atrasos)

    simulacao, diagnostico = st.columns([1, 1.45], gap="large")
    with simulacao:
        st.subheader("Simular uma entrega")
        st.caption("Alta sinaliza risco de atraso. Normal indica ausência desse alerta no modelo.")
        with st.form("classificar_entrega"):
            prazo = st.number_input("Prazo (h)", min_value=1, max_value=PRAZO_MAXIMO_HORAS, value=192)
            peso = st.number_input("Peso (kg)", min_value=0.001, max_value=200.0, value=0.425, step=0.001, format="%.3f")
            carga = st.selectbox("Categoria do produto", TIPOS_CARGA, index=TIPOS_CARGA.index("Perfumaria"))
            enviar = st.form_submit_button("Prever prioridade", type="primary", width="stretch")

        if enviar:
            st.session_state["entrada_id3"] = Entrega("", "", "", peso, prazo, carga, "")
        if entrada := st.session_state.get("entrada_id3"):
            previsao = classificar(arvore, entrada.atributos_classificacao())
            st.metric("Prioridade prevista", previsao.classe)
            st.caption(f"Simulação · {entrada.prazo_horas} h · {entrada.peso_kg:g} kg · {entrada.tipo_carga}")
            if previsao.regras:
                regra = " → ".join(f"{atributo}: {valor}" for atributo, valor in previsao.regras)
                st.write(regra)
            if previsao.usou_classe_majoritaria:
                st.caption("Como essa categoria é inédita nesse ramo, a árvore usou a classe majoritária.")

    with diagnostico:
        st.subheader("Treino e validação")
        coluna_treino, coluna_teste, coluna_acuracia = st.columns(3)
        coluna_treino.metric("Treino", len(treino))
        coluna_teste.metric("Teste", len(teste))
        coluna_acuracia.metric("Acurácia no teste", f"{acertos / len(teste):.1%}" if teste else "—")
        st.caption("Base histórica Olist. Alta representa entrega após a data prometida. Divisão estratificada com semente 42.")
        if atrasos:
            st.caption(f"Atrasos identificados no teste: {atrasos_detectados} de {len(atrasos)}.")

        st.markdown("**Entropia e ganho de informação na raiz**")
        st.write(f"Entropia do treino: **{arvore.entropia:.4f} bits**")
        if arvore.atributo:
            st.write(f"Primeiro atributo escolhido: **{arvore.atributo}**")
        if arvore.ganhos:
            st.dataframe(
                [{"Atributo": atributo, "Ganho (bits)": ganho} for atributo, ganho in arvore.ganhos.items()],
                column_config={"Ganho (bits)": st.column_config.NumberColumn(format="%.4f")},
                hide_index=True,
                width="stretch",
            )

        with st.expander("Ver árvore de decisão"):
            st.code(representar_arvore(arvore), language=None, wrap_lines=True)
        with st.expander("Ver testes com registros separados"):
            if validacao:
                st.dataframe(validacao, hide_index=True, width="stretch")
            else:
                st.info("A base ainda é pequena para reservar registros de teste por classe.")
