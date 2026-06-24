import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt




def render():

    st.set_page_config(
        page_title="Analíse da Dengue 2026",
        layout="wide"
    )

    st.title("Analíse Epidemiológica da Dengue no Brasil em 2026 até o dia 20/06/2026")

    st.markdown("""
    ### O que queremos responder

    Como identificar os estados e municípios mais afetados pela dengue em 2026,
    acompanhar a evolução dos casos ao longo do tempo e avaliar se a qualidade
    dos dados permite uma análise confiável para apoio à vigilância epidemiológica? 
    E por fim qual unidade da federação deve receber primeiro a vacina recem lançada
    de combate a dengue?
    """)

    @st.cache_data
    def carregar_e_preparar_dados():
        dados_brutos, ibge_bruto = carregar_dados()

        ibge = normalizar_ibge(ibge_bruto)
        dados = preparar_dengue(dados_brutos)

        return dados_brutos, dados, ibge

    try:
        dados_brutos, dados, ibge = carregar_e_preparar_dados()

    except Exception as erro:
        st.error(f"Erro ao carregar ou preparar os dados: {erro}")
        st.stop()

    st.sidebar.header("Filtros da análise")

    ufs_disponiveis = sorted(dados["uf_sigla"].dropna().unique())

    ufs_escolhidas = st.sidebar.multiselect(
        "Selecione uma ou mais UFs",
        options=ufs_disponiveis,
        default=ufs_disponiveis
    )

    data_minima = dados["dt_notific"].min()
    data_maxima = dados["dt_notific"].max()

    periodo = st.sidebar.date_input(
        "Período da notificação",
        value=[data_minima, data_maxima]
    )

    top_n = st.sidebar.slider(
        "Quantidade de municípios no ranking",
        min_value=10,
        max_value=20,
        value=10
    )

    data_inicio = None
    data_fim = None

    if len(periodo) == 2:
        data_inicio = pd.to_datetime(periodo[0])
        data_fim = pd.to_datetime(periodo[1])

    dados_filtrados = filtrar_dados(
        dados=dados,
        ufs_escolhidas=ufs_escolhidas,
        data_inicio=data_inicio,
        data_fim=data_fim
    )

    indicadores = calcular_indicadores(dados_filtrados)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total de notificações",
        f"{indicadores['total_notificacoes']:,}".replace(",", ".")
    )

    col2.metric(
        "UFs analisadas",
        indicadores["total_ufs"]
    )

    col3.metric(
        "Municípios analisados",
        indicadores["total_municipios"]
    )

    media_dias = indicadores["media_dias_notificacao"]

    if pd.isna(media_dias):
        texto_media = "Sem dados"
    else:
        texto_media = f"{media_dias:.1f} dias"

    col4.metric(
        "Média até notificação",
        texto_media
    )

    casos_municipio = agrupar_por_municipio(
        dados=dados_filtrados,
        ibge=ibge
    )

    aba1, aba2, aba3, aba4 = st.tabs([
        "1. Mapa da Dengue",
        "2. Ranking dos Municípios",
        "3. Evolução Temporal",
        "4. Qualidade dos Dados"
    ])

    with aba1:
        st.subheader("Mapa da Dengue no Brasil em 2026")

        st.markdown("""
        Este mapa mostra a distribuição das notificações de dengue por município.
        Cada bolha representa um município, e o tamanho da bolha indica a quantidade
        de notificações registradas.
        """)

        mapa = casos_municipio.dropna(
            subset=["latitude", "longitude"]
        )

        if mapa.empty:
            st.warning(
                "Não foi possível gerar o mapa porque não há latitude e longitude disponíveis."
            )

        else:
            fig, ax = plt.subplots(figsize=(10, 8))

            tamanho_bolha = np.sqrt(mapa["casos"]) * 6

            ax.scatter(
                mapa["longitude"],
                mapa["latitude"],
                s=tamanho_bolha,
                alpha=0.5
            )

            top5 = mapa.sort_values(
                "casos",
                ascending=False
            ).head(5)

            for _, linha in top5.iterrows():
                ax.annotate(
                    linha["municipio"],
                    (linha["longitude"], linha["latitude"]),
                    fontsize=8
                )

            ax.set_title("Mapa de bolhas das notificações de dengue por município")
            ax.set_xlabel("Longitude")
            ax.set_ylabel("Latitude")
            ax.grid(True, alpha=0.3)

            st.pyplot(fig)

            st.markdown("""
            **Conclusão:** As maiores bolhas indicam municípios com maior concentração
            de notificações. Isso ajuda a identificar regiões prioritárias para ações
            de controle, prevenção e vigilância epidemiológica.
            """)

        st.markdown("---")

        st.subheader("Casos por UF")

        ranking_uf = gerar_ranking_ufs(dados_filtrados)

        if ranking_uf.empty:
            st.warning("Não há dados suficientes para gerar o ranking por UF.")

        else:
            fig, ax = plt.subplots(figsize=(10, 7))

            ax.barh(
                ranking_uf["uf_sigla"],
                ranking_uf["casos"]
            )

            ax.set_title("Quantidade de notificações por UF")
            ax.set_xlabel("Quantidade de notificações")
            ax.set_ylabel("UF")
            ax.grid(axis="x", alpha=0.3)

            st.pyplot(fig)

    with aba2:
        st.subheader("Ranking dos Municípios com Mais Casos")

        ranking = gerar_ranking_municipios(
            casos_municipio=casos_municipio,
            top_n=top_n
        )

        if ranking.empty:
            st.warning("Não há dados disponíveis para montar o ranking.")

        else:
            fig, ax = plt.subplots(figsize=(10, 7))

            ax.barh(
                ranking["municipio_uf"],
                ranking["casos"]
            )

            ax.set_title(f"Top {top_n} municípios com mais notificações de dengue")
            ax.set_xlabel("Quantidade de notificações")
            ax.set_ylabel("Município")
            ax.grid(axis="x", alpha=0.3)

            st.pyplot(fig)

            ranking_tabela = ranking.sort_values(
                "casos",
                ascending=False
            )[["municipio_uf", "casos"]]

            st.dataframe(
                ranking_tabela,
                use_container_width=True
            )

            maior_municipio = ranking_tabela.iloc[0]["municipio_uf"]
            maior_quantidade = ranking_tabela.iloc[0]["casos"]

            st.markdown(f"""
            **Conclusão:** O município com maior número de notificações no filtro atual é
            **{maior_municipio}**, com **{int(maior_quantidade):,} notificações**.
            Esse resultado ajuda a priorizar municípios mais afetados.
            """.replace(",", "."))

    with aba3:
        st.subheader("Evolução da Dengue ao Longo do Tempo")

        st.markdown("""
        Esta análise mostra o comportamento das notificações ao longo do tempo,
        permitindo observar crescimento, queda e picos de casos.
        """)

        agrupamento = st.radio(
            "Agrupar notificações por:",
            ["Dia", "Semana", "Mês"],
            horizontal=True
        )

        evolucao, eixo_x, titulo, rotulo_x = gerar_evolucao_temporal(
            dados=dados_filtrados,
            agrupamento=agrupamento
        )

        if evolucao.empty:
            st.warning("Não há dados suficientes para gerar a evolução temporal.")

        else:
            fig, ax = plt.subplots(figsize=(12, 5))

            ax.plot(
                evolucao[eixo_x],
                evolucao["casos"],
                marker="o"
            )

            ax.set_title(titulo)
            ax.set_xlabel(rotulo_x)
            ax.set_ylabel("Quantidade de notificações")
            ax.grid(True, alpha=0.3)

            st.pyplot(fig)

            pico = evolucao.sort_values(
                "casos",
                ascending=False
            ).head(1)

            valor_pico = int(pico["casos"].iloc[0])
            periodo_pico = pico[eixo_x].iloc[0]

            st.markdown(f"""
            **Conclusão:** O maior pico no agrupamento selecionado foi de
            **{valor_pico:,} notificações**. A análise temporal permite identificar
            os períodos de maior pressão epidemiológica.
            """.replace(",", "."))

    with aba4:
        st.subheader("Qualidade dos Dados da Dengue")

        st.markdown("""
        Esta etapa avalia problemas que podem afetar a confiabilidade da análise,
        como campos vazios, informações ignoradas, duplicidades e inconsistências.
        """)

        percentual_nulos, ignorados, inconsistencias = analisar_qualidade_dados(
            dados_brutos=dados_brutos,
            ibge=ibge
        )

        st.markdown("### Campos vazios")

        fig, ax = plt.subplots(figsize=(10, 6))

        ax.barh(
            percentual_nulos.index,
            percentual_nulos.values
        )

        ax.set_title("Percentual de valores nulos em campos importantes")
        ax.set_xlabel("Percentual de nulos (%)")
        ax.set_ylabel("Campo")
        ax.grid(axis="x", alpha=0.3)

        st.pyplot(fig)

        st.markdown("""
        **Conclusão:** Campos com alto percentual de valores nulos precisam ser analisados
        com cautela, pois podem limitar a interpretação dos resultados.
        """)

        st.markdown("---")

        st.markdown("### Informações ignoradas")

        if ignorados.empty:
            st.info("Não foram encontrados campos ignorados entre os indicadores avaliados.")

        else:
            fig, ax = plt.subplots(figsize=(10, 5))

            ax.barh(
                ignorados["campo"],
                ignorados["quantidade"]
            )

            ax.set_title("Quantidade de informações ignoradas")
            ax.set_xlabel("Quantidade de registros")
            ax.set_ylabel("Campo")
            ax.grid(axis="x", alpha=0.3)

            st.pyplot(fig)

            st.dataframe(
                ignorados.sort_values("quantidade", ascending=False),
                use_container_width=True
            )

        st.markdown("---")

        st.markdown("### Inconsistências encontradas")

        fig, ax = plt.subplots(figsize=(10, 6))

        ax.barh(
            inconsistencias["problema"],
            inconsistencias["quantidade"]
        )

        ax.set_title("Principais inconsistências identificadas")
        ax.set_xlabel("Quantidade de registros")
        ax.set_ylabel("Problema")
        ax.grid(axis="x", alpha=0.3)

        st.pyplot(fig)

        st.dataframe(
            inconsistencias.sort_values("quantidade", ascending=False),
            use_container_width=True
        )

        st.markdown("""
        **Conclusão:** A verificação de qualidade demonstra o processo de limpeza,
        conversão de tipos e validação dos dados antes da criação dos indicadores.
        Isso torna a análise mais confiável e justifica as decisões tomadas no tratamento
        da base.
        """)








def corrigir_texto(texto):
    if not isinstance(texto, str):
        return texto

    if "Ã" in texto or "Â" in texto:
        try:
            return texto.encode("latin1").decode("utf-8")
        except UnicodeError:
            return texto

    return texto

def carregar_dados():
    dengue = pd.read_csv("data/DENGBR_26.csv", low_memory=False)

    ibge = pd.read_csv("data/municipios.csv", encoding="utf-8-sig")

    dengue.columns = dengue.columns.str.lower().str.strip()
    ibge.columns = ibge.columns.str.lower().str.strip()

    return dengue, ibge

def normalizar_ibge(ibge):
    ibge = ibge.copy()

    ibge.columns = ibge.columns.str.lower().str.strip()

    ibge["nome"] = ibge["nome"].apply(corrigir_texto)

    ibge["codigo_ibge"] = pd.to_numeric(
        ibge["codigo_ibge"],
        errors="coerce"
    ).astype("Int64")

    ibge["codigo_uf"] = pd.to_numeric(
        ibge["codigo_uf"],
        errors="coerce"
    ).astype("Int64")

    ibge["latitude"] = pd.to_numeric(
        ibge["latitude"],
        errors="coerce"
    )

    ibge["longitude"] = pd.to_numeric(
        ibge["longitude"],
        errors="coerce"
    )

    # A base do IBGE tem 7 dígitos.
    # A base da dengue usa o código SINAN/IBGE com 6 dígitos.
    # Exemplo:
    # 3205002 vira 320500
    ibge["codigo_sinan"] = (ibge["codigo_ibge"] // 10).astype("Int64")

    mapa_uf = {
        11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA",
        16: "AP", 17: "TO", 21: "MA", 22: "PI", 23: "CE",
        24: "RN", 25: "PB", 26: "PE", 27: "AL", 28: "SE",
        29: "BA", 31: "MG", 32: "ES", 33: "RJ", 35: "SP",
        41: "PR", 42: "SC", 43: "RS", 50: "MS", 51: "MT",
        52: "GO", 53: "DF"
    }

    ibge["uf"] = ibge["codigo_uf"].map(mapa_uf)

    return ibge


# ---------------------------------------------------------
# Preparação da base de dengue
# ---------------------------------------------------------

def preparar_dengue(dados):
    dados = dados.copy()

    dados.columns = dados.columns.str.lower().str.strip()

    dados["dt_notific"] = pd.to_datetime(
        dados["dt_notific"],
        errors="coerce"
    )

    dados["dt_sin_pri"] = pd.to_datetime(
        dados["dt_sin_pri"],
        errors="coerce"
    )

    dados["id_mn_resi"] = pd.to_numeric(
        dados["id_mn_resi"],
        errors="coerce"
    ).astype("Int64")

    dados["sg_uf"] = pd.to_numeric(
        dados["sg_uf"],
        errors="coerce"
    ).astype("Int64")

    mapa_uf = {
        11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA",
        16: "AP", 17: "TO", 21: "MA", 22: "PI", 23: "CE",
        24: "RN", 25: "PB", 26: "PE", 27: "AL", 28: "SE",
        29: "BA", 31: "MG", 32: "ES", 33: "RJ", 35: "SP",
        41: "PR", 42: "SC", 43: "RS", 50: "MS", 51: "MT",
        52: "GO", 53: "DF"
    }

    dados["uf_sigla"] = dados["sg_uf"].map(mapa_uf)

    # Engenharia de dados
    dados["mes_notificacao"] = (
        dados["dt_notific"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    dados["semana_epidemiologica"] = (
        dados["dt_notific"]
        .dt.isocalendar()
        .week
    )

    dados["dias_ate_notificacao"] = (
        dados["dt_notific"] - dados["dt_sin_pri"]
    ).dt.days

    # Remover duplicatas exatas
    dados = dados.drop_duplicates()

    # Remover registros marcados como duplicidade no SINAN
    if "nduplic_n" in dados.columns:
        dados = dados[dados["nduplic_n"].fillna(0) != 2]

    return dados


# ---------------------------------------------------------
# Filtro geral
# ---------------------------------------------------------

def filtrar_dados(dados, ufs_escolhidas, data_inicio, data_fim):
    dados_filtrados = dados.copy()

    if ufs_escolhidas:
        dados_filtrados = dados_filtrados[
            dados_filtrados["uf_sigla"].isin(ufs_escolhidas)
        ]

    if data_inicio is not None and data_fim is not None:
        dados_filtrados = dados_filtrados[
            (dados_filtrados["dt_notific"] >= data_inicio) &
            (dados_filtrados["dt_notific"] <= data_fim)
        ]

    return dados_filtrados


# ---------------------------------------------------------
# Indicadores principais
# ---------------------------------------------------------

def calcular_indicadores(dados):
    total_notificacoes = len(dados)
    total_ufs = dados["uf_sigla"].nunique()
    total_municipios = dados["id_mn_resi"].nunique()
    media_dias_notificacao = dados["dias_ate_notificacao"].mean()

    return {
        "total_notificacoes": total_notificacoes,
        "total_ufs": total_ufs,
        "total_municipios": total_municipios,
        "media_dias_notificacao": media_dias_notificacao
    }


# ---------------------------------------------------------
# Agrupamento por município
# ---------------------------------------------------------

def agrupar_por_municipio(dados, ibge):
    casos_municipio = (
        dados
        .groupby("id_mn_resi")
        .size()
        .reset_index(name="casos")
    )

    casos_municipio = casos_municipio.merge(
        ibge,
        left_on="id_mn_resi",
        right_on="codigo_sinan",
        how="left"
    )

    casos_municipio["municipio"] = casos_municipio["nome"].fillna(
        "Município não identificado"
    )

    casos_municipio["uf_municipio"] = casos_municipio["uf"].fillna(
        "UF não identificada"
    )

    casos_municipio["municipio_uf"] = (
        casos_municipio["municipio"]
        + " - "
        + casos_municipio["uf_municipio"]
    )

    return casos_municipio


# ---------------------------------------------------------
# Ranking de municípios
# ---------------------------------------------------------

def gerar_ranking_municipios(casos_municipio, top_n):
    ranking = (
        casos_municipio
        .sort_values("casos", ascending=False)
        .head(top_n)
        .sort_values("casos", ascending=True)
    )

    return ranking


# ---------------------------------------------------------
# Ranking por UF
# ---------------------------------------------------------

def gerar_ranking_ufs(dados):
    ranking_uf = (
        dados
        .groupby("uf_sigla")
        .size()
        .reset_index(name="casos")
        .sort_values("casos", ascending=True)
    )

    return ranking_uf


# ---------------------------------------------------------
# Evolução temporal
# ---------------------------------------------------------

def gerar_evolucao_temporal(dados, agrupamento):
    if agrupamento == "Dia":
        evolucao = (
            dados
            .groupby("dt_notific")
            .size()
            .reset_index(name="casos")
        )

        eixo_x = "dt_notific"
        titulo = "Evolução diária das notificações de dengue"
        rotulo_x = "Data da notificação"

    elif agrupamento == "Semana":
        evolucao = (
            dados
            .groupby("semana_epidemiologica")
            .size()
            .reset_index(name="casos")
        )

        eixo_x = "semana_epidemiologica"
        titulo = "Evolução semanal das notificações de dengue"
        rotulo_x = "Semana epidemiológica"

    else:
        evolucao = (
            dados
            .groupby("mes_notificacao")
            .size()
            .reset_index(name="casos")
        )

        eixo_x = "mes_notificacao"
        titulo = "Evolução mensal das notificações de dengue"
        rotulo_x = "Mês da notificação"

    return evolucao, eixo_x, titulo, rotulo_x


# ---------------------------------------------------------
# Qualidade dos dados
# ---------------------------------------------------------

def analisar_qualidade_dados(dados_brutos, ibge):
    dados = dados_brutos.copy()
    dados.columns = dados.columns.str.lower().str.strip()

    total_registros = len(dados)

    duplicatas_exatas = dados.duplicated().sum()

    dados["dt_notific"] = pd.to_datetime(
        dados["dt_notific"],
        errors="coerce"
    )

    dados["dt_sin_pri"] = pd.to_datetime(
        dados["dt_sin_pri"],
        errors="coerce"
    )

    dados["id_mn_resi"] = pd.to_numeric(
        dados["id_mn_resi"],
        errors="coerce"
    ).astype("Int64")

    dados["dias_ate_notificacao"] = (
        dados["dt_notific"] - dados["dt_sin_pri"]
    ).dt.days

    campos_importantes = [
        "dt_notific",
        "dt_sin_pri",
        "sg_uf",
        "id_mn_resi",
        "cs_sexo",
        "cs_raca",
        "hospitaliz",
        "classi_fin",
        "evolucao",
        "nduplic_n"
    ]

    campos_importantes = [
        campo for campo in campos_importantes
        if campo in dados.columns
    ]

    percentual_nulos = (
        dados[campos_importantes]
        .isnull()
        .sum()
        .sort_values(ascending=True)
        / total_registros
    ) * 100

    # Informações ignoradas
    ignorados = {}

    if "cs_sexo" in dados.columns:
        ignorados["Sexo ignorado"] = (dados["cs_sexo"] == "I").sum()

    if "cs_raca" in dados.columns:
        ignorados["Raça/cor ignorada"] = (dados["cs_raca"] == 9).sum()

    if "hospitaliz" in dados.columns:
        ignorados["Hospitalização ignorada"] = (dados["hospitaliz"] == 9).sum()

    if "classi_fin" in dados.columns:
        ignorados["Classificação ignorada"] = (
            (dados["classi_fin"] == 0) |
            (dados["classi_fin"] == 9)
        ).sum()

    if "evolucao" in dados.columns:
        ignorados["Evolução ignorada"] = (dados["evolucao"] == 9).sum()

    df_ignorados = pd.DataFrame({
        "campo": list(ignorados.keys()),
        "quantidade": list(ignorados.values())
    })

    if not df_ignorados.empty:
        df_ignorados = df_ignorados.sort_values(
            "quantidade",
            ascending=True
        )

    # Inconsistências
    duplicidade_sinan = 0

    if "nduplic_n" in dados.columns:
        duplicidade_sinan = (dados["nduplic_n"] == 2).sum()

    datas_notificacao_invalidas = dados["dt_notific"].isnull().sum()
    datas_sintomas_invalidas = dados["dt_sin_pri"].isnull().sum()

    notificacao_antes_sintomas = (
        dados["dias_ate_notificacao"] < 0
    ).sum()

    municipio_ausente = dados["id_mn_resi"].isnull().sum()

    municipios_validos = set(
        ibge["codigo_sinan"].dropna().astype(int)
    )

    municipio_sem_match_ibge = (
        ~dados["id_mn_resi"].dropna().astype(int).isin(municipios_validos)
    ).sum()

    inconsistencias = pd.DataFrame({
        "problema": [
            "Duplicatas exatas",
            "Marcadas como duplicidade no SINAN",
            "Data de notificação inválida",
            "Data dos sintomas inválida",
            "Notificação antes dos sintomas",
            "Município de residência ausente",
            "Município sem correspondência no IBGE"
        ],
        "quantidade": [
            duplicatas_exatas,
            duplicidade_sinan,
            datas_notificacao_invalidas,
            datas_sintomas_invalidas,
            notificacao_antes_sintomas,
            municipio_ausente,
            municipio_sem_match_ibge
        ]
    })

    inconsistencias = inconsistencias.sort_values(
        "quantidade",
        ascending=True
    )

    return percentual_nulos, df_ignorados, inconsistencias