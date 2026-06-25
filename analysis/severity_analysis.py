import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pandas import DataFrame
from datetime import date
import numpy as np
import helpers

def render(df: DataFrame):
    st.title("Dengue Grave e Sinais de Alarme")
    st.divider()

    __tempo_medio_obito__(df.copy())

    __taxa_de_letalidade__(df.copy())

    __idades__(df.copy())

    __hospitalizacoes__(df.copy())

    __tempo_hospitalizacoes__(df.copy())

    __obitos_comorbidades__(df.copy())
    
    __tempo_ate_diagnostico__(df.copy())
    
    __hospitalizacao_pizza__(df.copy())

def __tempo_medio_obito__(df: DataFrame):

    st.title("Óbitos ocasionados pela dengue no Brasil nos ultimos 6 meses")

    dfc = df.dropna(subset=["DT_OBITO", "DT_SIN_PRI"]).copy()

    dfc["DT_OBITO"] = pd.to_datetime(dfc["DT_OBITO"], format="mixed", errors="coerce")
    dfc["DT_SIN_PRI"] = pd.to_datetime(dfc["DT_SIN_PRI"], format="mixed", errors="coerce")

    dfc = dfc.dropna(subset=["DT_OBITO", "DT_SIN_PRI"])

    data_final = dfc["DT_OBITO"].max()
    data_inicial = data_final - pd.DateOffset(months=6)

    dfc = dfc[
        (dfc["DT_OBITO"] >= data_inicial) &
        (dfc["DT_OBITO"] <= data_final)
    ]

    filtered = dfc[["DT_OBITO", "DT_SIN_PRI"]].copy()

    filtered["PRI_SINT_ATE_OBITO"] = filtered["DT_OBITO"] - filtered["DT_SIN_PRI"]
    filtered["DIAS_ATE_OBITO"] = filtered["PRI_SINT_ATE_OBITO"].dt.days

    # Remove valores negativos, caso existam erros nos dados
    filtered = filtered[filtered["DIAS_ATE_OBITO"] >= 0]

    st.subheader(
        "Distribuição dos óbitos por dias após o primeiro sintoma de dengue nos últimos 6 meses"
    )

    count = (
        filtered["DIAS_ATE_OBITO"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    count.columns = ["Dias até o óbito", "Número de óbitos"]

    st.bar_chart(
        count,
        x="Dias até o óbito",
        y="Número de óbitos",
        x_label="Dias entre o primeiro sintoma e o óbito",
        y_label="Número de óbitos"
    )

    avg = filtered["DIAS_ATE_OBITO"].mean()

    st.metric(
        "Tempo médio do primeiro sintoma até o óbito",
        f"{avg:.2f} dias"
    )

def __taxa_de_letalidade__(df : DataFrame):
    infectados = len(df)
    obitos = df[df["DT_OBITO"].notna()]["DT_OBITO"].count()

    letalidade = (obitos / infectados) * 100

    st.metric("Taxa de letalidade", f"{letalidade*100:.2f}%")

def __idades__(df: DataFrame):
    st.title("Quantidade de casos por Idade")

    df = helpers.idade_real(df)

    count = df["IDADE_REAL"].value_counts().sort_index()

    st.bar_chart(count, x_label="Idade dos Pacientes", y_label="Quantidade de casos")

    df = df[df["DT_OBITO"].notna()]

    count_obitos = df["IDADE_REAL"].value_counts().sort_index()

    st.subheader("Quantidade de óbitos por idade")

    st.bar_chart(count_obitos, x_label="Idade", y_label="Quantidade de óbitos")

    total_obitos = len(df)

    st.metric("Total de óbitos", total_obitos)


def __hospitalizacoes__(df: DataFrame):

    st.title("Hospitalizações")

    hospitalizados = df[df["HOSPITALIZ"] == 1]


    total = len(df)

    quant = len(hospitalizados)

    porc = (quant / total) * 100

    st.metric("Porcentagem de hospitalizações confirmadas", f"{porc:.2f}%")

    st.metric("Número total de hospitalizações", f"{quant}")


def __tempo_hospitalizacoes__(df: DataFrame):

    st.title("Tempo de hospitalização")

    dfc = df.dropna(subset=['DT_INTERNA', 'DT_ENCERRA']).copy()

    dfc["DT_INTERNA"] = pd.to_datetime(dfc["DT_INTERNA"], format="mixed")
    dfc["DT_ENCERRA"] = pd.to_datetime(dfc["DT_ENCERRA"], format="mixed")

    filtered = dfc[['DT_INTERNA','DT_ENCERRA']].copy()

    filtered["INT_ATE_ENC"] =  filtered['DT_ENCERRA'] - filtered['DT_INTERNA']
    filtered["DIAS_ATE_ENC"] = filtered["INT_ATE_ENC"].dt.days

    clean = filtered[(filtered["DIAS_ATE_ENC"] >= 0) & (filtered["DIAS_ATE_ENC"] < 120)]

    count = clean["DIAS_ATE_ENC"].value_counts().sort_index()

    st.bar_chart(count, x_label="Dias até encerramento após hospitalização", y_label="Casos")

    media = clean["DIAS_ATE_ENC"].mean()

    st.metric("Média de dias até encerramento", f"{media:.2f}")
    
def __obitos_comorbidades__(df: DataFrame):
    st.write("começou a executar")
    st.title("Óbitos e Comorbidades")

    # Colunas das doenças pré-existentes
    comorbidades = [
        "DIABETES",
        "HEMATOLOG",
        "HEPATOPAT",
        "RENAL",
        "HIPERTENSA",
        "ACIDO_PEPT",
        "AUTO_IMUNE"
    ]

    # Manter apenas colunas necessárias
    cols = ["EVOLUCAO"] + comorbidades

    dfc = df[cols].copy()

    # Converter para numérico
    for col in cols:
        dfc[col] = pd.to_numeric(dfc[col], errors="coerce")

    # Tratar valores ignorados
    dfc = dfc.replace(9, pd.NA)

    # Apenas óbitos
    obitos = dfc[dfc["EVOLUCAO"] == 2]

    total_obitos = len(obitos)

    contagens = {
        "Diabetes": (obitos["DIABETES"] == 1).sum(),
        "Hematológicas": (obitos["HEMATOLOG"] == 1).sum(),
        "Hepatopatias": (obitos["HEPATOPAT"] == 1).sum(),
        "Renal": (obitos["RENAL"] == 1).sum(),
        "Hipertensão": (obitos["HIPERTENSA"] == 1).sum(),
        "Ácido-Péptica": (obitos["ACIDO_PEPT"] == 1).sum(),
        "Autoimune": (obitos["AUTO_IMUNE"] == 1).sum()
    }

    serie = pd.Series(contagens).sort_values(ascending=False)

    st.bar_chart(
        serie,
        x_label="Comorbidade",
        y_label="Quantidade de Óbitos"
    )
    st.write("passou pelo barchart")
    st.metric("Total de óbitos", total_obitos)

    com_alguma_comorbidade = (
        obitos[comorbidades]
        .eq(1)
        .any(axis=1)
        .sum()
    )

    st.metric(
        "Óbitos com pelo menos uma comorbidade",
        com_alguma_comorbidade
    )


def __tempo_ate_diagnostico__(df: DataFrame):

    st.title("Tempo até o Diagnóstico")

    dfc = df[['DT_NOTIFIC', 'SEM_PRI']].copy()

    # Remove linhas sem dados
    dfc = dfc.dropna(subset=['DT_NOTIFIC', 'SEM_PRI'])

    # Converte para data
    dfc['DT_NOTIFIC'] = pd.to_datetime(
        dfc['DT_NOTIFIC'],
        errors='coerce'
    ).dt.date

    # Converte semana epidemiológica para data
    dfc['DATA_SEM_PRI'] = [
        date.fromisocalendar(
            int(semana // 100),
            int(semana % 100),
            1
        )
        for semana in dfc['SEM_PRI']
    ]

    # Diferença em dias
    dfc['DIFERENCA_DIAS'] = [
        (dt_notific - dt_sem).days
        for dt_notific, dt_sem in zip(
            dfc['DT_NOTIFIC'],
            dfc['DATA_SEM_PRI']
        )
    ]

    # Remove valores absurdos
    dfc = dfc[
        (dfc['DIFERENCA_DIAS'] >= 0) &
        (dfc['DIFERENCA_DIAS'] <= 60)
    ]

    # Agrupa para gráfico
    count = (
        dfc['DIFERENCA_DIAS']
        .value_counts()
        .sort_index()
    )

    st.bar_chart(
        count,
        x_label="Dias entre sintomas e notificação",
        y_label="Quantidade de casos"
    )

    st.metric(
        "Tempo médio até diagnóstico",
        f"{dfc['DIFERENCA_DIAS'].mean():.2f} dias"
    )

    st.metric(
        "Maior intervalo encontrado",
        f"{dfc['DIFERENCA_DIAS'].max()} dias"
    )

def __obitos_comorbidades__(df: DataFrame):
    st.write("começou a executar")
    st.title("Óbitos e Comorbidades")

    # Colunas das doenças pré-existentes
    comorbidades = [
        "DIABETES",
        "HEMATOLOG",
        "HEPATOPAT",
        "RENAL",
        "HIPERTENSA",
        "ACIDO_PEPT",
        "AUTO_IMUNE"
    ]

    # Manter apenas colunas necessárias
    cols = ["EVOLUCAO"] + comorbidades

    dfc = df[cols].copy()

    # Converter para numérico
    for col in cols:
        dfc[col] = pd.to_numeric(dfc[col], errors="coerce")

    # Tratar valores ignorados
    dfc = dfc.replace(9, pd.NA)

    # Apenas óbitos
    obitos = dfc[dfc["EVOLUCAO"] == 2]

    total_obitos = len(obitos)

    contagens = {
        "Diabetes": (obitos["DIABETES"] == 1).sum(),
        "Hematológicas": (obitos["HEMATOLOG"] == 1).sum(),
        "Hepatopatias": (obitos["HEPATOPAT"] == 1).sum(),
        "Renal": (obitos["RENAL"] == 1).sum(),
        "Hipertensão": (obitos["HIPERTENSA"] == 1).sum(),
        "Ácido-Péptica": (obitos["ACIDO_PEPT"] == 1).sum(),
        "Autoimune": (obitos["AUTO_IMUNE"] == 1).sum()
    }

    serie = pd.Series(contagens).sort_values(ascending=False)

    st.bar_chart(
        serie,
        x_label="Comorbidade",
        y_label="Quantidade de Óbitos"
    )
    st.write("passou pelo barchart")
    st.metric("Total de óbitos", total_obitos)

    com_alguma_comorbidade = (
        obitos[comorbidades]
        .eq(1)
        .any(axis=1)
        .sum()
    )

    st.metric(
        "Óbitos com pelo menos uma comorbidade",
        com_alguma_comorbidade
    )


def __tempo_ate_diagnostico__(df: DataFrame):

    st.title("Tempo até o Diagnóstico")

    dfc = df[['DT_NOTIFIC', 'SEM_PRI']].copy()

    # Remove linhas sem dados
    dfc = dfc.dropna(subset=['DT_NOTIFIC', 'SEM_PRI'])

    # Converte para data
    dfc['DT_NOTIFIC'] = pd.to_datetime(
        dfc['DT_NOTIFIC'],
        errors='coerce'
    ).dt.date

    # Converte semana epidemiológica para data
    dfc['DATA_SEM_PRI'] = [
        date.fromisocalendar(
            int(semana // 100),
            int(semana % 100),
            1
        )
        for semana in dfc['SEM_PRI']
    ]

    # Diferença em dias
    dfc['DIFERENCA_DIAS'] = [
        (dt_notific - dt_sem).days
        for dt_notific, dt_sem in zip(
            dfc['DT_NOTIFIC'],
            dfc['DATA_SEM_PRI']
        )
    ]

    # Remove valores absurdos
    dfc = dfc[
        (dfc['DIFERENCA_DIAS'] >= 0) &
        (dfc['DIFERENCA_DIAS'] <= 60)
    ]

    # Agrupa para gráfico
    count = (
        dfc['DIFERENCA_DIAS']
        .value_counts()
        .sort_index()
    )

    st.bar_chart(
        count,
        x_label="Dias entre sintomas e notificação",
        y_label="Quantidade de casos"
    )

    st.metric(
        "Tempo médio até diagnóstico",
        f"{dfc['DIFERENCA_DIAS'].mean():.2f} dias"
    )

    st.metric(
        "Maior intervalo encontrado",
        f"{dfc['DIFERENCA_DIAS'].max()} dias"
    )

def __hospitalizacao_pizza__(df: DataFrame):

    st.title("Hospitalização")

    df_hosp = df["HOSPITALIZ"].copy()

    # Tratamento dos dados
    df_hosp = df_hosp.replace(9, pd.NA)
    df_hosp = df_hosp.replace(0, pd.NA)
    df_hosp = df_hosp.dropna()

    contagem = df_hosp.value_counts().sort_index()

    contagem.index = [
        "Sim" if valor == 1 else "Não"
        for valor in contagem.index
    ]

    st.bar_chart(
        contagem,
        x_label="Hospitalização",
        y_label="Quantidade de Casos"
    )

    total = contagem.sum()

    if "Sim" in contagem.index:
        percentual = (contagem["Sim"] / total) * 100

        st.metric(
            "Pacientes hospitalizados",
            f"{percentual:.2f}%"
        )

        st.metric(
            "Número de hospitalizações",
            int(contagem["Sim"])
        )