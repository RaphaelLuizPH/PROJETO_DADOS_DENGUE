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


# O perfil deve mostrar qual é o mais predominante em
# Sexo, Raça, Idade e Escolaridade nos casos de Dengue
def __perfil_dengue__(df: DataFrame):
    st.title("Perfil dos Pacientes com Dengue")

    # Limpeza dos dados, tirando os que estão nulos
    dfc = df.dropna(
        subset=['NU_IDADE_N', 'CS_SEXO', 'CS_RACA', 'CS_ESCOL_N']
    ).copy()

    # Limpeza dos dados, limpando os dados que foram preenchidos com 9: Ignorado
    dfc = dfc[dfc['CS_RACA'] != 9]

    # Limpeza dos dados para 10:Não se aplica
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

    dfc['IDADE_ANOS'] = dfc['NU_IDADE_N'].apply(converter_idade)

    # Limpeza dos dados onde são menores que 0 e maiores que 120
    dfc = dfc[
        (dfc['IDADE_ANOS'] >= 0) &
        (dfc['IDADE_ANOS'] <= 120)
        ]

    dfc['FAIXA_ETARIA'] = pd.cut(
        dfc['NU_IDADE_N'],
        bins=[0, 10, 20, 30, 40, 50, 60, 70, 80, 120],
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

    st.write("Linhas após limpeza:", len(dfc))

    st.write("CS_SEXO")
    st.write(dfc["CS_SEXO"].value_counts())

    st.write("CS_RACA")
    st.write(dfc["CS_RACA"].value_counts())

    st.write("CS_ESCOL_N")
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
            f'FaixaEtária: {faixa_nome}',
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
        title='Perfil Predominante dos Pacientes com Dengue'
    )

    fig.update_traces(textposition='outside')

    st.plotly_chart(fig, use_container_width=True)
    