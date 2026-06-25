import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pandas import DataFrame
import plotly.express as px

import helpers


def render(df: DataFrame):
    st.title("Pacientes com Dengue")
    st.divider()

    __perfil_dengue__(df.copy())

    __sintomas_frequentes__(df.copy())

    __comparativo_h_e_m__(df.copy())


def __perfil_dengue__(df: DataFrame):
    st.title("Perfil dos Pacientes com Dengue")

    dfc = df.dropna(
        subset=['NU_IDADE_N', 'CS_SEXO', 'CS_RACA', 'CS_ESCOL_N']
    ).copy()

    dfc = dfc[dfc['CS_RACA'] != 9]

    dfc = dfc[dfc['CS_ESCOL_N'] != 10]

    def converter_idade(valor):

        valor = str(int(valor)).zfill(4)

        tipo = valor[0]
        idade = int(valor[1:])

        if tipo == '4':
            return idade

        elif tipo == '3':
            return idade / 12

        elif tipo == '2':
            return idade / 365

        elif tipo == '1':
            return idade / (24 * 365)

        return None

    dfc = helpers.idade_real(dfc)

    dfc = dfc[
        (dfc['IDADE_REAL'] >= 0) &
        (dfc['IDADE_REAL'] <= 120)
        ]

    dfc['FAIXA_ETARIA'] = pd.cut(
        dfc['IDADE_REAL'],
        bins=[0, 10, 20, 30, 40, 50, 60, 70, 80, 121],
        labels=[
            '0-9',
            '10-19',
            '20-29',
            '30-39',
            '40-49',
            '50-59',
            '60-69',
            '70-79',
            '80+',
        ],
        right=False
    )

    sexo = dfc['CS_SEXO'].replace({
        'M': 'Masculino',
        'F': 'Feminino'
    })

    DEBUG = False

    if DEBUG:
        st.write("Linhas após limpeza:", len(dfc))
        st.write(dfc["CS_SEXO"].value_counts())
        st.write(dfc["CS_RACA"].value_counts())
        st.write(dfc["CS_ESCOL_N"].value_counts())

    sexo_qtd = sexo.value_counts().max()
    sexo_nome = sexo.value_counts().idxmax()

    raca = dfc['CS_RACA'].replace({
        1: 'Branca',
        2: 'Preta',
        3: 'Amarela',
        4: 'Parda',
        5: 'Indígena'
    })

    raca_qtd = raca.value_counts().max()
    raca_nome = raca.value_counts().idxmax()

    escolaridade = dfc['CS_ESCOL_N'].replace({
        0: 'Analfabeto',
        1: '1ª a 4ª série incompleta do EF',
        2: '4ª série completa do EF',
        3: '5ª a 8ª série incompleta do EF',
        4: 'Ensino Fundamental Completo',
        5: 'Ensino Médio Incompleto',
        6: 'Ensino Médio Completo',
        7: 'Educação Superior Incompleta',
        8: 'Educação Superior Completa',
    })
    esc_qtd = escolaridade.value_counts().max()
    esc_nome = escolaridade.value_counts().idxmax()

    faixa_nome = dfc['FAIXA_ETARIA'].value_counts().idxmax()
    faixa_qtd = dfc['FAIXA_ETARIA'].value_counts().max()

    resumo = pd.DataFrame({
        'Característica': [
            f'Sexo: {sexo_nome}',
            f'Faixa Etária: {faixa_nome}',
            f'Raça/Cor: {raca_nome}',
            f'Escolaridade: {esc_nome}'
        ],
        'Quantidade': [
            sexo_qtd,
            faixa_qtd,
            raca_qtd,
            esc_qtd
        ]
    })

    fig = px.bar(
        resumo,
        x='Característica',
        y='Quantidade',
        text='Quantidade',
        title='Perfil Predominante dos Pacientes com Dengue',
        color='Característica'
    )

    fig.update_traces(
        textposition='outside'
    )

    fig.update_layout(
        template='plotly_white',
        showlegend=False,
        xaxis_title='Características dos pacientes',
        yaxis_title='Quantidade de registros',
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(color='black'),
        margin=dict(l=80, r=40, t=80, b=100)
    )

    fig.update_xaxes(
        title_text='Características dos pacientes',
        showline=True,
        linewidth=2,
        linecolor='black',
        mirror=True,
        ticks='outside',
        tickcolor='black',
        tickfont=dict(color='black'),
        title_font=dict(color='black'),
        showticklabels=True,
        tickangle=-20
    )

    fig.update_yaxes(
        title_text='Quantidade de registros',
        showline=True,
        linewidth=2,
        linecolor='black',
        mirror=True,
        ticks='outside',
        tickcolor='black',
        tickfont=dict(color='black'),
        title_font=dict(color='black'),
        showticklabels=True,
        showgrid=True,
        gridcolor='lightgray',
        rangemode='tozero'
    )

    st.plotly_chart(fig, use_container_width=True)


def __sintomas_frequentes__(df: DataFrame):
    st.title("Sintomas frequentes de Dengue")

    sintomas = [
        "FEBRE",
        "DOR_CORPO",
        "CEFALEIA",
        "NAUSEA",
        "VOMITO",
    ]

    colunas = [c for c in sintomas if c in df.columns]

    dfc = df[colunas].copy()

    for col in colunas:
        dfc[col] = dfc[col].replace({2: 0, 9: 0}).fillna(0)
        dfc[col] = dfc[col].apply(lambda x: 1 if x == 1 else 0)

    contagem = dfc.sum().sort_values(ascending=False)

    maior_sintoma = contagem.idxmax()
    maior_valor = contagem.max()
    total = contagem.sum()
    percentual = (maior_valor / total) * 100

    st.subheader("Ranking de sintomas")

    contagem = contagem.sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(8, 5))

    fig.patch.set_alpha(0)
    ax.set_facecolor("none")

    cores=["#095AC3", "#BAC005", "#DB650A", "#EF0808", "#ACB12A"]

    barras = ax.barh(
        contagem.index,
        contagem.values,
        color=cores
    )

    ax.set_title(
        "Sintomas mais frequentes em pacientes com dengue",
        fontsize=14,
        fontweight="bold",
        color="white"
    )

    ax.set_xlabel("Quantidade de registros", color="black")
    ax.set_ylabel("Sintomas", color="black")

    ax.tick_params(axis="x", colors="black")
    ax.tick_params(axis="y", colors="black")

    for barra in barras:
        largura = barra.get_width()
        ax.text(
            largura,
            barra.get_y() + barra.get_height() / 2,
            f" {int(largura)}",
            va="center",
            color="black",
            fontweight="bold"
        )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    st.pyplot(fig)


def __comparativo_h_e_m__(df: DataFrame):
    st.title("Comparativo entre Homens e Mulheres")

    dfc = df.copy()

    casos = dfc["CS_SEXO"].value_counts()

    sexo_casos = casos.idxmax()
    qtd_casos = casos.max()

    sintomas = [
        "FEBRE",
        "DOR_CORPO",
        "CEFALEIA",
        "NAUSEA",
        "VOMITO"
    ]

    sintomas_validos = [s for s in sintomas if s in dfc.columns]

    total_homens_sintomas = 0
    total_mulheres_sintomas = 0

    for sintoma in sintomas_validos:
        total_homens_sintomas += len(
            dfc[
                (dfc["CS_SEXO"] == "M") &
                (dfc[sintoma] == 1)
                ]
        )

        total_mulheres_sintomas += len(
            dfc[
                (dfc['CS_SEXO'] == "F") &
                (dfc[sintoma] == 1)
                ]
        )

    if total_homens_sintomas > total_mulheres_sintomas:
        sexo_sintomas = "Masculino"
        qtd_sintomas = total_homens_sintomas
    else:
        sexo_sintomas = "Feminino"
        qtd_sintomas = total_mulheres_sintomas

    if "HOSPITALIZ" in dfc.columns:

        hospital = (
            dfc[dfc["HOSPITALIZ"] == 1].groupby("CS_SEXO")
            .size()
        )

        sexo_hospital = (
            "Masculino"
            if hospital.idxmax() == "M"
            else "Feminino"
        )

        qtd_hospital = hospital.max()

    else:
        sexo_hospital = "N/A"
        qtd_hospital = 0

    if "EVOLUCAO" in dfc.columns:

        evol = (
            dfc[dfc["EVOLUCAO"].notna()].groupby("CS_SEXO").size()
        )

        qtd_evol_h = evol.get("M", 0)
        qtd_evol_f = evol.get("F", 0)

    else:
        qtd_evol_h = 0
        qtd_evol_f = 0

    qtd_casos_h = casos.get("M", 0)
    qtd_casos_f = casos.get("F", 0)

    if "HOSPITALIZ" in dfc.columns:

        hospital = (
            dfc[dfc["HOSPITALIZ"] == 1].groupby("CS_SEXO").size()
        )

        qtd_hospital_h = hospital.get("M", 0)
        qtd_hospital_f = hospital.get("F", 0)

    else:
        qtd_hospital_h = 0
        qtd_hospital_f = 0

    comparativo = pd.DataFrame({
        "Categoria": [
            "Casos", "Casos",
            "Sintomas", "Sintomas",
            "Hospitalizações", "Hospitalizações",
            "Evolução", "Evolução"
        ],
        "Sexo": [
            "Masculino", "Feminino",
            "Masculino", "Feminino",
            "Masculino", "Feminino",
            "Masculino", "Feminino"
        ],
        "Quantidade": [
            qtd_casos_h,
            qtd_casos_f,
            total_homens_sintomas,
            total_mulheres_sintomas,
            qtd_hospital_h,
            qtd_hospital_f,
            qtd_evol_h,
            qtd_evol_f
        ]
    })

    fig = px.bar(
        comparativo,
        x="Categoria",
        y="Quantidade",
        color="Sexo",
        barmode="group",
        text="Quantidade",
        title="Comparativo entre Homens e Mulheres",
        color_discrete_map={
        "Masculino": "#2E86C1",
        "Feminino": "#E91E63"
    }
    )

    fig.update_traces(textposition="outside")

    fig.update_layout(
        xaxis_title="Categoria",
        yaxis_title="Quantidade de registros",
        legend_title="Sexo",
        template="plotly_white",
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(color="black")
    )

    fig.update_xaxes(
        showline=True,
        linewidth=2,
        linecolor="black",
        mirror=False,
        ticks="outside",
        tickcolor="black"
    )

    fig.update_yaxes(
        showline=True,
        linewidth=2,
        linecolor="black",
        mirror=False,
        ticks="outside",
        tickcolor="black"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Conclusão")

    for categoria in comparativo["Categoria"].unique():
        dados = comparativo[
            comparativo["Categoria"] == categoria
            ]

        vencedor = dados.loc[
            dados["Quantidade"].idxmax()
        ]

        st.markdown(
            f"- **{categoria}**: predominância do sexo "
            f"**{vencedor['Sexo']}** ({vencedor['Quantidade']:,} registros)"
        )
