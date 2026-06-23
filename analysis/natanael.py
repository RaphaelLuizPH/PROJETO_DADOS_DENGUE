import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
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
    st.title("Análise de Dengue - Natanael")
    
    abaInterna1, abaInterna2 = st.tabs([
        "Risco por Estado", 
        "Hospitalizações | Perfil dos Internados"
    ])

    dadosLimpos = dadosDengue.copy()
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
            figuraCasos = px.bar(
                dadosOrdenados,
                x='Estado',
                y='totalCasos',
                labels={'totalCasos': 'Quantidade de Casos', 'Estado': 'Estado'},
                title='Casos de Dengue por Estado'
            )
            st.plotly_chart(figuraCasos, use_container_width=True)

        elif opcaoGrafico == "Total de Hospitalizações por Estado":
            dadosOrdenados = dadosAgrupados.sort_values(by='totalHospitalizacoes', ascending=False)
            figuraHosp = px.bar(
                dadosOrdenados,
                x='Estado',
                y='totalHospitalizacoes',
                labels={'totalHospitalizacoes': 'Quantidade de Internações', 'Estado': 'Estado'},
                title='Hospitalizações por Estado'
            )
            st.plotly_chart(figuraHosp, use_container_width=True)

        elif opcaoGrafico == "% de Casos Graves por Estado":
            dadosOrdenados = dadosAgrupados.sort_values(by='taxaCasosGraves', ascending=False)
            figuraGraves = px.bar(
                dadosOrdenados,
                x='Estado',
                y='taxaCasosGraves',
                labels={'taxaCasosGraves': 'Taxa de Casos Graves (%)', 'Estado': 'Estado'},
                title='Porcentagem de Casos Graves por Estado'
            )
            st.plotly_chart(figuraGraves, use_container_width=True)

        st.subheader("Top 4 e Maranhão")
        estadosFoco = ['GO', 'MG', 'SP', 'TO', 'MA']
        dadosFoco = dadosAgrupados[dadosAgrupados['Estado'].isin(estadosFoco)].copy()
        dadosFoco['Estado'] = pd.Categorical(dadosFoco['Estado'], categories=estadosFoco, ordered=True)
        dadosFoco = dadosFoco.sort_values('Estado')

        figuraDupla = make_subplots(specs=[[{"secondary_y": True}]])
        figuraDupla.add_trace(
            go.Bar(
                x=dadosFoco['Estado'], 
                y=dadosFoco['totalCasos'], 
                name='Total de Casos',
                marker_color='#1f77b4',
                opacity=0.75
            ),
            secondary_y=False
        )
        figuraDupla.add_trace(
            go.Scatter(
                x=dadosFoco['Estado'], 
                y=dadosFoco['totalHospitalizacoes'], 
                name='Hospitalizações (Linha de Tendência)',
                mode='lines+markers',
                line=dict(color='#ff7f0e', width=3),
                marker=dict(size=10, symbol='diamond')
            ),
            secondary_y=True
        )

        figuraDupla.update_layout(
            title_text="Total de Casos x Total de Hospitalizações por Estado",
            hovermode="x unified",
            legend=dict(x=0.01, y=0.99, bgcolor='rgba(255,255,255,0.5)')
        )
        figuraDupla.update_xaxes(title_text="Estado")
        figuraDupla.update_yaxes(title_text="Total de Casos", secondary_y=False)
        figuraDupla.update_yaxes(title_text="Total de Hospitalizações", secondary_y=True)
        st.plotly_chart(figuraDupla, use_container_width=True)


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

       #

        st.header("Comparativo de Gravidade\n\n")
        st.subheader("Casos Graves e Óbitos por Estado (%)")

        dadosLongos = pd.melt(
            dadosFoco,
            id_vars=['Estado'],
            value_vars=['taxaCasosGraves', 'taxaObitos'],
            var_name='Metrica',
            value_name='Taxa (%)'
        )
        
        dadosLongos['Metrica'] = dadosLongos['Metrica'].replace({
            'taxaCasosGraves': '% de Casos Graves',
            'taxaObitos': '% de Óbitos'
        })

        figuraTaxaGraves = px.bar(
            dadosLongos,
            x='Estado',
            y='Taxa (%)',
            color='Metrica',
            labels={'Taxa (%)': 'Proporção em Relação aos Casos (%)', 'Estado': 'Estado', 'Metrica': 'Desfecho Crítico'},
            title='Taxa de Casos Graves e Óbitos (%) por Caso Registrado',
            color_discrete_map={
                'Taxa de Casos Graves (%)': '#d62728',
                'Taxa de Óbitos (%)': '#400000'         
            }
        )
        figuraTaxaGraves.update_layout(barmode='stack')
        st.plotly_chart(figuraTaxaGraves, use_container_width=True)

  
        st.markdown("**Tabelinha de Referência de Gravidade:**")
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
            "Estado", "Total de Casos", "Casos Graves", "% de Casos Graves", 
            "Óbitos", "% de Óbitos", "% de Gravidade Geral"
        ]
        st.dataframe(
            totalizadorGravidade.style.format({
                "Total de Casos": "{:,}",
                "Casos Graves": "{:,}",
                "% de Casos Graves": "{:.3f}%",
                "Óbitos": "{:,}",
                "% de Óbitos": "{:.3f}%",
                "% de Gravidade Geral": "{:.3f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

     
        st.subheader("Tabela Consolidada de Dados (Geral)")
        
        # Calcular totais e taxas consolidadas de todo o país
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
                "Taxa de Hospitalização (%)": "{:.2f}%",
                "Taxa de Casos Graves (%)": "{:.3f}%",
                "Taxa de Óbito (%)": "{:.3f}%"
            }),
            use_container_width=True,
            hide_index=True
        )


    with abaInterna2:
        st.subheader("Onde ocorreram mais internações e qual o perfil dos internados?")
        dadosHospitalizados = dadosLimpos[dadosLimpos['HOSPITALIZ'] == 1].copy()
        st.write(f"Total de pacientes hospitalizados analisados nesta seção: **{len(dadosHospitalizados):,}**")
        st.divider()

        st.subheader("1. Distribuição Geográfica das Internações")
        dadosRegiao = dadosHospitalizados['Regiao'].value_counts().reset_index()
        dadosRegiao.columns = ['Regiao', 'Internacoes']
        
        colReg, colEst = st.columns(2)
        with colReg:
            figuraPizzaRegiao = px.pie(dadosRegiao, values='Internacoes', names='Regiao', title='Internações por Região', hole=0.3)
            st.plotly_chart(figuraPizzaRegiao, use_container_width=True)
            
        with colEst:
            dadosEstadosHosp = dadosHospitalizados['Estado'].value_counts().reset_index()
            dadosEstadosHosp.columns = ['Estado', 'Internacoes']
            figuraTopEstados = px.bar(dadosEstadosHosp.head(10), x='Estado', y='Internacoes', title='Top 10 Estados com Mais Hospitalizações')
            st.plotly_chart(figuraTopEstados, use_container_width=True)

        st.divider()
        st.subheader("2. Perfil dos Pacientes Hospitalizados (Sexo e Raça/Cor)")
        
        dadosSexo = dadosHospitalizados.dropna(subset=['CS_SEXO']).copy()
        dadosSexo['Sexo'] = dadosSexo['CS_SEXO'].replace({'M': 'Masculino', 'F': 'Feminino'})
        contagemSexo = dadosSexo['Sexo'].value_counts().reset_index()
        contagemSexo.columns = ['Sexo', 'Internacoes']

        dadosRaca = dadosHospitalizados.dropna(subset=['CS_RACA']).copy()
        dadosRaca = dadosRaca[dadosRaca['CS_RACA'] != 9]
        dadosRaca['Raca'] = dadosRaca['CS_RACA'].replace({1: 'Branca', 2: 'Preta', 3: 'Amarela', 4: 'Parda', 5: 'Indígena'})
        contagemRaca = dadosRaca['Raca'].value_counts().reset_index()
        contagemRaca.columns = ['Raca/Cor', 'Internacoes']

        colSexo, colRaca = st.columns(2)
        with colSexo:
            figuraPizzaSexo = px.pie(contagemSexo, values='Internacoes', names='Sexo', title='Distribuição por Sexo (Hospitalizados)')
            st.plotly_chart(figuraPizzaSexo, use_container_width=True)
        with colRaca:
            figuraPizzaRaca = px.pie(contagemRaca, values='Internacoes', names='Raca/Cor', title='Distribuição por Raça/Cor (Hospitalizados)')
            st.plotly_chart(figuraPizzaRaca, use_container_width=True)