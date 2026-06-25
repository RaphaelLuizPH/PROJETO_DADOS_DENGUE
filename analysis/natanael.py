import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pandas import DataFrame

"""
dengue_df = pd.read_csv("DENGBR_26.csv", low_memory=False)

totalObitos = dengue_df['DT_OBITO'].notna().sum()
print(f"A quantidade total de óbitos é: {totalObitos}")

totalCasosGraves = (dengue_df['CLASSI_FIN'] == 12).sum()
print(f"A quantidade total de casos graves é: {totalCasosGraves}")

obitosEmCasosGraves = ((dengue_df['DT_OBITO'].notna()) & (dengue_df['CLASSI_FIN'] == 12)).sum()
print(f"Quantidade de óbitos que constam como caso grave: {obitosEmCasosGraves}")

obitosForaCasosGraves = ((dengue_df['DT_OBITO'].notna()) & (dengue_df['CLASSI_FIN'] != 12)).sum()
print(f"Quantidade de óbitos que NÃO constam como caso grave: {obitosForaCasosGraves}")

print("\nClassificação final dos óbitos registrados:")
classificacoes = dengue_df[dengue_df['DT_OBITO'].notna()]['CLASSI_FIN'].value_counts(dropna=False)
print(classificacoes)
"""

dfMapeamento = pd.read_csv("data/mapeamento_ufs.csv")
mapeamentoUFs = {
    int(row['codigoUF']): {
        "sigla": str(row['sigla']),
        "regiao": str(row['regiao']),
        "nome": str(row['nome'])
    }
    for _, row in dfMapeamento.iterrows()
}

def render(dadosDengue: DataFrame):
    st.title("Análise de Dengue por Estado")
    
    abaInterna1, abaInterna2 = st.tabs([
        "Risco por Estado", 
        "Hospitalizações | Perfil dos Internados"
    ])

    dadosLimpos = dadosDengue.copy()
 
    dadosLimpos = dadosLimpos.drop_duplicates()
    
    dadosLimpos['codigoUF'] = pd.to_numeric(dadosLimpos['SG_UF'], errors='coerce')
    dadosLimpos = dadosLimpos.dropna(subset=['codigoUF'])
    dadosLimpos['Estado'] = dadosLimpos['codigoUF'].map(lambda x: mapeamentoUFs.get(x, {}).get('sigla', 'N/A'))
    dadosLimpos['Regiao'] = dadosLimpos['codigoUF'].map(lambda x: mapeamentoUFs.get(x, {}).get('regiao', 'N/A'))
    dadosLimpos['Nome_Estado'] = dadosLimpos['codigoUF'].map(lambda x: mapeamentoUFs.get(x, {}).get('nome', 'N/A'))
    dadosLimpos = dadosLimpos[dadosLimpos['Estado'] != 'N/A']


    with abaInterna1:
        st.subheader("Análise de Risco de Dengue por Estado")
        st.markdown(
            """
            Nesta seção, analisamos e comparamos o risco de dengue nos estados brasileiros através de três métricas simples:
            1. **Total de Casos**: O volume absoluto de pessoas infectadas.
            2. **Total de Hospitalizações**: A quantidade de pacientes internados.
            3. **Taxa de Casos Graves**: A proporção de casos que evoluíram para dengue grave.
            """
        )
        st.divider()

        dadosAgrupados = dadosLimpos.groupby(['Estado', 'Regiao']).agg(
            totalCasos=('TP_NOT', 'count'),
            totalHospitalizacoes=('HOSPITALIZ', lambda x: (x == 1).sum()),
            totalCasosGraves=('CLASSI_FIN', lambda x: (x == 12).sum()),
            totalObitos=('DT_OBITO', lambda x: x.notna().sum())
        ).reset_index()

        dadosAgrupados['taxaHospitalizacao'] = (dadosAgrupados['totalHospitalizacoes'] / dadosAgrupados['totalCasos']) * 100
        dadosAgrupados['taxaCasosGraves'] = (dadosAgrupados['totalCasosGraves'] / dadosAgrupados['totalCasos']) * 100
        dadosAgrupados['taxaObitos'] = (dadosAgrupados['totalObitos'] / dadosAgrupados['totalCasos']) * 100

        totalCasosNacionais = dadosAgrupados['totalCasos'].sum()
        totalHospitalizacoesNacionais = dadosAgrupados['totalHospitalizacoes'].sum()
        totalCasosGravesNacionais = dadosAgrupados['totalCasosGraves'].sum()

        coluna1, coluna2, coluna3 = st.columns(3)
        coluna1.metric("Total de Casos", f"{totalCasosNacionais:,}")
        coluna2.metric("Total de Hospitalizações", f"{totalHospitalizacoesNacionais:,}")
        coluna3.metric("Total de Casos Graves", f"{totalCasosGravesNacionais:,}")

        st.subheader("Gráficos de Comparação de Risco")

        opcaoGrafico = st.selectbox(
            "Selecione o indicador para visualização geral:",
            [
                "Total de Casos por Estado",
                "Total de Hospitalizações por Estado",
                "% de Casos Graves por Estado"
            ]
        )

        if opcaoGrafico == "Total de Casos por Estado":
            dadosOrdenados = dadosAgrupados.sort_values(by='totalCasos', ascending=False)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.bar(dadosOrdenados['Estado'], dadosOrdenados['totalCasos'], color='#1f77b4', edgecolor='black')
            ax.set_title('Casos de Dengue por Estado')
            ax.set_xlabel('Estado')
            ax.set_ylabel('Quantidade de Casos')
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            plt.xticks(rotation=45)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        elif opcaoGrafico == "Total de Hospitalizações por Estado":
            dadosOrdenados = dadosAgrupados.sort_values(by='totalHospitalizacoes', ascending=False)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.bar(dadosOrdenados['Estado'], dadosOrdenados['totalHospitalizacoes'], color='#ff7f0e', edgecolor='black')
            ax.set_title('Hospitalizações por Estado')
            ax.set_xlabel('Estado')
            ax.set_ylabel('Quantidade de Internações')
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            plt.xticks(rotation=45)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        elif opcaoGrafico == "% de Casos Graves por Estado":
            dadosOrdenados = dadosAgrupados.sort_values(by='taxaCasosGraves', ascending=False)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.bar(dadosOrdenados['Estado'], dadosOrdenados['taxaCasosGraves'], color='#d62728', edgecolor='black')
            ax.set_title('Porcentagem de Casos Graves por Estado')
            ax.set_xlabel('Estado')
            ax.set_ylabel('Taxa de Casos Graves (%)')
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            plt.xticks(rotation=45)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        st.subheader("Comparativo Focado: Top 4 Estados em Casos vs. Maranhão")
        estadosFoco = ['GO', 'MG', 'SP', 'TO', 'MA']
        dadosFoco = dadosAgrupados[dadosAgrupados['Estado'].isin(estadosFoco)].copy()
        dadosFoco['Estado'] = pd.Categorical(dadosFoco['Estado'], categories=estadosFoco, ordered=True)
        dadosFoco = dadosFoco.sort_values('Estado')

        fig, ax1 = plt.subplots(figsize=(10, 5))
        
        color = '#1f77b4'
        ax1.set_xlabel('Estado')
        ax1.set_ylabel('Total de Casos (Eixo Azul)', color=color)
        ax1.bar(dadosFoco['Estado'], dadosFoco['totalCasos'], color=color, alpha=0.75, edgecolor='black', label='Total de Casos')
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.grid(axis='y', linestyle='--', alpha=0.5)

        ax2 = ax1.twinx()
        color = '#ff7f0e'
        ax2.set_ylabel('Total de Hospitalizações (Eixo Laranja)', color=color)
        ax2.plot(dadosFoco['Estado'], dadosFoco['totalHospitalizacoes'], color=color, marker='D', markersize=8, linewidth=3, label='Hospitalizações')
        ax2.tick_params(axis='y', labelcolor=color)

        plt.title("Total de Casos x Total de Hospitalizações por Estado")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.markdown("**Tabelinha de referência:**")
        totalizadorFoco = dadosFoco[['Estado', 'totalCasos', 'totalHospitalizacoes', 'taxaHospitalizacao']].copy()
        
        linhaTotalFoco = pd.DataFrame([{
            'Estado': 'Total',
            'totalCasos': totalizadorFoco['totalCasos'].sum(),
            'totalHospitalizacoes': totalizadorFoco['totalHospitalizacoes'].sum(),
            'taxaHospitalizacao': (totalizadorFoco['totalHospitalizacoes'].sum() / totalizadorFoco['totalCasos'].sum()) * 100
        }])
        totalizadorFoco = pd.concat([totalizadorFoco, linhaTotalFoco], ignore_index=True)
        
        totalizadorFoco.columns = ["Estado", "Total de Casos", "Hospitalizações", "Taxa de Hospitalização (%)"]
        st.dataframe(
            totalizadorFoco.style.format({
                "Total de Casos": "{:,}",
                "Hospitalizações": "{:,}",
                "Taxa de Hospitalização (%)": "{:.2f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Comparativo de Gravidade: Casos Graves e Óbitos por Estado (%)")
        st.markdown(
            """
            Esta análise exibe o impacto clínico crítico por meio de um **gráfico de barras empilhadas**, 
            demonstrando a proporção de casos que evoluíram para **Casos Graves** e os que resultaram em **Óbito** 
            para cada 100 casos notificados.
            """
        )

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(dadosFoco['Estado'], dadosFoco['taxaCasosGraves'], label='Taxa de Casos Graves (%)', color='#d62728', edgecolor='black')
        ax.bar(dadosFoco['Estado'], dadosFoco['taxaObitos'], bottom=dadosFoco['taxaCasosGraves'], label='Taxa de Óbitos (%)', color='#400000', edgecolor='black')
        
        ax.set_title('Taxa de Casos Graves e Óbitos (%) por Caso Registrado')
        ax.set_xlabel('Estado')
        ax.set_ylabel('Proporção em Relação aos Casos (%)')
        ax.legend(title="Desfecho Crítico")
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

        st.markdown("**Tabelinha de referência da gravidade:**")
        totalizadorGravidade = dadosFoco[['Estado', 'totalCasos', 'totalCasosGraves', 'taxaCasosGraves', 'totalObitos', 'taxaObitos']].copy()
        totalizadorGravidade['taxaGravidadeGeral'] = totalizadorGravidade['taxaCasosGraves'] + totalizadorGravidade['taxaObitos']
        
        somaCasos = totalizadorGravidade['totalCasos'].sum()
        somaGraves = totalizadorGravidade['totalCasosGraves'].sum()
        somaObitos = totalizadorGravidade['totalObitos'].sum()
        
        linhaTotalGravidade = pd.DataFrame([{
            'Estado': 'Total',
            'totalCasos': somaCasos,
            'totalCasosGraves': somaGraves,
            'taxaCasosGraves': (somaGraves / somaCasos) * 100,
            'totalObitos': somaObitos,
            'taxaObitos': (somaObitos / somaCasos) * 100,
            'taxaGravidadeGeral': ((somaGraves + somaObitos) / somaCasos) * 100
        }])
        totalizadorGravidade = pd.concat([totalizadorGravidade, linhaTotalGravidade], ignore_index=True)
        
        totalizadorGravidade.columns = [
            "Estado", "Total de Casos", "Casos Graves", "Taxa de Casos Graves", 
            "Óbitos", "Taxa de Óbitos", "Percentual Gravidade Geral"
        ]
        st.dataframe(
            totalizadorGravidade.style.format({
                "Total de Casos": "{:,}",
                "Casos Graves": "{:,}",
                "Taxa de Casos Graves": "{:.3f}%",
                "Óbitos": "{:,}",
                "Taxa de Óbitos": "{:.3f}%",
                "Percentual Gravidade Geral": "{:.3f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

     
        st.subheader("Tabela Consolidada de Dados")
        
        somaCasosNacional = dadosAgrupados['totalCasos'].sum()
        somaHospNacional = dadosAgrupados['totalHospitalizacoes'].sum()
        somaGravesNacional = dadosAgrupados['totalCasosGraves'].sum()
        somaObitosNacional = dadosAgrupados['totalObitos'].sum()
        
        linhaTotalNacional = pd.DataFrame([{
            'Estado': 'Total Brasil',
            'Regiao': 'Nacional',
            'totalCasos': somaCasosNacional,
            'totalHospitalizacoes': somaHospNacional,
            'totalCasosGraves': somaGravesNacional,
            'totalObitos': somaObitosNacional,
            'taxaHospitalizacao': (somaHospNacional / somaCasosNacional) * 100,
            'taxaCasosGraves': (somaGravesNacional / somaCasosNacional) * 100,
            'taxaObitos': (somaObitosNacional / somaCasosNacional) * 100
        }])

        tabelaExibicao = dadosAgrupados.copy()
        tabelaExibicao = tabelaExibicao.sort_values(by="totalCasos", ascending=False)
        tabelaExibicao = pd.concat([tabelaExibicao, linhaTotalNacional], ignore_index=True)
        
        tabelaExibicao.columns = [
            "Estado", "Região", "Total de Casos", "Total de Hospitalizações", 
            "Total de Casos Graves", "Total de Óbitos", "Taxa de Hospitalização (%)", "Taxa de Casos Graves (%)", "Taxa de Óbito (%)"
        ]
        st.dataframe(
            tabelaExibicao.style.format({
                "Total de Casos": "{:,}",
                "Total de Hospitalizações": "{:,}",
                "Total de Casos Graves": "{:,}",
                "Total de Óbitos": "{:,}",
                "Taxa de Hospitalização": "{:.2f}%",
                "Taxa de Casos Graves": "{:.3f}%",
                "Taxa de Óbito": "{:.3f}%"
            }),
            use_container_width=True,
            hide_index=True
        )


    with abaInterna2:
        st.subheader("Onde ocorreram mais internações?")
        dadosHospitalizados = dadosLimpos[dadosLimpos['HOSPITALIZ'] == 1].copy()
        st.write(f"Total de pacientes hospitalizados analisados nesta seção: **{len(dadosHospitalizados):,}**")
        st.divider()

        st.subheader("1. Distribuição Geográfica das Internações e óbitos")
        dadosRegiao = dadosHospitalizados['Regiao'].value_counts().reset_index()
        dadosRegiao.columns = ['Regiao', 'Internacoes']
        dadosRegiaoObitos = dadosHospitalizados['Regiao'].value_counts().reset_index()
        dadosRegiaoObitos.columns = ['Regiao', 'Obitos']
        
        colReg, colEst = st.columns(2)
        with colReg:
            fig, ax = plt.subplots(figsize=(6, 6))
            ax.pie(
                dadosRegiao['Internacoes'], 
                labels=dadosRegiao['Regiao'], 
                autopct='%1.1f%%', 
                startangle=90, 
                wedgeprops=dict(width=0.4, edgecolor='w')
            )
            ax.set_title('Internações por Região')
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            
        with colEst:
            dadosEstadosHosp = dadosHospitalizados['Estado'].value_counts().reset_index()
            dadosEstadosHosp.columns = ['Estado', 'Internacoes']
            
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.bar(dadosEstadosHosp.head(10)['Estado'], dadosEstadosHosp.head(10)['Internacoes'], color='#1f77b4', edgecolor='black')
            ax.set_title('Top 10 Estados com Mais Hospitalizações')
            ax.set_xlabel('Estado')
            ax.set_ylabel('Internações')
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        dadosObitos = dadosLimpos[dadosLimpos['DT_OBITO'].notna()].copy()
        
        dadosRegiaoObitos = dadosObitos['Regiao'].value_counts().reset_index()
        dadosRegiaoObitos.columns = ['Regiao', 'Obitos']
        
        dadosEstadosObitos = dadosObitos['Estado'].value_counts().reset_index()
        dadosEstadosObitos.columns = ['Estado', 'Obitos']

        st.subheader("2. Distribuição Geográfica dos Óbitos")
        colReg_Ob, colEst_Ob = st.columns(2)
        with colReg_Ob:
            fig, ax = plt.subplots(figsize=(6, 6))
            ax.pie(
                dadosRegiaoObitos['Obitos'], 
                labels=dadosRegiaoObitos['Regiao'], 
                autopct='%1.1f%%', 
                startangle=90, 
                wedgeprops=dict(width=0.4, edgecolor='w')
            )
            ax.set_title('Óbitos por Região')
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            
        with colEst_Ob:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.bar(dadosEstadosObitos.head(10)['Estado'], dadosEstadosObitos.head(10)['Obitos'], color='#400000', edgecolor='black')
            ax.set_title('Top 10 Estados com Mais Óbitos')
            ax.set_xlabel('Estado')
            ax.set_ylabel('Óbitos')
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)