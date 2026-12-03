"""Consulta, cadastro e edição de entregas."""

from operator import attrgetter

import pandas as pd
import streamlit as st

from algoritmos.ordenacao import ALGORITMOS
from armazenamento import Entrega, PRAZO_MAXIMO_HORAS, PRIORIDADES, TIPOS_CARGA, salvar_entrega


def renderizar(registros: list[Entrega], localidades: list[str]) -> None:
    consulta, editor = st.columns([1.8, 1], gap="large")
    confirmacao = st.session_state.pop("entrega_salva", None)
    if confirmacao:
        editor.success(f"Entrega {confirmacao} salva.")

    with consulta:
        st.subheader("Pedidos cadastrados")
        st.caption("[Base histórica Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) e alterações locais.")
        busca = st.text_input("Buscar por código ou localidade", placeholder="Ex. ENT001 ou Campinas")
        filtro, ordem = st.columns(2)
        prioridade = filtro.selectbox("Prioridade", ("Todas", *PRIORIDADES), key="filtro_prioridade")
        metodo = ordem.selectbox("Ordenar por prazo", ("Ordem de cadastro", *ALGORITMOS))
        busca = busca.casefold().strip()
        filtradas = [
            registro for registro in registros
            if (prioridade == "Todas" or registro.prioridade == prioridade)
            and busca in f"{registro.id} {registro.origem} {registro.destino}".casefold()
        ]
        if metodo in ALGORITMOS:
            ALGORITMOS[metodo](filtradas, attrgetter("prazo_horas"))

        if filtradas:
            st.caption(f"{len(filtradas)} de {len(registros)} entregas · consultas e cadastros locais")
            st.dataframe(
                pd.DataFrame(
                    (
                        (r.id, r.origem, r.destino, r.prazo_horas, r.prioridade, r.peso_kg, r.tipo_carga)
                        for r in filtradas
                    ),
                    columns=["Código", "Origem", "Destino", "Prazo (h)", "Prioridade", "Peso (kg)", "Carga"],
                ),
                hide_index=True,
                width="stretch",
                height=410,
                column_config={
                    "Prazo (h)": st.column_config.NumberColumn(format="%d"),
                    "Peso (kg)": st.column_config.NumberColumn(format="%.3f"),
                },
            )
        else:
            st.info("Nenhuma entrega corresponde aos filtros. Ajuste a busca ou selecione outra prioridade.")

    with editor:
        if len(localidades) < 2:
            st.info("Cadastre pelo menos duas localidades na rede para registrar novas entregas.")
            return

        por_id = {registro.id: registro for registro in registros}
        codigo = st.selectbox(
            "Entrega para editar", ("Nova entrega", *por_id), key="entrega_selecionada"
        )
        atual = por_id.get(codigo)
        st.subheader("Editar entrega" if atual else "Cadastrar entrega")

        def indice(opcoes, valor_padrao, campo):
            valor = getattr(atual, campo, valor_padrao)
            return opcoes.index(valor) if valor in opcoes else 0

        categorias = TIPOS_CARGA
        if atual is not None and atual.tipo_carga not in categorias:
            categorias = (*categorias, atual.tipo_carga)
        with st.form(f"editar_{codigo}"):
            origem = st.selectbox("Origem", localidades, index=indice(localidades, localidades[0], "origem"))
            destino = st.selectbox("Destino", localidades, index=indice(localidades, localidades[-1], "destino"))
            peso_col, prazo_col = st.columns(2)
            peso = peso_col.number_input(
                "Peso (kg)", min_value=0.001, max_value=200.0, value=getattr(atual, "peso_kg", 5.0), step=0.001, format="%.3f"
            )
            prazo = prazo_col.number_input(
                "Prazo (h)", min_value=1, max_value=PRAZO_MAXIMO_HORAS, value=getattr(atual, "prazo_horas", 24)
            )
            carga = st.selectbox("Categoria do produto", categorias, index=indice(categorias, categorias[0], "tipo_carga"))
            prioridade = st.selectbox(
                "Prioridade registrada", PRIORIDADES, index=indice(PRIORIDADES, PRIORIDADES[0], "prioridade")
            )
            gravar = st.form_submit_button("Salvar entrega", type="primary", width="stretch")

        if gravar:
            try:
                salva = salvar_entrega(Entrega(
                    atual.id if atual else "", origem, destino, peso, prazo, carga, prioridade
                ))
            except ValueError as erro:
                st.error(str(erro))
            except OSError:
                st.error("Não foi possível gravar a entrega. Verifique o acesso à pasta de dados e tente novamente.")
            else:
                st.session_state["entrega_salva"] = salva.id
                st.rerun()
