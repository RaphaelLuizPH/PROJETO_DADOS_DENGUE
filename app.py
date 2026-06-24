import pandas as pd
import numpy as np
import re
import streamlit as st
import helpers
from analysis import yasmin, severity_analysis, analise_dengue, natanael

dengue_df = pd.read_csv("data/DENGBR_26.csv", low_memory=False)
ibge = pd.read_csv("data/municipios.csv", encoding="utf-8-sig")


ibge = helpers.normalize(ibge)

peek = ibge[:1000]


bar = st.sidebar


tab = bar.selectbox("Selecione a aba", ["Óbitos e Hospitalizações", "Pacientes com Dengue", "Analise da Dengue",  "Análise de Risco"])



match tab:
    case "Pacientes com Dengue":
        yasmin.render(dengue_df)
    case "Óbitos e Hospitalizações":
         severity_analysis.render(dengue_df)
    case "Análise de Risco":
        natanael.render(dengue_df)
    case "Analise da Dengue":
       analise_dengue.render()




