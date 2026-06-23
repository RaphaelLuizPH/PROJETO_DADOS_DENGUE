import pandas as pd
import numpy as np
import re
import streamlit as st
import helpers
import analysis.yasmin
import analysis.severity_analysis
import analysis.natanael

dengue_df = pd.read_csv("data/DENGBR_26.csv", low_memory=False)
ibge = pd.read_csv("data/municipios.csv", encoding="utf-8-sig")


ibge = helpers.normalize(ibge)

peek = ibge[:1000]


bar = st.sidebar


tab = bar.selectbox("Selecione a aba", ["Óbitos e Hospitalizações", "Yasmin", "Análise de Risco"])



match tab:
    case "Yasmin":
        analysis.yasmin.render(dengue_df)
    case "Óbitos e Hospitalizações":
        analysis.severity_analysis.render(dengue_df)
    case "Análise de Risco":
        analysis.natanael.render(dengue_df)


