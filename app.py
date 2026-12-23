import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go  # Adicionado para o gráfico de rosca
import time  # Adicionado para forçar atualização do cache do Google
import re
import html
import unicodedata

# ==========================================
# 1. CONFIGURAÇÃO DA PÁGINA
# ==========================================
st.set_page_config(page_title="Logística", layout="wide", initial_sidebar_state="expanded")

# ==========================================
# 2. TELA DE LOGIN E SEGURANÇA
# ==========================================
# A senha agora é puxada de forma segura das configurações (secrets)
try:
    SENHA_ACESSO = st.secrets["senha_acesso"]
except KeyError:
    st.error("⚠️ Erro de configuração: A senha não foi encontrada nos secrets.")
    st.info("Lembre-se de criar o arquivo `.streamlit/secrets.toml` localmente ou configurar nos Secrets do painel Streamlit Cloud.")
    st.stop()

if "autenticado" not in st.session_state:
    st.session_state["autenticado"] = False

# Estilo global (CSS)
st.markdown("""
    <style>
    .stApp { background-color: #E3F2FD !important; }
    [data-testid="stAppViewContainer"] { background-color: #E3F2FD !important; }
    [data-testid="stSidebar"] { background-color: #BBDEFB !important; border-right: 1px solid #90CAF9; }
    h1, h2, h3, p, span, label { color: #1A237E !important; }

    .metric-container {
        position: relative;
        overflow: hidden;
        background: linear-gradient(180deg, #FFFFFF 0%, #FCFDFF 100%) !important;
        padding: 18px 17px 16px 17px;
        border-radius: 13px;
        border: 1px solid #D7E0EA;
        box-shadow: 0 4px 13px rgba(26, 35, 126, 0.065);
        min-height: 170px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        margin-bottom: 8px;
    }

    .metric-container::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: #1A237E;
    }

    .metric-label {
        color: #60758A !important;
        font-size: 13px;
        letter-spacing: .20px;
        font-weight: 750;
        text-transform: uppercase;
        min-height: 32px;
        display: flex;
        align-items: center;
    }

    .metric-value {
        color: #14206F !important;
        font-size: 22px;
        font-weight: 750;
        min-height: 36px;
        display: flex;
        align-items: center;
        letter-spacing: -.25px;
    }

    .metric-subtext {
        color: #455A64 !important;
        font-size: 12px;
        font-weight: 500;
        min-height: 29px;
        display: block;
        line-height: 1.4;
        margin-top: 6px;
        padding-top: 7px;
        border-top: 1px solid #EEF2F6;
    }

    .trend-container {
        min-height: 18px;
        display: flex;
        align-items: center;
        margin-top: 4px;
    }

    .radar-card {
        background: #FFFFFF;
        border: 1px solid #DCE4EC;
        border-left: 4px solid #1A237E;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        box-shadow: 0 3px 10px rgba(26, 35, 126, 0.05);
        color: #263238 !important;
        font-size: 14.5px;
        line-height: 1.5;
    }
    .radar-card.warning { border-left-color: #F57C00; }
    .radar-card.critical { border-left-color: #D32F2F; }
    .radar-card.ok { border-left-color: #2E7D32; }

    /* Semáforo Gerencial — Visão Executiva */
    .semaforo-wrap{
        display:grid;
        grid-template-columns:repeat(5,minmax(0,1fr));
        gap:10px;
        margin:4px 0 34px 0;
    }
    .semaforo-card{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:11px;
        padding:18px 20px;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
        min-height:158px;
        position:relative;
        overflow:hidden;
    }
    .semaforo-card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;background:#90A4AE;}
    .semaforo-card.ok::before{background:#2E7D32;}
    .semaforo-card.warning::before{background:#F9A825;}
    .semaforo-card.critical::before{background:#D32F2F;}
    .semaforo-card.na::before{background:#90A4AE;}
    .semaforo-top{display:flex;align-items:center;justify-content:space-between;gap:8px;}
    .semaforo-label{color:#455A64 !important;font-size:13px;font-weight:850;text-transform:uppercase;letter-spacing:.25px;}
    .semaforo-dot{width:12px;height:12px;border-radius:50%;background:#90A4AE;box-shadow:0 0 0 3px rgba(144,164,174,.14);flex:0 0 auto;}
    .semaforo-card.ok .semaforo-dot{background:#2E7D32;box-shadow:0 0 0 3px rgba(46,125,50,.13);}
    .semaforo-card.warning .semaforo-dot{background:#F9A825;box-shadow:0 0 0 3px rgba(249,168,37,.14);}
    .semaforo-card.critical .semaforo-dot{background:#D32F2F;box-shadow:0 0 0 3px rgba(211,47,47,.12);}
    .semaforo-status{color:#14206F !important;font-size:15px;font-weight:850;margin-top:10px;}
    .semaforo-detail{
        color:#607D8B !important;
        font-size:12.5px;
        font-weight:550;
        line-height:1.45;
        margin-top:12px;
    }
    .semaforo-cost-label{
        display:block;
        color:#60758A !important;
        font-size:11px;
        font-weight:750;
        text-transform:uppercase;
        letter-spacing:.2px;
        margin-bottom:3px;
    }
    .semaforo-cost{
        display:block;
        color:#14206F !important;
        font-size:20px;
        font-weight:900;
        line-height:1.15;
        margin-bottom:8px;
        white-space:nowrap;
    }
    .semaforo-progress-text{
        display:block;
        color:#607D8B !important;
        font-size:12.5px;
        font-weight:600;
        line-height:1.4;
    }
    @media (max-width:1200px){.semaforo-wrap{grid-template-columns:repeat(2,minmax(0,1fr));}}

    /* Reincidência de Manutenção — Visão Executiva */
    .rec-wrap{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin:4px 0 26px 0;}
    .rec-card{background:#FFFFFF;border:1px solid #E3EAF1;border-left:4px solid #F57C00;border-radius:9px;padding:12px 13px;box-shadow:0 1px 3px rgba(0,0,0,.04);}
    .rec-placa{font-size:14px;font-weight:800;color:#163A5F;margin-bottom:4px;}
    .rec-meses{font-size:13px;font-weight:700;color:#D66A00;margin-bottom:8px;}
    .rec-valor{font-size:17px;font-weight:800;color:#263238;line-height:1.1;}
    .rec-label{font-size:11.5px;color:#78909C;margin-top:3px;}
    @media(max-width:1000px){.rec-wrap{grid-template-columns:repeat(2,minmax(0,1fr));}}

    /* Padronização visual — aba Manutenção */
    .manut-section-title{
        color:#1A237E !important;
        font-size:21px;
        font-weight:800;
        line-height:1.2;
        margin:8px 0 16px 0;
    }
    .manut-subsection-title{
        color:#1A237E !important;
        font-size:17px;
        font-weight:800;
        line-height:1.25;
        margin:8px 0 12px 0;
    }
    .manut-block-spacer{height:12px;}
    .manut-divider{border-top:1px solid #DCE4EC;margin:12px 0 18px 0;}
    .manut-divider-tight{border-top:1px solid #DCE4EC;margin:6px 0 14px 0;}

    .chart-title { height: 50px; display: flex; align-items: center; font-size: 18px; font-weight: 700; color: #1A237E !important; text-align: left; margin-bottom: 5px; }

    /* Padronização fina — Visão Executiva */
    .exec-section-title{
        min-height:42px;
        display:flex;
        align-items:center;
        font-size:18px;
        font-weight:750;
        color:#1A237E !important;
        text-align:left;
        margin:0 0 5px 0;
    }
    .exec-section-title.compact{min-height:auto;margin:0 0 8px 0;}
    .exec-section-subtitle{
        color:#607D8B !important;
        font-size:12.5px;
        font-weight:600;
        line-height:1.4;
        margin:0 0 12px 0;
    }
    .exec-divider{border-top:1px solid #DCE4EC;margin:22px 0 18px 0;}

    /* Ajuste fino — Destaques da Frota / Visão Executiva */
    .exec-list{
        border-radius:12px;
        overflow:hidden;
    }
    .exec-row{
        min-height:44px;
        padding:10px 13px;
        align-items:center;
        column-gap:10px;
    }
    .exec-name{
        font-size:13px !important;
        line-height:1.3;
        font-weight:750;
    }
    .exec-money{
        font-size:13px !important;
        line-height:1.3;
        font-weight:800;
        white-space:nowrap;
    }
    .exec-muted{
        font-size:12.5px !important;
        line-height:1.3;
    }


    /* Destaques da Frota — cards executivos */
    .fleet-highlight-list{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:12px;
        overflow:hidden;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
    }
    .fleet-highlight-row{
        display:grid;
        grid-template-columns:42px minmax(150px,1.15fr) minmax(190px,1.55fr) minmax(120px,.9fr);
        align-items:center;
        gap:10px;
        padding:12px 14px;
        border-bottom:1px solid #EEF2F6;
        background:#FFFFFF;
    }
    .fleet-highlight-row:last-child{border-bottom:none;}
    .fleet-highlight-row:hover{background:#FAFCFF;}
    .fleet-pos{
        color:#78909C !important;
        font-size:12.5px;
        font-weight:850;
    }
    .fleet-plate{
        color:#14206F !important;
        font-size:14px;
        font-weight:850;
        letter-spacing:.15px;
    }
    .fleet-unit{
        color:#607D8B !important;
        font-size:12px;
        font-weight:650;
        line-height:1.3;
        white-space:normal;
    }
    .fleet-value{
        color:#14206F !important;
        font-size:14px;
        font-weight:850;
        text-align:right;
        white-space:nowrap;
    }

    /* Padronização fina — Raio-X da Base */
    .rx-page-subtitle{
        color:#607D8B !important;
        font-size:13px;
        font-weight:600;
        line-height:1.45;
        margin:4px 0 16px 0;
    }
    .rx-section-title{
        min-height:42px;
        display:flex;
        align-items:center;
        font-size:18px;
        font-weight:700;
        color:#1A237E !important;
        margin:0 0 5px 0;
    }
    .rx-section-note{
        color:#607D8B !important;
        font-size:12.5px;
        font-weight:500;
        line-height:1.45;
        margin:0 0 12px 0;
    }
    .rx-divider{border-top:1px solid #DCE4EC;margin:18px 0 14px 0;}
    .rx-block-spacer{height:18px;}
    .rx-download-spacer{height:26px;}

    /* ==========================================
       ESTILO DAS ABAS (TABS COMO BOTÕES PROPORCIONAIS)
       ========================================== */
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }

    div[data-testid="stTabs"] [role="tablist"] {
        display: flex !important;
        flex-wrap: wrap !important;
        justify-content: center !important;
        gap: 12px !important;
        padding-bottom: 15px !important;
    }

    div[data-testid="stTabs"] [role="tab"] {
        flex: 0 0 calc(25% - 9px) !important;
        width: calc(25% - 9px) !important;
        min-width: 0 !important;
        max-width: calc(25% - 9px) !important;
        background-color: #FFFFFF !important;
        border: 1px solid #CFD8DC !important;
        border-radius: 8px !important;
        padding: 10px 8px !important;
        margin: 0 !important;
        min-height: 48px !important;
        height: auto !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        transition: all 0.3s ease !important;
    }

    div[data-testid="stTabs"] [role="tab"] p {
        color: #1A237E !important; 
        font-weight: 700 !important; 
        font-size: 14px !important;
        margin: 0 !important;
        white-space: normal !important;
        text-align: center !important;
        line-height: 1.2 !important;
    }

    div[data-testid="stTabs"] [role="tab"]:hover {
        background-color: #F0F4F8 !important;
        border-color: #90CAF9 !important;
        transform: translateY(-2px);
    }

    div[data-testid="stTabs"] [role="tab"][aria-selected="true"] { 
        background-color: #1A237E !important; 
        border-color: #1A237E !important; 
        box-shadow: 0px 4px 10px rgba(26, 35, 126, 0.2) !important;
    }

    div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { 
        color: #FFFFFF !important; 
    }
    /* ========================================== */

    .trend-up { color: #D32F2F !important; font-size: 13px; font-weight: bold; }
    .trend-down { color: #388E3C !important; font-size: 13px; font-weight: bold; }
    .progress-bg { background-color: #E0E0E0; border-radius: 10px; width: 100%; height: 8px; margin-top: 10px; }
    .progress-fill { height: 8px; border-radius: 10px; }
    .bg-normal { background-color: #F57C00; } 
    .bg-alert { background-color: #D32F2F !important; } 
    
    .raiox-container { display: flex; flex-wrap: wrap; background-color: #FFFFFF !important; padding: 20px; border-radius: 12px; border: 1px solid #CFD8DC; box-shadow: 0px 2px 8px rgba(0,0,0,0.05); margin-bottom: 20px; gap: 10px; }
    .raiox-item { flex: 1; min-width: 130px; text-align: center; border-right: 1px solid #E0E0E0; }
    .raiox-item:last-child { border-right: none; }
    .raiox-label { color: #546E7A !important; font-size: 13px; font-weight: 700; text-transform: uppercase; }
    .raiox-value { color: #1A237E !important; font-size: 20px; font-weight: 800; margin-top: 5px; }
    
    .stDownloadButton button {
        background-color:#FFFFFF !important;
        color:#1A237E !important;
        font-weight:700 !important;
        border:1px solid #D7DFE8 !important;
        border-radius:8px !important;
        min-height:38px !important;
        box-shadow:0 2px 6px rgba(26,35,126,.04) !important;
    }
    .stDownloadButton button p,
    .stDownloadButton button span { color:#1A237E !important; }
    .stDownloadButton button:hover {
        background-color:#F5F7FB !important;
        border-color:#B8C5D3 !important;
        color:#1A237E !important;
    }
    
    .inst-card{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:13px;
        padding:16px 18px 17px 18px;
        margin:10px 0;
        box-shadow:0 3px 10px rgba(26,35,126,.045);
    }
    .inst-head{
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:12px;
        margin-bottom:13px;
        padding-bottom:10px;
        border-bottom:1px solid #EEF2F6;
    }
    .inst-name{
        color:#14206F !important;
        font-size:17px;
        font-weight:850;
        margin:0;
    }
    /* Comparativo: 4 indicadores financeiros + 4 indicadores de frota. */
    .inst-grid{
        display:grid;
        grid-template-columns:repeat(4,minmax(0,1fr));
        grid-auto-rows:1fr;
        align-items:stretch;
        gap:10px;
    }
    .inst-item{
        background:#FAFCFF;
        border:1px solid #EEF2F6;
        border-radius:9px;
        padding:12px;
        min-height:84px;
        box-sizing:border-box;
        min-width:0;
        display:flex;
        flex-direction:column;
        justify-content:flex-start;
    }
    .inst-lbl{
        color:#60758A !important;
        font-size:12.5px;
        font-weight:800;
        text-transform:uppercase;
        line-height:1.25;
        min-height:2.5em;
        display:flex;
        align-items:center;
    }
    .inst-val{
        color:#14206F !important;
        font-size:16px;
        font-weight:850;
        margin-top:6px;
        line-height:1.2;
        white-space:normal;
        overflow-wrap:anywhere;
    }
    .inst-progress-wrap{
        margin-top:13px;
        padding-top:11px;
        border-top:1px solid #EEF2F6;
    }
    .inst-progress-head{
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:12px;
        margin-bottom:7px;
    }
    .inst-progress-title{
        color:#60758A !important;
        font-size:11.5px;
        font-weight:800;
    }
    .inst-progress-value{
        color:#14206F !important;
        font-size:13px;
        font-weight:850;
    }
    .inst-progress{
        height:8px;
        background:#EDF1F5;
        border-radius:10px;
        overflow:hidden;
    }
    .inst-progress div{
        height:100%;
        border-radius:10px;
    }
    .inst-progress-caption{
        color:#78909C !important;
        font-size:10.5px;
        font-weight:650;
        margin-top:6px;
    }
    @media(max-width:760px){
        .inst-grid{grid-template-columns:repeat(2,minmax(0,1fr));}
        .inst-val{white-space:normal;overflow-wrap:anywhere;}
    }
    .exec-list{background:#fff;border:1px solid #DCE4EC;border-radius:12px;overflow:hidden;box-shadow:0 3px 10px rgba(26,35,126,.04)}
    .exec-row{display:grid;grid-template-columns:minmax(170px,2.1fr) .72fr 1fr 1.15fr .9fr;align-items:center;gap:10px;padding:10px 12px;border-bottom:1px solid #EEF2F6}
    .exec-row:last-child{border-bottom:none}.exec-row:hover{background:#FAFCFF}
    .exec-name{color:#263238;font-size:11.5px;font-weight:750}.exec-muted{color:#607D8B;font-size:10.5px;text-align:right}
    .exec-money{color:#14206F;font-size:11.5px;font-weight:750;text-align:right}.exec-badge{justify-self:end;background:#F2F5FA;color:#14206F;border:1px solid #E0E6EF;border-radius:999px;padding:4px 7px;font-size:10px;font-weight:750}
    .exec-inst{color:#607D8B;font-size:8.5px;font-weight:800;margin-left:5px;background:#F3F6F9;border-radius:999px;padding:2px 5px}
    .odonto-list .exec-row{grid-template-columns:minmax(210px,2.3fr) .55fr .75fr 1fr 1fr 1.05fr .8fr}

    .rx-list{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:12px;
        overflow:hidden;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
    }
    .rx-header{
        display:grid;
        grid-template-columns:minmax(190px,2.15fr) .75fr 1fr 1.2fr .9fr;
        align-items:center;
        gap:10px;
        padding:10px 14px 8px 14px;
        background:#F9FBFD;
        border-bottom:1px solid #E7EDF3;
        color:#607D8B !important;
        font-size:12.5px;
        font-weight:800;
        text-transform:uppercase;
        letter-spacing:.35px;
    }
    .rx-row{
        display:grid;
        grid-template-columns:minmax(190px,2.15fr) .75fr 1fr 1.2fr .9fr;
        align-items:center;
        gap:10px;
        padding:12px 14px;
        border-bottom:1px solid #EEF2F6;
    }
    .rx-row:last-child{border-bottom:none}
    .rx-row:hover{background:#FAFCFF}
    .rx-name{color:#17206A !important;font-size:14.5px;font-weight:800}
    .rx-ativos{color:#2E7D32 !important;font-size:13.5px;font-weight:800;text-align:right;white-space:nowrap}
    .rx-km{color:#1976D2 !important;font-size:13.5px;font-weight:800;text-align:right;white-space:nowrap}
    .rx-money{color:#14206F !important;font-size:13.5px;font-weight:850;text-align:right;white-space:nowrap}
    .rx-badge{justify-self:end;background:#F2F5FA;color:#14206F !important;border:1px solid #E0E6EF;border-radius:999px;padding:5px 9px;font-size:13px;font-weight:800;white-space:nowrap}
    .rx-inst{color:#607D8B !important;font-size:8.5px;font-weight:800;margin-left:5px;background:#F3F6F9;border-radius:999px;padding:2px 5px}


    /* Padronização ampliada dos títulos dos cards em todo o dashboard */
    .metric-label,
    .semaforo-label,
    .raiox-label,
    .inst-lbl,
    .odonto-kpi-label,
    .rx-header,
    .km-table-header,
    .frota-table-header,
    .ipva-table-header {
        font-size:13px !important;
    }

    /* Revisão final de consistência */
    .final-download-gap{height:10px;}

    /* Acabamento visual — Gestão de Quilometragem */
    .km-section-subtitle{
        color:#607D8B !important;
        font-size:13px;
        font-weight:500;
        margin-top:-5px;
        margin-bottom:18px;
    }
    .km-divider{
        height:1px;
        background:#DCE4EC;
        margin:20px 0 22px 0;
    }
    .km-map-download-space{height:6px;}

    /* Tabela executiva da aba Gestão de Quilometragem */
    .km-table-list{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:12px;
        overflow:hidden;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
    }
    .km-table-scroll{max-height:550px;overflow-y:auto;}
    .km-table-header, .km-table-row{
        display:grid;
        grid-template-columns:.72fr 1.02fr 1.62fr;
        align-items:center;
        gap:10px;
        padding:12px 12px;
    }
    .km-table-header{
        background:#1A237E;
        color:#FFFFFF !important;
        font-size:14px;
        font-weight:800;
        text-transform:uppercase;
        letter-spacing:.25px;
        position:sticky;
        top:0;
        z-index:2;
    }
    .km-table-header div{color:#FFFFFF !important;}
    .km-table-row{border-bottom:1px solid #EEF2F6;background:#FFFFFF;}
    .km-table-row:last-child{border-bottom:none;}
    .km-table-row:hover{background:#FAFCFF;}
    .km-table-placa{color:#17206A !important;font-size:14.5px;font-weight:800;}
    .km-table-km{color:#1976D2 !important;font-size:14.5px;font-weight:800;text-align:right;white-space:nowrap;}
    .km-table-base{color:#263238 !important;font-size:14.5px;font-weight:650;}

    /* Acabamento visual — Frota, IPVA & Doc */
    .frota-subtitle{color:#607D8B !important;font-size:12.5px;font-weight:550;line-height:1.45;margin:-3px 0 16px 0;}
    .frota-section-gap{height:10px;}
    .frota-relacao-heading .manut-section-title{margin:8px 0 6px 0;}
    .frota-relacao-heading .frota-subtitle{margin:0 0 8px 0;}
    .frota-divider{border-top:1px solid #DCE4EC;margin:18px 0 18px 0;}
    .ipva-resumo{color:#455A64 !important;font-size:12.5px;font-weight:600;line-height:1.45;margin:5px 0 12px 0;}

    /* Relação da Frota — padrão visual executivo */
    .frota-table-list{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:12px;
        overflow:hidden;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
    }
    .frota-table-scroll{max-height:600px;overflow:auto;}
    /* Grade única: cabeçalho, categorias e registros usam exatamente as mesmas colunas. */
    .frota-table-header, .frota-table-row, .frota-table-category{
        display:grid;
        grid-template-columns:minmax(0,1.30fr) minmax(0,.72fr) minmax(0,1.50fr) minmax(0,1.55fr) minmax(0,1.28fr) minmax(0,.75fr);
        align-items:center;
        column-gap:10px;
        padding:9px 12px;
        min-width:960px;
        min-height:41px;
        box-sizing:border-box;
        line-height:1.35;
    }
    .frota-table-header > div, .frota-table-row > div, .frota-table-category > div{
        min-width:0;
        overflow-wrap:anywhere;
    }
    .frota-table-header > div:last-child{text-align:center;}
    .frota-table-header{
        background:#1A237E;
        color:#FFFFFF !important;
        font-size:13px;
        font-weight:800;
        text-transform:uppercase;
        letter-spacing:.3px;
        position:sticky;
        top:0;
        z-index:3;
    }
    .frota-table-header div{color:#FFFFFF !important;}
    .frota-table-row{
        border-bottom:1px solid #EEF2F6;
        background:#FFFFFF;
        min-height:41px;
    }
    .frota-table-row:last-child{border-bottom:none;}
    .frota-table-row:hover{background:#FAFCFF;}
    .frota-table-placa{color:#17206A !important;font-size:13.5px;font-weight:800;}
    .frota-table-inst{color:#455A64 !important;font-size:13px;font-weight:750;}
    .frota-table-base{color:#455A64 !important;font-size:13px;font-weight:650;}
    .frota-table-modelo{color:#263238 !important;font-size:13px;font-weight:650;}
    .frota-table-motorista{color:#263238 !important;font-size:13px;font-weight:650;}
    .frota-table-ano{color:#14206F !important;font-size:13px;font-weight:800;text-align:center;}
    .frota-table-category{
        background:#F2F5FA;
        border-top:1px solid #DCE4EC;
        border-bottom:1px solid #DCE4EC;
    }
    .frota-table-header + .frota-table-category{border-top:none;}
    .frota-table-category-name{color:#14206F !important;font-size:13px;font-weight:850;text-transform:uppercase;letter-spacing:.25px;}
    .frota-table-category-inst{color:#607D8B !important;font-size:12.5px;font-weight:800;}

    .odonto-summary{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin:6px 0 26px 0}
    .odonto-kpi{background:#FFFFFF;border:1px solid #DCE4EC;border-radius:11px;padding:12px 11px;box-shadow:0 3px 10px rgba(26,35,126,.04);min-height:88px}
    .odonto-kpi-label{color:#60758A !important;font-size:13px;font-weight:800;text-transform:uppercase;line-height:1.25;min-height:27px}
    .odonto-kpi-value{color:#14206F !important;font-size:21px;font-weight:800;margin-top:6px;white-space:nowrap}
    .odonto-kpi-sub{color:#607D8B !important;font-size:11.5px;margin-top:4px}
    @media (max-width: 1100px){.odonto-summary{grid-template-columns:repeat(3,minmax(0,1fr));}}

    /* Tabela executiva de IPVA - Atualizado para manter 13px e mesmo peso da Frota */
    .ipva-table-list{background:#FFFFFF;border:1px solid #DCE4EC;border-radius:12px;overflow:hidden;box-shadow:0 3px 10px rgba(26,35,126,.04);margin-top:6px}
    .ipva-table-header,.ipva-table-row{display:grid;grid-template-columns:.8fr .72fr .72fr 2fr .9fr 1fr .7fr .95fr;align-items:center}
    .ipva-table-header{background:#1A237E;color:#FFFFFF !important;font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.3px}
    .ipva-table-header>div{padding:11px 10px;border-right:1px solid rgba(255,255,255,.28);color:#FFFFFF !important}
    .ipva-table-header>div:last-child{border-right:none;text-align:right}
    .ipva-table-scroll{max-height:470px;overflow-y:auto;overflow-x:auto}
    .ipva-table-row{min-width:980px;border-bottom:1px solid #E7EDF3;color:#263238 !important;font-size:13px}
    .ipva-table-row:last-child{border-bottom:none}.ipva-table-row:hover{background:#FAFCFF}
    .ipva-table-row>div{padding:9px 10px;border-right:1px solid #EEF2F6;color:#263238 !important; font-size:13px; font-weight:650;}
    .ipva-table-row>div:last-child{border-right:none}
    .ipva-center{text-align:center}
    .ipva-money{text-align:right;color:#14206F !important;font-size:13px !important;font-weight:800 !important;}
    .ipva-placa{font-size:13.5px !important;font-weight:800 !important;color:#14206F !important;}

    .attention-summary{
        display:grid;
        grid-template-columns:repeat(3,minmax(0,1fr));
        gap:10px;
        margin:6px 0 14px 0;
    }
    .attention-summary-card{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:10px;
        padding:11px 13px;
        box-shadow:0 2px 7px rgba(26,35,126,.035);
    }
    .attention-summary-label{
        color:#60758A !important;
        font-size:11px;
        font-weight:800;
        text-transform:uppercase;
        margin-bottom:4px;
    }
    .attention-summary-value{
        color:#14206F !important;
        font-size:18px;
        font-weight:850;
    }

    .attention-list{
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:12px;
        overflow:hidden;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
    }
    .attention-row{
        display:grid;
        grid-template-columns:54px minmax(110px,.8fr) minmax(135px,1fr) minmax(120px,.9fr) minmax(110px,.8fr) minmax(230px,1.7fr);
        align-items:center;
        gap:10px;
        padding:12px 14px;
        border-bottom:1px solid #EEF2F6;
        background:#FFFFFF;
    }
    .attention-row:last-child{border-bottom:none;}
    .attention-row:hover{background:#FAFCFF;}

    .attention-rank{
        color:#78909C !important;
        font-size:12px;
        font-weight:850;
    }
    .attention-plate{
        color:#14206F !important;
        font-size:14px;
        font-weight:850;
    }
    .attention-value{
        color:#263238 !important;
        font-size:12.5px;
        font-weight:750;
        white-space:nowrap;
    }
    .attention-value strong{
        color:#14206F !important;
        font-size:13.5px;
        font-weight:850;
    }
    .attention-signals{
        display:flex;
        flex-wrap:wrap;
        gap:5px;
        align-items:center;
    }
    .attention-badge{
        display:inline-block;
        border-radius:999px;
        padding:4px 7px;
        font-size:10.5px;
        font-weight:800;
        line-height:1.1;
        white-space:nowrap;
        border:1px solid #E0E6EF;
        background:#F5F7FA;
        color:#455A64 !important;
    }
    .attention-badge.cost{background:#FFF3E0;border-color:#FFE0B2;color:#C05A00 !important;}
    .attention-badge.cpk{background:#FCE8E8;border-color:#F7C5C5;color:#B3261E !important;}
    .attention-badge.rec{background:#FFF8E1;border-color:#FFE7A3;color:#8A6500 !important;}
    .attention-priority{
        display:inline-block;
        border-radius:999px;
        padding:4px 8px;
        font-size:10.5px;
        font-weight:850;
        white-space:nowrap;
    }
    .attention-priority.high{background:#FDECEC;color:#B3261E !important;}
    .attention-priority.medium{background:#FFF4E5;color:#B85A00 !important;}

    .vs-alta { color:#D32F2F !important; font-weight:800 !important; }
    .vs-baixa { color:#2E7D32 !important; font-weight:800 !important; }
    .vs-neutro { color:#607D8B !important; font-weight:800 !important; }

    @media(max-width:1200px){
        .attention-row{
            grid-template-columns:46px minmax(100px,.8fr) minmax(125px,1fr) minmax(105px,.8fr) minmax(210px,1.5fr);
        }
        .attention-row .attention-km-col{display:none;}
    }

    /* ==========================================
       TABELAS RAIO-X DA BASE - PADRÃO EXECUTIVO
       ========================================== */
    .rx-table-card{
        width:100%;
        background:#FFFFFF;
        border:1px solid #DCE4EC;
        border-radius:10px;
        overflow:hidden;
        box-shadow:0 3px 10px rgba(26,35,126,.04);
    }
    .rx-table-scroll{width:100%;overflow-x:auto;overflow-y:auto;}
    .rx-table{
        width:100%;
        border-collapse:collapse;
        table-layout:auto;
        background:#FFFFFF;
        color:#263238;
        font-size:14px;
    }
    .rx-table th{
        background:#1A237E;
        color:#FFFFFF !important;
        font-size:14px;
        font-weight:800;
        padding:11px 12px;
        border-right:1px solid rgba(255,255,255,.28);
        text-align:left;
        white-space:nowrap;
        position:sticky;
        top:0;
        z-index:2;
    }
    .rx-table th:last-child{border-right:none;}
    .rx-table td{
        color:#263238 !important;
        font-size:14px;
        font-weight:550;
        padding:10px 12px;
        border-right:1px solid #E7EDF3;
        border-bottom:1px solid #E7EDF3;
        white-space:nowrap;
        vertical-align:middle;
    }
    .rx-table tr:last-child td{border-bottom:none;}
    .rx-table td:last-child{border-right:none;}
    .rx-table tbody tr:hover td{background:#FAFCFF;}
    .rx-table .rx-left{text-align:left;}
    .rx-table .rx-num{text-align:right;}
    .rx-table .rx-total{color:#14206F !important;font-weight:800;}
    .rx-table .rx-placa{font-weight:750;color:#14206F !important;}
    .rx-table .rx-var{text-align:center;font-weight:800;}
    .rx-table .rx-var-alta{color:#C62828 !important;}
    .rx-table .rx-var-baixa{color:#2E7D32 !important;}
    .rx-table .rx-var-neutra{color:#607D8B !important;}
    .rx-table-resumo{min-width:850px;}
    .rx-detail-scroll{max-height:455px;}
    .rx-table-detalhe{min-width:max-content;}
    .rx-table-detalhe th:first-child,
    .rx-table-detalhe td:first-child{
        position:sticky;
        left:0;
        z-index:1;
        background:#FFFFFF;
        box-shadow:1px 0 0 #DCE4EC;
    }
    .rx-table-detalhe thead th:first-child{
        z-index:3;
        background:#1A237E;
    }

    /* ==========================================================
       PADRONIZAÇÃO TIPOGRÁFICA GLOBAL — REVISÃO FINAL
       Hierarquia:
       21px = título principal da seção/aba
       18px = título de bloco/gráfico/subseção
       13px = subtítulo/apoio e títulos de cards
       ========================================================== */

    /* Família tipográfica única no painel */
    .stApp,
    .stApp button,
    .stApp input,
    .stApp textarea,
    .stApp select,
    .stApp label {
        font-family: Arial, sans-serif !important;
    }
    .js-plotly-plot text {
        font-family: Arial, sans-serif !important;
    }

    /* NÍVEL 1 — títulos principais das abas/seções */
    .manut-section-title {
        font-size:21px !important;
        font-weight:800 !important;
        line-height:1.2 !important;
    }

    /* NÍVEL 2 — títulos de blocos, gráficos e subseções */
    .exec-section-title,
    .chart-title,
    .rx-section-title,
    .manut-subsection-title {
        font-size:18px !important;
        font-weight:800 !important;
        line-height:1.25 !important;
    }

    /* Mantém versões compactas com a mesma tipografia, mudando só o espaçamento */
    .exec-section-title.compact {
        font-size:18px !important;
        font-weight:800 !important;
    }

    /* NÍVEL 3 — subtítulos e textos de apoio abaixo de títulos */
    .exec-section-subtitle,
    .rx-page-subtitle,
    .rx-section-note,
    .km-section-subtitle,
    .frota-subtitle {
        font-size:13px !important;
        font-weight:600 !important;
        line-height:1.45 !important;
    }

    /* Títulos/rótulos dos cards */
    .metric-label,
    .semaforo-label,
    .inst-lbl,
    .raiox-label,
    .attention-summary-label,
    .odonto-kpi-label {
        font-size:13px !important;
        font-weight:800 !important;
        line-height:1.25 !important;
    }

    /* Textos auxiliares dos cards */
    .metric-subtext,
    .odonto-kpi-sub {
        font-size:12px !important;
        font-weight:550 !important;
        line-height:1.4 !important;
    }

    /* Abas de navegação */
    div[data-testid="stTabs"] [role="tab"] p {
        font-family:Arial, sans-serif !important;
        font-size:14px !important;
        font-weight:700 !important;
        line-height:1.2 !important;
    }



    /* Saúde da Frota — Visão Executiva */
    .health-summary{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:6px 0 16px 0;}
    .health-card{background:#FFFFFF;border:1px solid #DCE4EC;border-radius:11px;padding:14px 15px;box-shadow:0 3px 10px rgba(26,35,126,.04);position:relative;overflow:hidden;min-height:94px;}
    .health-card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;background:#90A4AE;}
    .health-card.ok::before{background:#2E7D32;}.health-card.warning::before{background:#F9A825;}.health-card.priority::before{background:#D32F2F;}
    .health-label{color:#60758A !important;font-size:12.5px;font-weight:800;text-transform:uppercase;letter-spacing:.2px;}
    .health-value{color:#14206F !important;font-size:24px;font-weight:900;line-height:1.1;margin-top:7px;}
    .health-note{color:#607D8B !important;font-size:11.5px;font-weight:600;line-height:1.35;margin-top:5px;}
    .health-list{background:#FFFFFF;border:1px solid #DCE4EC;border-radius:12px;overflow:hidden;box-shadow:0 3px 10px rgba(26,35,126,.04);}
    .health-scroll{max-height:360px;overflow-y:auto;overflow-x:hidden;}
    .health-header,.health-row{display:grid;grid-template-columns:.82fr 1.35fr .82fr .70fr 1.02fr .82fr .78fr 1.28fr;align-items:center;gap:10px;padding:11px 13px;}
    .health-header{background:#1A237E;color:#FFFFFF !important;font-size:12.5px;font-weight:800;text-transform:uppercase;letter-spacing:.25px;position:sticky;top:0;z-index:3;}
    .health-header div{color:#FFFFFF !important;}.health-row{border-bottom:1px solid #EEF2F6;background:#FFFFFF;}.health-row:last-child{border-bottom:none;}.health-row:hover{background:#FAFCFF;}
    .health-plate{color:#14206F !important;font-size:14px;font-weight:850;}.health-unit{color:#455A64 !important;font-size:13px;font-weight:650;line-height:1.25;}
    .health-num{color:#263238 !important;font-size:13.5px;font-weight:750;text-align:right;white-space:nowrap;}
    .health-status{justify-self:end;border-radius:999px;padding:5px 8px;font-size:10.5px;font-weight:850;white-space:nowrap;}
    .health-status.ok{background:#E8F5E9;color:#2E7D32 !important;}.health-status.warning{background:#FFF8E1;color:#8A6500 !important;}.health-status.priority{background:#FDECEC;color:#B3261E !important;}.health-status.nodata{background:#ECEFF1;color:#607D8B !important;}
    @media(max-width:1200px){.health-header,.health-row{grid-template-columns:.82fr 1.30fr .80fr .68fr 1fr .78fr .74fr 1.20fr;}}

</style>
""", unsafe_allow_html=True)

if not st.session_state["autenticado"]:
    # A barra de filtros só aparece depois da autenticação.
    st.markdown("""
        <style>
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"] { display:none !important; }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("""
        <div style="background-color: white; padding: 40px; border-radius: 15px; box-shadow: 0px 4px 15px rgba(0,0,0,0.1); text-align: center;">
            <h2 style="color: #1A237E; margin-bottom: 5px;">🏢 LOGÍSTICA</h2>
            <p style="color: #546E7A; margin-bottom: 30px;">Acesso Restrito</p>
        """, unsafe_allow_html=True)
        
        senha_digitada = st.text_input("🔑 Digite a senha para acessar:", type="password")
        
        if st.button("Desbloquear Painel", use_container_width=True):
            if senha_digitada == SENHA_ACESSO:
                st.session_state["autenticado"] = True
                st.rerun()
            else:
                st.error("Senha incorreta. Tente novamente.")
                
        st.markdown("</div>", unsafe_allow_html=True)

else:
    # Layout com filtros laterais nativos e área principal responsiva.
    st.markdown(
        """
        <style>
        /* Sidebar recolhível: não substitui nem oculta os controles nativos do Streamlit. */
        @media (min-width: 769px) {
            [data-testid="stSidebar"][aria-expanded="true"] {
                width: 240px !important;
                min-width: 240px !important;
                max-width: 240px !important;
            }
        }
        [data-testid="stSidebar"] {
            background: #F4F8FD !important;
            border-right: 1px solid #D7E0EA !important;
        }
        [data-testid="stSidebarUserContent"] {
            padding: 1rem .9rem 1.25rem !important;
        }
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: .8rem;
        }
        :is([data-testid="stMainBlockContainer"], .main .block-container) {
            width: 100% !important;
            max-width: 100% !important;
            padding-left: clamp(1rem, 2vw, 2rem) !important;
            padding-right: clamp(1rem, 2vw, 2rem) !important;
            padding-top: 2.5rem !important;
            padding-bottom: 2rem !important;
            box-sizing: border-box;
            container: painel / inline-size;
        }
        .brand-wrap {
            display:flex;
            align-items:center;
            gap:12px;
            min-height:46px;
            padding:1px 0 5px 0;
        }
        .brand-mark {
            position:relative;
            width:7px;
            height:38px;
            flex:0 0 7px;
        }
        .brand-mark-main {
            position:absolute;
            left:0;
            top:0;
            width:7px;
            height:38px;
            border-radius:6px;
            background:#1A237E;
        }
        .brand-mark-accent {
            position:absolute;
            left:0;
            bottom:0;
            width:7px;
            height:10px;
            border-radius:0 0 6px 6px;
            background:#F57C00;
        }
        .brand-text {
            display:flex;
            flex-direction:column;
            justify-content:center;
            gap:1px;
        }
        .brand-title {
            font-family:Arial, sans-serif !important;
            font-size:24px !important;
            line-height:1.0 !important;
            font-weight:900 !important;
            color:#1A237E !important;
            letter-spacing:-0.35px;
            margin:0;
        }
        .brand-subtitle {
            font-family:Arial, sans-serif !important;
            font-size:12.5px !important;
            line-height:1.2 !important;
            font-weight:650 !important;
            color:#60758A !important;
            letter-spacing:.1px;
            margin-top:3px;
        }
        .sidebar-filter-title {
            border-top: 1px solid #D7E0EA;
            padding-top: 16px;
            margin: 30px 0 0;
            color: #1A237E !important;
            font-size: 14px;
            font-weight: 850;
        }
        .sidebar-footer {
            border-top:1px solid #D7E0EA;
            margin: 16px 0 0;
            padding-top: 6px;
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button {
            min-height:40px;
            background:#FFFFFF;
            border:1px solid #CFD8DC;
            border-radius:8px;
            font-weight:700;
        }
        [data-testid="stSidebar"] [data-testid="stButton"] button:hover {
            background:#E3F2FD;
            border-color:#90CAF9;
        }
        div[data-testid="stSelectbox"] {
            margin-bottom: 0 !important;
        }
        div[data-testid="stSelectbox"] label p {
            font-size: 12.5px !important;
            font-weight: 750 !important;
            color: #455A64 !important;
            margin-bottom: 2px !important;
        }
        div[data-testid="stSelectbox"] > div > div {
            min-height: 38px !important;
        }

        /* Aparência dos filtros laterais, sem afetar os filtros específicos das abas. */
        [data-testid="stSidebar"] div[data-testid="stSelectbox"] label p {
            color:#455A64 !important;
            font-size:12.5px !important;
            font-weight:800 !important;
            margin-bottom:4px !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background:#FFFFFF !important;
            border-color:#D7E0EA !important;
            border-radius:8px !important;
            min-height:40px !important;
            box-shadow:none !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] > div:hover {
            border-color:#90CAF9 !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] {
            min-width:0;
        }

        /* Garante que o layout responda à largura útil, não à largura da janela. */
        :is([data-testid="stColumn"], [data-testid="column"]) {
            min-width:0 !important;
        }
        .metric-container {
            box-sizing:border-box;
            min-width:0;
            padding:16px 14px 14px;
            min-height:172px;
            overflow:visible;
        }
        /* Cards da mesma linha crescem juntos, inclusive os que têm barra de progresso. */
        [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) .metric-container) {
            align-items:stretch !important;
        }
        :is([data-testid="stColumn"], [data-testid="column"]) :is([data-testid="stVerticalBlock"], [data-testid="stElementContainer"], .element-container, [data-testid="stMarkdown"], [data-testid="stMarkdownContainer"]):has(.metric-container) {
            display:flex;
            flex-direction:column;
            flex:1 1 auto;
            min-width:0;
        }
        :is([data-testid="stColumn"], [data-testid="column"]) .metric-container {
            flex:1 1 auto;
        }
        .metric-value {
            font-size:21px;
            line-height:1.2;
            overflow-wrap:anywhere;
            min-width:0;
        }
        .metric-label, .metric-subtext, .inst-lbl, .inst-val,
        .raiox-label, .raiox-value {
            overflow-wrap:anywhere;
        }
        .inst-card, .inst-item, .fleet-highlight-row, .aq-grid > * {
            min-width:0;
            box-sizing:border-box;
        }
        .inst-head { flex-wrap:wrap; }
        .inst-val { white-space:normal; }
        .chart-title, .rx-section-title, .exec-section-title {
            height:auto;
            min-height:44px;
            line-height:1.25 !important;
            overflow-wrap:anywhere;
        }
        .exec-section-title.compact { min-height:0; }
        .fleet-highlight-row {
            grid-template-columns:26px minmax(70px,.8fr) minmax(0,1.4fr) minmax(105px,auto);
            gap:8px;
            padding:10px 12px;
        }
        .fleet-highlight-row > div { min-width:0; }
        .fleet-unit { overflow-wrap:anywhere; }
        .fleet-value { font-size:13px; }
        .km-table-header, .km-table-row { min-width:365px; }
        .km-table-scroll { overflow:auto; }
        .km-table-base { overflow-wrap:anywhere; }
        .rx-table-card, .frota-table-list, .ipva-table-list, .health-list,
        .km-table-list, .fleet-highlight-list { width:100%; max-width:100%; box-sizing:border-box; }
        .health-scroll { overflow:auto; }
        .health-header, .health-row {
            min-width:1100px;
            box-sizing:border-box;
            grid-template-columns: 90px minmax(150px,1.3fr) 100px 76px 118px 100px 104px minmax(175px,1.2fr);
        }
        .health-unit { overflow-wrap:anywhere; }
        .ipva-table-header, .ipva-table-row {
            min-width:980px;
            box-sizing:border-box;
            grid-template-columns:.8fr .72fr .72fr 2fr .9fr 1fr .7fr .95fr;
        }
        .ipva-table-header {
            position:sticky;
            top:0;
            z-index:2;
        }
        .ipva-table-header > div { overflow-wrap:anywhere; }

        /* Charts com largura nativa; evita cortes ao recolher/abrir a barra. */
        [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
            min-width:0;
            max-width:100%;
        }
        div[data-testid="stTabs"] [role="tablist"] { gap:10px !important; }
        div[data-testid="stTabs"] [role="tab"] {
            flex:0 0 calc(25% - 7.5px) !important;
            width:calc(25% - 7.5px) !important;
            max-width:calc(25% - 7.5px) !important;
            min-height:48px !important;
        }
        div[data-testid="stTabs"] [role="tab"] p { overflow-wrap:anywhere; }

        /* Em telas usuais, os gráficos e rankings mantêm sua leitura completa.
           Em área útil menor, gráficos lado a lado passam para uma coluna. */
        @container painel (max-width:1120px) {
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) [data-testid="stPlotlyChart"]) {
                flex-wrap:wrap !important;
            }
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) [data-testid="stPlotlyChart"]) > :is([data-testid="stColumn"], [data-testid="column"]) {
                flex:1 1 100% !important;
                width:100% !important;
            }
            .aq-grid { grid-template-columns:repeat(2,minmax(0,1fr)) !important; }
            .aq-grid > .rx-table-card { grid-column:1/-1; }
        }
        @container painel (min-width:921px) {
            [data-testid="stHorizontalBlock"]:has(.fleet-highlight-list) .exec-section-title.compact {
                min-height:46px;
            }
        }
        @container painel (max-width:920px) {
            div[data-testid="stTabs"] [role="tab"] {
                flex:0 0 calc(50% - 5px) !important;
                width:calc(50% - 5px) !important;
                max-width:calc(50% - 5px) !important;
            }
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) .metric-container) {
                flex-wrap:wrap !important;
            }
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) .metric-container) > :is([data-testid="stColumn"], [data-testid="column"]) {
                flex:1 1 calc(50% - .5rem) !important;
                width:calc(50% - .5rem) !important;
            }
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) .fleet-highlight-list) {
                flex-wrap:wrap !important;
            }
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) .fleet-highlight-list) > :is([data-testid="stColumn"], [data-testid="column"]) {
                flex:1 1 100% !important;
                width:100% !important;
            }
            .odonto-summary, .health-summary, .attention-summary { grid-template-columns:repeat(2,minmax(0,1fr)); }
        }
        /* Mantém as 4 colunas sempre que há largura útil suficiente para os valores. */
        @container painel (max-width:800px) {
            .inst-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
        }
        @container painel (max-width:560px) {
            [data-testid="stHorizontalBlock"] {
                flex-wrap:wrap !important;
            }
            [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"], [data-testid="column"]),
            [data-testid="stHorizontalBlock"]:has(> :is([data-testid="stColumn"], [data-testid="column"]) .metric-container) > :is([data-testid="stColumn"], [data-testid="column"]) {
                flex:1 1 100% !important;
                width:100% !important;
            }
            .metric-container { min-height:145px; }
            .aq-grid, .health-summary, .attention-summary, .odonto-summary { grid-template-columns:1fr !important; }
            .fleet-highlight-row { grid-template-columns:25px minmax(0,1fr) auto; }
            .fleet-highlight-row .fleet-unit { grid-column:2 / -1; grid-row:2; }
            .fleet-highlight-row .fleet-value { grid-column:3; grid-row:1; }
            .inst-card { padding:12px; }
            .inst-grid { grid-template-columns:1fr; }
            .inst-lbl { min-height:0; }
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    with st.sidebar:
        st.markdown(
            """
            <div class="brand-wrap">
                <div class="brand-mark">
                    <div class="brand-mark-main"></div>
                    <div class="brand-mark-accent"></div>
                </div>
                <div class="brand-text">
                    <div class="brand-title">LOGÍSTICA</div>
                    <div class="brand-subtitle">Gestão de Frota e Custos</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    def sidebar_saida():
        with st.sidebar:
            st.markdown('<div class="sidebar-footer"></div>', unsafe_allow_html=True)
            if st.button("🔒 Sair", use_container_width=True):
                st.session_state["autenticado"] = False
                st.rerun()

    ESTILO_TEXTO = dict(size=13, color='#333333', family="Arial, sans-serif")

    def fmt_br(valor, is_moeda=False):
        if is_moeda:
            return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{valor:,.0f}".replace(",", ".")

    def get_ativos(df):
        excluir_pattern = "COMBUS|SEGUR|FINANC|CONSÓRC|RASTR|LOGIST|MANUT|MENSAL|TAXA"
        return df[
            (~df["Placa"].astype(str).str.contains(excluir_pattern, case=False, na=True)) &
            (df["Placa"].astype(str).str.strip() != "") & 
            (df["Placa"].astype(str).str.upper() != "NAN") &
            (df["Placa"].astype(str).str.strip() != "0")
        ]["Placa"].unique()

    def draw_card(label, value, subtext="", trend=None, is_lower_better=True, progress=None, progress_text="", extra_class=""):
        trend_html = ""
        if trend is not None and trend != 0:
            color = "trend-down" if (trend <= 0 if is_lower_better else trend >= 0) else "trend-up"
            icon = "↓" if trend <= 0 else "↑"
            trend_html = f'<div class="{color}">{icon} {abs(trend):.1f}% vs mês ant.</div>'
        
        prog_html = ""
        if progress is not None:
            prog_color = "bg-alert" if progress > 100 else "bg-normal"
            prog_html = f'<div class="progress-bg"><div class="progress-fill {prog_color}" style="width: {min(progress, 100)}%;"></div></div><div style="font-size: 13px; color: #455A64; margin-top: 6px; font-weight: 500;">{progress_text}</div>'
        
        html_card = f"""
    <div class="metric-container {extra_class}">
    <div class="metric-label">{label}</div>
    <div class="metric-value">{value}</div>
    <div class="metric-subtext">{subtext}</div>
    <div class="trend-container">{trend_html}</div>
    {prog_html}
    </div>
    """
        st.markdown(html_card, unsafe_allow_html=True)

    def to_float(serie):
        def clean_val(x):
            try:
                if pd.isna(x): return 0.0
                if isinstance(x, (int, float)): return float(x)
                x = str(x).upper().replace('R$', '').replace(' ', '').strip()
                if x == '': return 0.0
                
                if '.' in x and ',' in x:
                    if x.rfind(',') > x.rfind('.'):
                        x = x.replace('.', '').replace(',', '.')
                    else:
                        x = x.replace(',', '')
                elif ',' in x:
                    x = x.replace(',', '.')
                    
                return float(x)
            except:
                return 0.0
        return serie.apply(clean_val)

    @st.cache_data(ttl=60) 
    def load_ipva_data():
        try:
            url_ipva_base = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRVMBTwRCrEvDUddWeUaIIpdSiA27cuPhHeArqAa_I3b_E8Fa_43lKg5hhSh2StAQddZQIXFFlM-zn-/pub?gid=398571100&single=true&output=csv"
            url_ipva = f"{url_ipva_base}&t={int(time.time())}"
            
            df_ipva = pd.read_csv(url_ipva, decimal=',', sep=',')
            
            if 'Ipva estimado' in df_ipva.columns:
                df_ipva['Ipva estimado'] = to_float(df_ipva['Ipva estimado'])
                
            return df_ipva
            
        except Exception as e:
            st.error(f"Erro ao carregar dados de IPVA: {e}")
            return pd.DataFrame()

    @st.cache_data(ttl=60) 
    def load_top_km_data():
        try:
            url_top_km_base = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRVMBTwRCrEvDUddWeUaIIpdSiA27cuPhHeArqAa_I3b_E8Fa_43lKg5hhSh2StAQddZQIXFFlM-zn-/pub?gid=2146713884&single=true&output=csv"
            
            if "COLE_O_LINK" in url_top_km_base:
                return pd.DataFrame() 
            
            url_top_km = f"{url_top_km_base}&t={int(time.time())}"
            df_top = pd.read_csv(url_top_km, decimal=',', sep=',', thousands='.')
            return df_top
            
        except Exception as e:
            st.error(f"Erro ao carregar dados do Top KM: {e}")
            return pd.DataFrame()

    def load_aquisicoes_data():
        try:
            # Usa a mesma planilha publicada do dashboard, mas lê especificamente
            # a aba "Aquisições". Assim não precisamos duplicar esses dados na base principal.
            url_aquisicoes = (
                "https://docs.google.com/spreadsheets/d/e/"
                "2PACX-1vRVMBTwRCrEvDUddWeUaIIpdSiA27cuPhHeArqAa_I3b_E8Fa_43lKg5hhSh2StAQddZQIXFFlM-zn-/"
                "pub?output=xlsx"
            )
            df_aq = pd.read_excel(url_aquisicoes, sheet_name="Aquisições")

            # Padroniza os nomes e tipos usados no dashboard.
            df_aq.columns = [str(c).strip() for c in df_aq.columns]
            if "Valor" in df_aq.columns:
                df_aq["Valor"] = to_float(df_aq["Valor"])
            if "Ano da aquisição" in df_aq.columns:
                df_aq["Ano da aquisição"] = pd.to_numeric(
                    df_aq["Ano da aquisição"], errors="coerce"
                )
            if "Instituição" in df_aq.columns:
                df_aq["Instituição"] = df_aq["Instituição"].astype(str).str.strip().str.upper()
            if "Placa" in df_aq.columns:
                df_aq["Placa"] = df_aq["Placa"].astype(str).str.strip().str.upper()

            return df_aq
        except Exception:
            # A Visão Executiva continua funcionando mesmo se a aba de aquisições
            # estiver temporariamente indisponível.
            return pd.DataFrame()

    @st.cache_data(ttl=60) 
    def load_data():
        try:
            url_base = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRVMBTwRCrEvDUddWeUaIIpdSiA27cuPhHeArqAa_I3b_E8Fa_43lKg5hhSh2StAQddZQIXFFlM-zn-/pub?output=csv"
            url_planilha = f"{url_base}&t={int(time.time())}" 
            
            if ".csv" in url_planilha.lower() or "output=csv" in url_planilha.lower():
                df = pd.read_csv(url_planilha, decimal=',', thousands='.')
            else:
                df = pd.read_excel(url_planilha)
            
            if 'Mês Referência' in df.columns:
                datas_cruas = df['Mês Referência'].astype(str)
            else:
                datas_cruas = pd.Series('2026-01-01', index=df.index)

            datas_str = datas_cruas.str.strip().str.split(' ').str[0].str.split('T').str[0]
            
            formatos = ['%Y-%m-%d', '%d/%m/%Y', '%Y/%m/%d', '%d-%m-%Y', '%m/%d/%Y']
            d1 = pd.Series(pd.NaT, index=datas_str.index)
            
            for fmt in formatos:
                mask = d1.isna()
                if mask.any():
                    d1.loc[mask] = pd.to_datetime(datas_str[mask], format=fmt, errors='coerce')
            
            mask = d1.isna()
            if mask.any():
                d1.loc[mask] = pd.to_datetime(datas_str[mask], errors='coerce', dayfirst=True)
            
            df['Mês Referência'] = d1
            
            meses_pt = {1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril', 5: 'Maio', 6: 'Junho', 
                        7: 'Julho', 8: 'Agosto', 9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'}
            df['Mes_Nome'] = df['Mês Referência'].dt.month.map(meses_pt)
            df['Mes_Num'] = df['Mês Referência'].dt.month
            
            df['Ano'] = pd.to_datetime(df['Mês Referência'], errors='coerce').dt.year.fillna(2026).astype(int)
            
            km_bruto = df['Quilometragem'].astype(str).str.strip()
            df['_KM_Informado'] = (
                df['Quilometragem'].notna() & km_bruto.str.fullmatch(
                    r"[+-]?[0-9]+(?:[.,][0-9]+)*", na=False
                )
            )
            df['Quilometragem'] = to_float(df['Quilometragem'])
            df['Custo de manutenção'] = to_float(df['Custo de manutenção'])
            df['Custo de seguro'] = to_float(df.get('Custo de seguro', 0))
            df['Custo de Rastreador'] = to_float(df.get('Custo de Rastreador', 0))
            
            if 'Custo de combustível' in df.columns:
                df['Custo Combustível'] = to_float(df['Custo de combustível'])
            else:
                df['Custo Combustível'] = to_float(df.iloc[:, 3])
            
            if 'Centro de Custo' in df.columns: df['Centro de Custo'] = df['Centro de Custo'].astype(str).str.strip()
            if 'Base' in df.columns: df['Base'] = df['Base'].astype(str).str.strip()
            if 'Instituição' in df.columns: df['Instituição'] = df['Instituição'].astype(str).str.strip()
            
            if 'Modelo' in df.columns: 
                df['Modelo'] = df['Modelo'].astype(str).str.strip().replace(['0', '0.0', 'nan', 'NAN', 'None'], '-')
            else:
                df['Modelo'] = '-'
                
            if 'Motorista' in df.columns: 
                df['Motorista'] = df['Motorista'].astype(str).str.strip().replace(['0', '0.0', 'nan', 'NAN', 'None'], '-')
            else:
                df['Motorista'] = '-'

            # Ano veículo: informação cadastral da Relação da Frota.
            # Valores vazios permanecem como NaN e não entram em médias.
            if 'Ano veículo' in df.columns:
                df['Ano veículo'] = pd.to_numeric(df['Ano veículo'], errors='coerce')
            
            if 'Placa' in df.columns: 
                df['Placa'] = df['Placa'].astype(str).str.strip().str.upper()
                df['Placa'] = df['Placa'].replace(['NAN', 'NONE'], '')
            
            return df
        except Exception as e:
            st.error(f"Erro ao carregar dados. Verifique se o link está correto: {e}")
            return pd.DataFrame()

    def padronizar_nomes_unidades(serie):
        # Chave estrita: apenas caixa, espaços e acentos; preserva pontuação e códigos.
        def limpar_texto(valor):
            return unicodedata.normalize("NFC", re.sub(r"\s+", " ", str(valor)).strip().upper())

        def chave(valor):
            return "".join(
                c for c in unicodedata.normalize("NFD", valor)
                if not unicodedata.combining(c)
            )

        textos = serie.map(limpar_texto)
        # Preserva a grafia acentuada já existente na fonte, quando disponível.
        # Empates são determinísticos e não dependem da ordem dos lançamentos.
        representantes = {}
        for texto in textos.unique():
            k = chave(texto)
            criterio = (sum(unicodedata.combining(c) != 0 for c in unicodedata.normalize("NFD", texto)), texto)
            anterior = representantes.get(k)
            if anterior is None or criterio > anterior[0]:
                representantes[k] = (criterio, texto)
        return textos.map(lambda texto: representantes[chave(texto)][1])

    df = load_data()
    if not df.empty:
        # Padroniza em memória, antes de criar os filtros, sem editar a planilha.
        df = df.copy()
        for coluna_unidade in ("Base", "Centro de Custo"):
            if coluna_unidade in df.columns:
                df[coluna_unidade] = padronizar_nomes_unidades(df[coluna_unidade])

    # VERBAS (Definidas apenas para 2026)
    ORCAMENTOS_MANUT_2026 = {"AMES": 987380.00, "IAV": 305434.00}
    ORCAMENTOS_COMB_2026 = {"AMES": 1000081.06, "IAV": 264450.00}
    ORCAMENTOS_SEGURO_2026 = {"AMES": 186682.00, "IAV": 115461.00}
    ORCAMENTOS_RASTREADOR_2026 = {"AMES": 0.00, "IAV": 10194.00} 

    if not df.empty:
        # ==========================================================
        # FILTROS GLOBAIS NA BARRA LATERAL
        # ==========================================================
        with st.sidebar:
            st.markdown('<div class="sidebar-filter-title">Filtros</div>', unsafe_allow_html=True)
            ano_sel = st.selectbox(
                "📅 Ano",
                options=sorted(df["Ano"].unique(), reverse=True),
                key="filtro_topo_ano"
            )

            df_ano = df[df["Ano"] == ano_sel]
            opcoes_inst = ["TODAS"] + sorted(df_ano["Instituição"].dropna().unique())

            inst_sel = st.selectbox(
                "🏢 Instituição",
                options=opcoes_inst,
                key="filtro_topo_instituicao"
            )

            if inst_sel == "TODAS":
                df_temp_inst = df_ano.copy()
                inst_ativas = df_ano["Instituição"].unique()
            else:
                df_temp_inst = df_ano[df_ano["Instituição"] == inst_sel]
                inst_ativas = [inst_sel]

            col_cc = 'Centro de Custo' if 'Centro de Custo' in df.columns else 'Base'
            opcoes_cc = ["TODOS"] + sorted(df_temp_inst[col_cc].dropna().unique())

            cc_sel = st.selectbox(
                "📍 Centro de Custo / Base",
                options=opcoes_cc,
                key="filtro_topo_cc"
            )

            df_base_completa = (
                df_temp_inst.copy()
                if cc_sel == "TODOS"
                else df_temp_inst[df_temp_inst[col_cc] == cc_sel]
            )

            pattern_digitais = "VEÍCUL|VEICUL|ALUGAD|MOTO|KOMBI|TRICICLO|REBOQUE|SPRINTER|ÔNIBUS|ONIBUS|MICRO"
            mask_reais = ~df_base_completa["Placa"].astype(str).str.contains(
                pattern_digitais, case=False, na=True
            )
            df_base = df_base_completa[mask_reais]

            df_meses_validos = df_ano.dropna(subset=['Mes_Num', 'Mes_Nome']).copy()
            if df_meses_validos.empty:
                lista_meses = ["Nenhum Mês"]
            else:
                df_meses_unicos = (
                    df_meses_validos[['Mes_Num', 'Mes_Nome']]
                    .drop_duplicates()
                    .sort_values('Mes_Num')
                )
                lista_meses = df_meses_unicos['Mes_Nome'].tolist()

            mes_sel = st.selectbox(
                "🗓️ Mês Competência",
                options=lista_meses,
                index=len(lista_meses)-1,
                key="filtro_topo_mes"
            )

        sidebar_saida()

        df_apenas_comb = df_base[df_base["Placa"].str.startswith("COMBUSTÍVEL", na=False)]
        df_apenas_manut = df_base[~df_base["Placa"].str.startswith("COMBUSTÍVEL", na=False)]

        try:
            valor_mes = pd.to_numeric(
                df_ano.loc[df_ano["Mes_Nome"] == mes_sel, "Mes_Num"],
                errors="coerce"
            ).dropna().iloc[0]
            mes_num_atual = int(valor_mes)
        except (IndexError, TypeError, ValueError):
            mes_num_atual = 1

        df_filtrado_mes_manut = df_apenas_manut[df_apenas_manut["Mes_Nome"] == mes_sel]
        df_acumulado_ate_mes_manut = df_apenas_manut[df_apenas_manut["Mes_Num"] <= mes_num_atual]
        df_anterior_manut = df_apenas_manut[df_apenas_manut["Mes_Num"] == mes_num_atual - 1]

        df_comb_mes = df_apenas_comb[df_apenas_comb["Mes_Nome"] == mes_sel]
        df_comb_acum = df_apenas_comb[df_apenas_comb["Mes_Num"] <= mes_num_atual]
        df_comb_anterior = df_apenas_comb[df_apenas_comb["Mes_Num"] == mes_num_atual - 1]

        # Quilometragem gerencial: fonte única dos cards, comparativo, histórico e mapa.
        # Considera KM efetivamente rodado nas placas físicas; não cruza com o cadastro
        # patrimonial e não exige custo de manutenção.
        def preparar_quilometragem(base, mes_limite, instituicao):
            meses = list(range(1, int(mes_limite) + 1))
            instituicoes = ["AMES", "IAV"] if instituicao == "TODAS" else [instituicao]
            placas = base["Placa"].astype(str).str.strip().str.upper().str.replace("-", "", regex=False)
            inst_normalizada = base["Instituição"].astype(str).str.strip().str.upper()
            mask = (
                placas.str.fullmatch(r"[A-Z]{3}[0-9][A-Z0-9][0-9]{2}", na=False)
                & base["Mes_Num"].isin(meses)
                & inst_normalizada.isin(instituicoes)
            )
            dados = base.loc[mask].copy()
            dados["Placa"] = placas.loc[mask]
            dados["Instituição"] = inst_normalizada.loc[mask]
            informados = dados.get("_KM_Informado", dados["Quilometragem"].notna())
            dados["KM_Registrado"] = pd.to_numeric(dados["Quilometragem"], errors="coerce").where(informados)
            mensal = (
                dados.groupby(["Mes_Num", "Instituição"])["KM_Registrado"]
                .sum(min_count=1).unstack("Instituição")
                .reindex(index=meses, columns=instituicoes)
            )
            return dados, mensal

        df_km_periodo, km_mensal = preparar_quilometragem(df_base_completa, mes_num_atual, inst_sel)
        km_acumulado_inst = km_mensal.sum(axis=0, min_count=1)
        km_meses_nome = {1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 5: "Maio", 6: "Junho",
                         7: "Julho", 8: "Agosto", 9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"}
        km_meses_curto = {i: nome[:3].capitalize() for i, nome in km_meses_nome.items()}

        def fmt_km(valor, unidade=False):
            return (fmt_br(valor) + (" km" if unidade else "")) if pd.notna(valor) else "—"

        # ==========================================================
        # CONJUNTO DE ABAS - OTIMIZADO PARA 8 OPÇÕES
        # ==========================================================
        tab_ceo, tab_manut, tab_comb, tab_seg, tab_raiox, tab_km, tab_frota, tab_detalhes = st.tabs([
            "🌐 Visão Executiva",
            "🔧 Manutenção", 
            "⛽ Combustível", 
            "🛡️ Seguro/Rastreadores", 
            "📍 Raio-X da Base", 
            "🛣️ Gestão de Quilometragem", 
            "📋 Frota, IPVA & Doc", 
            "📑 Detalhamento"
        ])

        with tab_ceo:
            # ==========================================================
            # VISÃO EXECUTIVA 2.0 — GESTÃO, ORÇAMENTO E RASTREABILIDADE
            # ==========================================================
            st.markdown(f'<div class="manut-section-title">🌎 Painel Executivo de Logística | {ano_sel}</div>', unsafe_allow_html=True)

            if inst_sel == "AMES":
                nome_unidade = "Base Social"
                contexto_inst = "AMES · Apoio à atuação missionária"
            elif inst_sel == "IAV":
                nome_unidade = "Centro de Custo"
                contexto_inst = "IAV · Estrutura, projetos e serviços"
            else:
                nome_unidade = "Unidade"
                contexto_inst = "AMES + IAV · Visão consolidada"

            st.caption(f"{contexto_inst} · Acumulado até {mes_sel}/{ano_sel}")

            # ---------- Regras centrais de classificação ----------
            # Cadastro/composição da frota: serve para identificar os ativos,
            # modelos, motoristas e vínculos. NÃO entra nos custos.
            cadastro_pattern = r"^(VEÍCUL|VEICUL|ALUGAD|MOTO|KOMBI|TRICICLO|REBOQUE|SPRINTER|ÔNIBUS|ONIBUS|MICRO)"

            def limpar_unidade(valor):
                texto = str(valor).strip()
                # Ignora o código do ERP entre parênteses e padroniza espaços.
                texto = re.sub(r"\s*\(\d+\)\s*$", "", texto).strip()
                texto = re.sub(r"\s+", " ", texto)
                texto = re.sub(r"\s*-\s*", " - ", texto)
                # Correções conhecidas de nomenclatura.
                texto = texto.replace("RDB7G83", "RBD7G83")
                texto = texto.replace("LOGISTICA", "LOGÍSTICA")
                return texto.strip()

            # Base financeira: exclui somente o cadastro auxiliar da frota.
            # Permanecem placas físicas + placas digitais de custo.
            mask_cadastro_exec = df_base_completa["Placa"].astype(str).str.contains(
                cadastro_pattern, case=False, na=False, regex=True
            )
            df_fin_exec = df_base_completa[~mask_cadastro_exec].copy()
            df_fin_exec = df_fin_exec[df_fin_exec["Mes_Num"] <= mes_num_atual].copy()
            df_fin_exec["Unidade_Gestao"] = df_fin_exec[col_cc].apply(limpar_unidade)
            df_fin_exec["Custo_Total"] = (
                df_fin_exec["Custo de manutenção"]
                + df_fin_exec["Custo Combustível"]
                + df_fin_exec["Custo de seguro"]
                + df_fin_exec["Custo de Rastreador"]
            )

            # Frota atual: a Relação da Frota é a fonte oficial da composição.
            # Cada identificador digital (VEÍCULO, TRICICLO, KOMBI, REBOQUE etc.)
            # representa uma unidade da frota e deve ser mantido como identificador
            # próprio. Quando o identificador contém uma placa física ao final,
            # guardamos essa placa apenas para cruzar os dados de custo/KM.
            mask_cadastro_frota = df_temp_inst["Placa"].astype(str).str.contains(
                cadastro_pattern, case=False, na=False, regex=True
            )
            df_frota_atual = df_temp_inst[mask_cadastro_frota].copy()
            if not df_frota_atual.empty:
                df_frota_atual["Frota_ID"] = df_frota_atual["Placa"].astype(str).str.strip().str.upper()
                df_frota_atual["Placa_Fisica"] = df_frota_atual["Frota_ID"].str.extract(r"([A-Z0-9]{7})\s*$", expand=False)
                df_frota_atual = (
                    df_frota_atual
                    .sort_values("Mes_Num")
                    .drop_duplicates(subset=["Frota_ID"], keep="last")
                )
                df_frota_atual["Unidade_Gestao"] = df_frota_atual[col_cc].apply(limpar_unidade)
                if cc_sel != "TODOS":
                    # O filtro principal usa o nome padronizado completo, inclusive o código.
                    df_frota_atual = df_frota_atual[df_frota_atual[col_cc] == cc_sel]

            # ---------- Indicadores executivos ----------
            gasto_manut_acum = df_fin_exec["Custo de manutenção"].sum()
            gasto_comb_acum = df_fin_exec["Custo Combustível"].sum()
            gasto_seguro_acum = df_fin_exec["Custo de seguro"].sum()
            gasto_rastreador_acum = df_fin_exec["Custo de Rastreador"].sum()
            custo_total_global = df_fin_exec["Custo_Total"].sum()
            km_total_global = df_fin_exec["Quilometragem"].sum()
            qtd_frota = df_frota_atual["Frota_ID"].nunique() if not df_frota_atual.empty else 0
            # Classificação patrimonial compartilhada; não é utilizada para excluir custos.
            # RFV9D48 é o identificador cadastrado na base de Mirangaba.
            placas_terceirizadas = {"NSQ5D23", "RFV9D48", "OZI8D59"}

            def eh_terceirizado(placa):
                texto = str(placa).strip().upper()
                # Preserva a identificação anterior pela placa no final do cadastro.
                placa_fisica = re.search(r"([A-Z]{3})\s*-?\s*([0-9][A-Z0-9][0-9]{2})$", texto)
                if placa_fisica and "".join(placa_fisica.groups()) in placas_terceirizadas:
                    return True
                # Também reconhece a placa física como identificador isolado no texto,
                # inclusive entre parênteses ou seguido de uma observação.
                return any(
                    "".join(m.groups()) in placas_terceirizadas
                    for m in re.finditer(r"(?<![A-Z0-9])([A-Z]{3})\s*-?\s*([0-9][A-Z0-9][0-9]{2})(?![A-Z0-9])", texto)
                )

            # Indicador operacional: inclui próprios e terceirizados; exclui reboques e alugados.
            qtd_frota_operacional_motorizada = (
                df_frota_atual.loc[
                    (~df_frota_atual["Frota_ID"].str.contains(r"REBOQUE|ALUGAD", case=False, na=False))
                    | df_frota_atual["Frota_ID"].map(eh_terceirizado),
                    "Frota_ID"
                ].nunique() if not df_frota_atual.empty else 0
            )

            # Indicadores médios da frota.
            # Custo médio por veículo = custo acumulado da seleção / quantidade de ativos cadastrados.
            custo_medio_veiculo = (custo_total_global / qtd_frota) if qtd_frota > 0 else 0

            # Ano médio da frota: usa exclusivamente a Relação da Frota.
            # Somente os registros com Ano veículo preenchido e válido entram na média.
            ano_medio_frota = None
            if not df_frota_atual.empty and "Ano veículo" in df_frota_atual.columns:
                anos_validos = pd.to_numeric(df_frota_atual["Ano veículo"], errors="coerce")
                anos_validos = anos_validos[anos_validos.between(1950, 2100, inclusive="both")]
                if not anos_validos.empty:
                    ano_medio_frota = anos_validos.mean()

            orc_manut = sum(ORCAMENTOS_MANUT_2026.get(inst, 0) for inst in inst_ativas)
            orc_comb = sum(ORCAMENTOS_COMB_2026.get(inst, 0) for inst in inst_ativas)
            orc_seg = sum(ORCAMENTOS_SEGURO_2026.get(inst, 0) for inst in inst_ativas)
            orc_rast = sum(ORCAMENTOS_RASTREADOR_2026.get(inst, 0) for inst in inst_ativas)
            orcamento_total_global = orc_manut + orc_comb + orc_seg + orc_rast

            saldo_global = orcamento_total_global - custo_total_global
            perc_global = (custo_total_global / orcamento_total_global * 100) if orcamento_total_global > 0 else 0
            cpk_global = custo_total_global / km_total_global if km_total_global > 0 else 0
            projecao_anual = (custo_total_global / mes_num_atual) * 12 if mes_num_atual > 0 else 0
            diferenca_proj = orcamento_total_global - projecao_anual

            # Veículo de maior custo acumulado — considera somente placas físicas de 7 caracteres.
            veiculo_maior_custo = "—"
            valor_maior_custo = 0.0
            perc_maior_custo = 0.0

            if not df_fin_exec.empty:
                df_veic_custo = df_fin_exec.copy()
                df_veic_custo["Placa_Normalizada"] = (
                    df_veic_custo["Placa"]
                    .astype(str)
                    .str.upper()
                    .str.replace(r"[^A-Z0-9]", "", regex=True)
                )
                df_veic_custo = df_veic_custo[
                    df_veic_custo["Placa_Normalizada"].str.fullmatch(r"[A-Z0-9]{7}", na=False)
                ].copy()

                if not df_veic_custo.empty:
                    custo_por_veiculo = (
                        df_veic_custo.groupby("Placa_Normalizada", as_index=False)["Custo_Total"]
                        .sum()
                        .sort_values("Custo_Total", ascending=False)
                    )
                    if not custo_por_veiculo.empty:
                        veiculo_maior_custo = custo_por_veiculo.iloc[0]["Placa_Normalizada"]
                        valor_maior_custo = float(custo_por_veiculo.iloc[0]["Custo_Total"])
                        perc_maior_custo = (
                            valor_maior_custo / custo_total_global * 100
                            if custo_total_global > 0 else 0
                        )

            # ==========================================================
            # LINHA 1 — PRINCIPAIS INDICADORES FINANCEIROS
            # ==========================================================
            c1, c2, c3, c4 = st.columns(4)

            with c1:
                draw_card(
                    "💰 CUSTO ACUMULADO",
                    fmt_br(custo_total_global, True),
                    f"Até {mes_sel}/{ano_sel}"
                )

            with c2:
                if ano_sel == 2026 and orcamento_total_global > 0:
                    draw_card(
                        "🎯 EXECUÇÃO ORÇAMENTÁRIA",
                        f"{perc_global:.1f}%",
                        f"Orçamento: <b>{fmt_br(orcamento_total_global, True)}</b>",
                        progress=perc_global,
                        progress_text=f"Saldo: {fmt_br(saldo_global, True)}"
                    )
                else:
                    draw_card(
                        "🎯 EXECUÇÃO ORÇAMENTÁRIA",
                        "—",
                        "Orçamento não cadastrado para o ano"
                    )

            with c3:
                if ano_sel == 2026 and orcamento_total_global > 0:
                    if projecao_anual <= orcamento_total_global:
                        texto_proj = f"🟢 {fmt_br(diferenca_proj, True)} abaixo do orçamento"
                    else:
                        texto_proj = f"🔴 {fmt_br(abs(diferenca_proj), True)} acima do orçamento"

                    draw_card(
                        "📈 PREVISÃO DE GASTO ATÉ DEZ/26",
                        fmt_br(projecao_anual, True),
                        texto_proj
                    )
                else:
                    draw_card(
                        "📈 PREVISÃO DE GASTO ATÉ DEZ",
                        fmt_br(projecao_anual, True),
                        "Mantida a média atual de gastos"
                    )

            with c4:
                if ano_sel == 2026 and orcamento_total_global > 0:
                    saldo_status = "🟢 Saldo disponível" if saldo_global >= 0 else "🔴 Orçamento excedido"
                    draw_card(
                        "💼 SALDO ORÇAMENTÁRIO",
                        fmt_br(saldo_global, True),
                        saldo_status
                    )
                else:
                    draw_card(
                        "💼 SALDO ORÇAMENTÁRIO",
                        "—",
                        "Orçamento não cadastrado para o ano"
                    )


            # ==========================================================
            # LINHA 2 — INDICADORES DA FROTA E DESEMPENHO
            # ==========================================================
            f1, f2, f3 = st.columns(3)

            with f1:
                draw_card(
                    "🚙 ATIVOS CADASTRADOS",
                    fmt_br(qtd_frota_operacional_motorizada),
                    "Ativos cadastrados, exceto reboques e alugados",
                    is_lower_better=False
                )

            with f2:
                draw_card(
                    "📅 ANO MÉDIO DA FROTA",
                    f"{ano_medio_frota:.0f}" if ano_medio_frota is not None and pd.notna(ano_medio_frota) else "—",
                    "Média do ano dos veículos cadastrados na seleção" if ano_medio_frota is not None and pd.notna(ano_medio_frota) else "Ano dos veículos não disponível para a seleção",
                    is_lower_better=False
                )

            with f3:
                draw_card(
                    "🚘 VEÍCULO DE MAIOR CUSTO",
                    veiculo_maior_custo,
                    (
                        f"{fmt_br(valor_maior_custo, True)} acumulados · {perc_maior_custo:.1f}% do custo total"
                        if veiculo_maior_custo != "—"
                        else "Sem placa física com custo na seleção"
                    ),
                    is_lower_better=True
                )

            # ==========================================================
            # COMPARATIVO INSTITUCIONAL — AMES × IAV
            # Exibido somente na visão consolidada ("TODAS").
            # ==========================================================
            if inst_sel == "TODAS":
                st.markdown('<div class="exec-section-title compact" style="margin-top:24px;">🏢 Comparativo Institucional | AMES × IAV</div>', unsafe_allow_html=True)
                for inst_comp in ["AMES", "IAV"]:
                    df_inst_fin = df_fin_exec[
                        df_fin_exec["Instituição"].astype(str).str.strip().str.upper() == inst_comp
                    ].copy()

                    custo_inst = df_inst_fin["Custo_Total"].sum()
                    km_inst_mes = km_mensal.loc[mes_num_atual, inst_comp]
                    km_inst_acum = km_acumulado_inst.loc[inst_comp]

                    orc_inst = (
                        ORCAMENTOS_MANUT_2026.get(inst_comp, 0)
                        + ORCAMENTOS_COMB_2026.get(inst_comp, 0)
                        + ORCAMENTOS_SEGURO_2026.get(inst_comp, 0)
                        + ORCAMENTOS_RASTREADOR_2026.get(inst_comp, 0)
                    )
                    exec_inst = (custo_inst / orc_inst * 100) if orc_inst > 0 else 0
                    saldo_inst = orc_inst - custo_inst

                    df_inst_frota = df_frota_atual[
                        df_frota_atual["Instituição"].astype(str).str.strip().str.upper() == inst_comp
                    ].copy() if not df_frota_atual.empty else pd.DataFrame()

                    qtd_inst = df_inst_frota["Frota_ID"].nunique() if not df_inst_frota.empty else 0
                    custo_medio_inst = custo_inst / qtd_inst if qtd_inst > 0 else 0
                    st.markdown(
                        f"""
                        <div class="inst-card">
                            <div class="inst-head">
                                <div class="inst-name">{inst_comp}</div>
                            </div>
                            <div class="inst-grid">
                                <div class="inst-item"><div class="inst-lbl">Orçamento anual</div><div class="inst-val">{fmt_br(orc_inst, True)}</div></div>
                                <div class="inst-item"><div class="inst-lbl">Custo acumulado</div><div class="inst-val">{fmt_br(custo_inst, True)}</div></div>
                                <div class="inst-item"><div class="inst-lbl">Execução</div><div class="inst-val">{exec_inst:.1f}%</div></div>
                                <div class="inst-item"><div class="inst-lbl">Saldo</div><div class="inst-val">{fmt_br(saldo_inst, True)}</div></div>
                                <div class="inst-item"><div class="inst-lbl">Veículos cadastrados</div><div class="inst-val">{fmt_br(qtd_inst)}</div></div>
                                <div class="inst-item"><div class="inst-lbl">Custo médio / veículo</div><div class="inst-val">{fmt_br(custo_medio_inst, True) if qtd_inst > 0 else "—"}</div></div>
                                <div class="inst-item"><div class="inst-lbl">KM no mês</div><div class="inst-val">{fmt_km(km_inst_mes, True)}</div></div>
                                <div class="inst-item"><div class="inst-lbl">KM acumulado no ano</div><div class="inst-val">{fmt_km(km_inst_acum, True)}</div></div>
                            </div>
                            <div class="inst-progress-wrap">
                                <div class="inst-progress-head">
                                    <div class="inst-progress-title">Execução do orçamento</div>
                                    <div class="inst-progress-value">{exec_inst:.1f}%</div>
                                </div>
                                <div class="inst-progress">
                                    <div style="width:{min(max(exec_inst, 0), 100):.1f}%;background:{'#C62828' if exec_inst >= 100 else '#F9A825' if exec_inst >= 85 else '#1A237E'};"></div>
                                </div>
                                <div class="inst-progress-caption">{fmt_br(custo_inst, True)} de {fmt_br(orc_inst, True)}</div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                st.markdown('<div class="exec-divider"></div>', unsafe_allow_html=True)

            # ---------- Leitura financeira executiva ----------
            col_recursos, col_orcado = st.columns([1, 1.45])

            with col_recursos:
                st.markdown('<div class="exec-section-title">💰 Composição dos Custos</div>', unsafe_allow_html=True)
                df_composicao = pd.DataFrame({
                    "Categoria": ["Manutenção", "Combustível", "Seguro", "Rastreador"],
                    "Valor": [gasto_manut_acum, gasto_comb_acum, gasto_seguro_acum, gasto_rastreador_acum]
                })
                df_composicao = df_composicao[df_composicao["Valor"] > 0]
                if not df_composicao.empty:
                    fig_comp = px.pie(
                        df_composicao, names="Categoria", values="Valor", color="Categoria",
                        color_discrete_map={
                            "Manutenção": "#F57C00", "Combustível": "#0288D1",
                            "Seguro": "#1A237E", "Rastreador": "#81D4FA"
                        }, hole=0
                    )
                    fig_comp.update_traces(
                        textposition="inside", textinfo="percent+label", textfont=dict(size=13, family="Arial, sans-serif"),
                        hovertemplate="<b>%{label}</b><br>R$ %{value:,.2f}<br>%{percent}<extra></extra>",
                        marker=dict(line=dict(color="#FFFFFF", width=2))
                    )
                    fig_comp.update_layout(
                        height=365, separators=",.", paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=8, r=8, t=8, b=38),
                        font=dict(family="Arial, sans-serif", size=13, color="#455A64"),
                        showlegend=True,
                        legend=dict(orientation="h", yanchor="top", y=-0.04, xanchor="center", x=0.5, font=dict(size=13, family="Arial, sans-serif"))
                    )
                    st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info("Sem custos para exibir nesta seleção.")

            with col_orcado:
                st.markdown('<div class="exec-section-title">🎯 Real x Orçado por Categoria</div>', unsafe_allow_html=True)
                if ano_sel == 2026:
                    df_orcado = pd.DataFrame({
                        "Categoria": ["Manutenção", "Combustível", "Seguro", "Rastreador"],
                        "Real acumulado": [gasto_manut_acum, gasto_comb_acum, gasto_seguro_acum, gasto_rastreador_acum],
                        "Orçamento anual": [orc_manut, orc_comb, orc_seg, orc_rast]
                    })
                    df_orcado["Execução"] = df_orcado.apply(
                        lambda r: (r["Real acumulado"] / r["Orçamento anual"] * 100) if r["Orçamento anual"] > 0 else 0,
                        axis=1
                    )
                    df_orcado_long = df_orcado.melt(
                        id_vars=["Categoria", "Execução"],
                        value_vars=["Real acumulado", "Orçamento anual"],
                        var_name="Referência", value_name="Valor"
                    )
                    fig_orcado = px.bar(
                        df_orcado_long, x="Categoria", y="Valor", color="Referência", barmode="group",
                        text="Valor", custom_data=["Execução"],
                        color_discrete_map={"Real acumulado": "#F57C00", "Orçamento anual": "#1A237E"}
                    )
                    fig_orcado.update_traces(
                        texttemplate='<b>R$ %{text:,.0f}</b>', textposition='outside', textfont=dict(size=13, family='Arial, sans-serif', color='#263238'), cliponaxis=False,
                        hovertemplate='<b>%{x}</b><br>%{fullData.name}: R$ %{y:,.2f}<br>Execução: %{customdata[0]:.1f}%<extra></extra>'
                    )
                    max_orcado = df_orcado_long["Valor"].max() if not df_orcado_long.empty else 1
                    fig_orcado.update_layout(
                        height=370, separators=',.', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                        margin=dict(l=8, r=12, t=18, b=18),
                        font=dict(family='Arial, sans-serif', size=13, color='#455A64'),
                        yaxis=dict(title="", showticklabels=False, showgrid=True, gridcolor="#E6ECF2", range=[0, max_orcado * 1.22]),
                        xaxis=dict(title="", tickfont=dict(size=13, family="Arial, sans-serif")),
                        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, title="", font=dict(size=13))
                    )
                    st.plotly_chart(fig_orcado, use_container_width=True, config={"displayModeBar": False})
                    execucao_resumo = " · ".join(
                        f'{r["Categoria"]}: {r["Execução"]:.1f}%' if r["Orçamento anual"] > 0 else f'{r["Categoria"]}: sem orçamento'
                        for _, r in df_orcado.iterrows()
                    )
                    st.caption(f"Execução do orçamento anual · {execucao_resumo}")
                else:
                    st.info("Comparativo Real x Orçado disponível para 2026, ano com orçamento cadastrado.")

            # ==========================================================
            # SEÇÃO DE AQUISIÇÕES DE VEÍCULOS
            # ==========================================================
            df_aq = load_aquisicoes_data()
            if not df_aq.empty:
                df_aq_filtered = df_aq.copy()
                if inst_sel != "TODAS":
                    df_aq_filtered = df_aq_filtered[df_aq_filtered["Instituição"] == inst_sel]

                st.markdown('<div class="exec-divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="exec-section-title">📦 Aquisições de Veículos</div>', unsafe_allow_html=True)
                st.markdown('<div class="exec-section-subtitle">Investimentos em renovação e ampliação da frota.</div>', unsafe_allow_html=True)

                df_aq_ano = df_aq_filtered[df_aq_filtered["Ano da aquisição"] == ano_sel]
                qtd_aq_ano = len(df_aq_ano)
                valor_aq_ano = df_aq_ano["Valor"].sum()

                # A consulta usa a mesma fonte e a mesma seleção institucional
                # dos indicadores de aquisição, sem alterar quantidades ou valores.
                def placas_aquisicao(dados):
                    placas = dados["Placa"].fillna("").astype(str).str.strip().str.upper()
                    placas = placas[~placas.isin(["", "NAN", "NONE", "0", "0.0", "-", "—"])]
                    return sorted(placas.tolist())

                def tooltip_aquisicao(dados, ano):
                    placas = placas_aquisicao(dados)
                    linhas = [f"Placas adquiridas em {ano}"]
                    if placas:
                        linhas.extend("  ·  ".join(placas[i:i+4]) for i in range(0, len(placas), 4))
                    else:
                        linhas.append("Nenhuma placa informada para este ano.")
                    return "&#10;".join(html.escape(linha, quote=True) for linha in linhas)

                tooltip_aq_ano = tooltip_aquisicao(df_aq_ano, ano_sel)

                # Prepara os dados históricos para a tabela
                df_hist_aq = df_aq_filtered.groupby("Ano da aquisição").agg(
                    Qtd=("Placa", "count"),
                    Valor=("Valor", "sum")
                ).reset_index().sort_values("Ano da aquisição", ascending=False)

                linhas_aq = []
                if not df_hist_aq.empty:
                    for _, r in df_hist_aq.iterrows():
                        ano_aq = int(r["Ano da aquisição"]) if pd.notna(r["Ano da aquisição"]) else "N/I"
                        dados_aq_hist = df_aq_filtered[df_aq_filtered["Ano da aquisição"] == r["Ano da aquisição"]]
                        tooltip_aq_hist = tooltip_aquisicao(dados_aq_hist, ano_aq)
                        linhas_aq.append(
                            "<tr>"
                            f"<td class='rx-left'><b>{ano_aq}</b></td>"
                            f"<td class='rx-num'><span class='aq-placas-hover' title='{tooltip_aq_hist}'>{int(r['Qtd'])} veículos</span></td>"
                            f"<td class='rx-num rx-total'>{fmt_br(r['Valor'], True)}</td>"
                            "</tr>"
                        )
                else:
                    linhas_aq.append("<tr><td colspan='3' style='text-align:center; padding: 20px; color: #607D8B;'>Sem histórico de aquisições</td></tr>")

                # IMPORTANTE: O texto dentro de aq_html não pode ter espaços no começo da linha, 
                # senão o Streamlit transforma em "bloco de código" na tela.
                aq_html = f"""<style>
.aq-grid {{
    display: grid;
    grid-template-columns: 1fr 1.2fr 1.8fr;
    gap: 15px;
    align-items: stretch;
    margin-bottom: 10px;
}}
.aq-grid .metric-container {{
    margin-bottom: 0 !important;
    height: 100%;
}}
.aq-grid .rx-table-card {{
    margin-top: 0 !important;
    height: 100%;
    min-height: 170px;
    display: flex;
    flex-direction: column;
}}
.aq-grid .rx-table-scroll {{
    flex: 1;
    max-height: 170px;
    overflow-y: auto;
}}
/* Tooltip nativo: não fica cortado pela rolagem da tabela. */
.aq-placas-hover {{
    cursor: help;
    text-decoration: underline dotted #90A4AE;
    text-underline-offset: 3px;
}}
.aq-grid .metric-value.aq-placas-hover {{
    align-self: flex-start;
}}
@media (max-width: 1000px) {{
    .aq-grid {{ grid-template-columns: 1fr; }}
}}
</style>
<div class="aq-grid">
    <div class="metric-container">
        <div class="metric-label">VEÍCULOS ADQUIRIDOS</div>
        <div class="metric-value aq-placas-hover" title="{tooltip_aq_ano}">{fmt_br(qtd_aq_ano)}</div>
        <div class="metric-subtext">No ano de {ano_sel}</div>
        <div class="trend-container"></div>
    </div>
    <div class="metric-container">
        <div class="metric-label">INVESTIMENTO TOTAL</div>
        <div class="metric-value">{fmt_br(valor_aq_ano, True)}</div>
        <div class="metric-subtext">No ano de {ano_sel}</div>
        <div class="trend-container"></div>
    </div>
    <div class="rx-table-card">
        <div class="rx-table-scroll">
            <table class="rx-table">
                <thead>
                    <tr>
                        <th>Ano</th>
                        <th style="text-align:right;">Quantidade</th>
                        <th style="text-align:right;">Valor Total</th>
                    </tr>
                </thead>
                <tbody>{''.join(linhas_aq)}</tbody>
            </table>
        </div>
    </div>
</div>"""
                st.markdown(aq_html, unsafe_allow_html=True)

                # Consulta flutuante nativa (clique), inclusive em telas sem mouse.
                # Mantém os filtros do histórico: instituição e ano de aquisição.
                anos_aq_consulta = sorted(
                    df_aq_filtered["Ano da aquisição"].dropna().unique().tolist(),
                    reverse=True
                )
                if anos_aq_consulta:
                    with st.popover("🔎 Consultar placas adquiridas"):
                        ano_padrao_aq = ano_sel if ano_sel in anos_aq_consulta else anos_aq_consulta[0]
                        ano_consulta_aq = st.selectbox(
                            "Ano da aquisição",
                            options=anos_aq_consulta,
                            index=anos_aq_consulta.index(ano_padrao_aq),
                            format_func=lambda ano: f"{int(ano)}",
                            key=f"aq_consulta_placas_{inst_sel}_{ano_sel}"
                        )
                        df_aq_consulta = df_aq_filtered.loc[
                            df_aq_filtered["Ano da aquisição"] == ano_consulta_aq,
                            ["Placa", "Instituição"]
                        ].copy()
                        df_aq_consulta["Placa"] = (
                            df_aq_consulta["Placa"].fillna("").astype(str).str.strip().str.upper()
                            .replace(["", "NAN", "NONE", "0", "0.0", "-", "—"], "Não informada")
                        )
                        df_aq_consulta = df_aq_consulta.sort_values(["Instituição", "Placa"])
                        if df_aq_consulta.empty:
                            st.info("Nenhuma aquisição encontrada para este ano.")
                        else:
                            st.dataframe(
                                df_aq_consulta,
                                hide_index=True,
                                use_container_width=True,
                                height=min(420, 38 + max(2, len(df_aq_consulta)) * 35)
                            )


            # ---------- Rankings executivos por veículo ----------
            st.markdown('<div class="exec-divider"></div>', unsafe_allow_html=True)

            # Considera somente placas físicas de 7 caracteres e o acumulado até o mês selecionado.
            df_rank_veic = df_fin_exec.copy()
            df_rank_veic["Placa_Normalizada"] = (
                df_rank_veic["Placa"]
                .astype(str)
                .str.upper()
                .str.replace(r"[^A-Z0-9]", "", regex=True)
            )
            df_rank_veic = df_rank_veic[
                df_rank_veic["Placa_Normalizada"].str.fullmatch(r"[A-Z0-9]{7}", na=False)
            ].copy()

            # Unidade atual de cada placa para exibição nos rankings.
            unidade_por_placa = (
                df_rank_veic
                .sort_values("Mes_Num")
                .drop_duplicates(subset=["Placa_Normalizada"], keep="last")
                [["Placa_Normalizada", "Unidade_Gestao"]]
            )

            col_km_rank, col_manut_rank = st.columns([1, 1], gap="medium")

            with col_km_rank:
                st.markdown(
                    '<div class="exec-section-title compact" style="margin-bottom:9px;">🛣️ Veículos com Maior Quilometragem Total</div>',
                    unsafe_allow_html=True
                )

                # Usa exatamente a mesma fonte de dados do Top 15 da aba Gestão de Quilometragem.
                # Assim, os 5 primeiros da Visão Executiva são os mesmos 5 primeiros daquele ranking.
                df_top_km_exec = load_top_km_data()

                if not df_top_km_exec.empty:
                    col_placa_exec = "Placa" if "Placa" in df_top_km_exec.columns else df_top_km_exec.columns[0]

                    col_km_exec = None
                    for col in df_top_km_exec.columns:
                        if "KM" in str(col).upper() or "QUILOMETRAGEM" in str(col).upper():
                            col_km_exec = col
                            break

                    if not col_km_exec and len(df_top_km_exec.columns) > 1:
                        col_km_exec = df_top_km_exec.columns[1]

                    if col_placa_exec and col_km_exec:
                        df_top_km_exec[col_km_exec] = to_float(df_top_km_exec[col_km_exec])

                        # Mantém a mesma correção usada na aba Gestão de Quilometragem.
                        if df_top_km_exec[col_km_exec].max() > 0 and df_top_km_exec[col_km_exec].max() < 3000:
                            df_top_km_exec[col_km_exec] = df_top_km_exec[col_km_exec] * 1000

                        top5_km_exec = (
                            df_top_km_exec
                            .nlargest(5, col_km_exec)
                            .sort_values(col_km_exec, ascending=False)
                            .copy()
                        )

                        # Localiza a coluna de Base/Centro de Custo na mesma base do Top KM.
                        col_base_exec = None
                        for col in top5_km_exec.columns:
                            if str(col).strip().upper() in [
                                "BASE",
                                "CENTRO DE CUSTO",
                                "CENTRO DE CUSTO / BASE",
                                "BASE / CENTRO DE CUSTO"
                            ]:
                                col_base_exec = col
                                break

                        if col_base_exec is None:
                            colunas_aux_exec = [
                                c for c in top5_km_exec.columns
                                if c not in [col_placa_exec, col_km_exec, "KM_Formatado"]
                            ]
                            col_base_exec = colunas_aux_exec[0] if colunas_aux_exec else None

                        if not top5_km_exec.empty:
                            linhas_km = ['<div class="fleet-highlight-list">']

                            for pos, (_, row) in enumerate(top5_km_exec.iterrows(), start=1):
                                placa_exec = str(row[col_placa_exec]).strip().upper()
                                unidade_exec = str(row[col_base_exec]).strip() if col_base_exec is not None else "—"

                                if unidade_exec.upper() in ["NAN", "NONE", "0", "0.0", ""]:
                                    unidade_exec = "—"

                                linhas_km.append(
                                    f'<div class="fleet-highlight-row">'
                                    f'<div class="fleet-pos">{pos}º</div>'
                                    f'<div class="fleet-plate">{placa_exec}</div>'
                                    f'<div class="fleet-unit">📍 {unidade_exec}</div>'
                                    f'<div class="fleet-value">{fmt_br(row[col_km_exec])} km</div>'
                                    f'</div>'
                                )

                            linhas_km.append("</div>")
                            st.markdown("".join(linhas_km), unsafe_allow_html=True)
                        else:
                            st.info("Sem quilometragem total disponível para exibição.")
                    else:
                        st.info("Não foi possível identificar as colunas de placa e quilometragem.")
                else:
                    st.info("Os dados de quilometragem total ainda não puderam ser carregados.")

            with col_manut_rank:
                st.markdown(
                    '<div class="exec-section-title compact" style="margin-bottom:9px;">🔧 Veículos com Maior Custo de Manutenção | 2026</div>',
                    unsafe_allow_html=True
                )

                if not df_rank_veic.empty:
                    rank_manut = (
                        df_rank_veic.groupby("Placa_Normalizada", as_index=False)["Custo de manutenção"]
                        .sum()
                    )
                    rank_manut = rank_manut.merge(unidade_por_placa, on="Placa_Normalizada", how="left")
                    rank_manut = rank_manut[rank_manut["Custo de manutenção"] > 0].nlargest(5, "Custo de manutenção")

                    if not rank_manut.empty:
                        linhas_manut = ['<div class="fleet-highlight-list">']
                        for pos, (_, row) in enumerate(rank_manut.iterrows(), start=1):
                            unidade_rank = row["Unidade_Gestao"] if pd.notna(row["Unidade_Gestao"]) else "—"
                            linhas_manut.append(
                                f'<div class="fleet-highlight-row">'
                                f'<div class="fleet-pos">{pos}º</div>'
                                f'<div class="fleet-plate">{row["Placa_Normalizada"]}</div>'
                                f'<div class="fleet-unit">📍 {unidade_rank}</div>'
                                f'<div class="fleet-value">{fmt_br(row["Custo de manutenção"], True)}</div>'
                                f'</div>'
                            )
                        linhas_manut.append("</div>")
                        st.markdown("".join(linhas_manut), unsafe_allow_html=True)
                    else:
                        st.info("Sem custo de manutenção disponível para as placas físicas da seleção.")
                else:
                    st.info("Sem placas físicas disponíveis na seleção.")

            st.markdown('<div class="exec-divider"></div>', unsafe_allow_html=True)

        with tab_manut:
            # ================= VISÃO MENSAL =================
            st.markdown(f'<div class="manut-section-title">📊 Desempenho Mensal | {mes_sel}/{ano_sel}</div>', unsafe_allow_html=True)

            km_m = df_filtrado_mes_manut['Quilometragem'].sum()
            km_a = df_anterior_manut['Quilometragem'].sum()
            trend_km = ((km_m-km_a)/km_a*100) if km_a > 0 else 0

            custo_m = df_filtrado_mes_manut['Custo de manutenção'].sum()
            custo_a = df_anterior_manut['Custo de manutenção'].sum()
            trend_c = ((custo_m-custo_a)/custo_a*100) if custo_a > 0 else 0

            mask_fisica_mes = df_filtrado_mes_manut["Placa"].astype(str).str.fullmatch(
                r"[A-Z0-9]{7}", case=False, na=False
            )
            df_veiculos_manut_mes = df_filtrado_mes_manut[
                mask_fisica_mes & (df_filtrado_mes_manut["Custo de manutenção"] > 0)
            ].copy()
            veiculos_manut_mes = df_veiculos_manut_mes["Placa"].nunique()
            custo_medio_atendido = custo_m / veiculos_manut_mes if veiculos_manut_mes > 0 else 0

            gasto_manut_acum_aba = df_acumulado_ate_mes_manut["Custo de manutenção"].sum()
            orc_manut_aba = sum(ORCAMENTOS_MANUT_2026.get(inst, 0) for inst in inst_ativas) if ano_sel == 2026 else 0
            perc_manut_aba = (gasto_manut_acum_aba / orc_manut_aba * 100) if orc_manut_aba > 0 else 0

            custo_medio_frota = custo_m / qtd_frota_operacional_motorizada if qtd_frota_operacional_motorizada > 0 else None

            m1, m2 = st.columns(2)
            with m1:
                if custo_a > 0:
                    if trend_c > 0:
                        classe_vs = "vs-alta"
                        icone_vs = "▲"
                    elif trend_c < 0:
                        classe_vs = "vs-baixa"
                        icone_vs = "▼"
                    else:
                        classe_vs = "vs-neutro"
                        icone_vs = "●"

                    texto_vs = (
                        f'Vs mês anterior: '
                        f'<span class="{classe_vs}">'
                        f'{icone_vs} {abs(trend_c):.1f}%</span>'
                    )
                else:
                    texto_vs = "Vs mês anterior: sem base de comparação"

                draw_card("🔧 CUSTO NO MÊS", fmt_br(custo_m, True), texto_vs)
            with m2:
                if ano_sel == 2026 and orc_manut_aba > 0:
                    draw_card(
                        "🎯 ORÇAMENTO CONSUMIDO", f"{perc_manut_aba:.1f}%",
                        f"Orçamento anual: <b>{fmt_br(orc_manut_aba, True)}</b>",
                        progress=perc_manut_aba,
                        progress_text=f"Saldo: {fmt_br(orc_manut_aba-gasto_manut_acum_aba, True)}"
                    )
                else:
                    draw_card("🎯 ORÇAMENTO CONSUMIDO", "—", "Orçamento não cadastrado para o ano")

            st.markdown('<div class="manut-block-spacer"></div>', unsafe_allow_html=True)
            m3, m4 = st.columns(2)
            with m3:
                draw_card("📊 CUSTO MÉDIO POR VEÍCULO DA FROTA",
                          fmt_br(custo_medio_frota, True) if custo_medio_frota is not None else "—",
                          f"{fmt_br(qtd_frota_operacional_motorizada)} veículos cadastrados (próprios e terceirizados)")
            with m4:
                draw_card("📊 CUSTO MÉDIO POR VEÍCULO ATENDIDO",
                          fmt_br(custo_medio_atendido, True) if veiculos_manut_mes > 0 else "—",
                          f"{fmt_br(veiculos_manut_mes)} veículos com manutenção no mês")

            st.markdown('<div class="manut-block-spacer"></div>', unsafe_allow_html=True)
            
            g1, g2 = st.columns(2)
            
            mask_veiculos_reais = (
                (~df_filtrado_mes_manut["Placa"].astype(str).str.contains("COMBUS|SEGUR|FINANC|CONSÓRC|RASTR|LOGIST|MANUT|MENSAL|TAXA", case=False, na=True)) &
                (df_filtrado_mes_manut["Placa"].astype(str).str.strip() != "") &
                (df_filtrado_mes_manut["Placa"].astype(str).str.upper() != "NAN") &
                (df_filtrado_mes_manut["Placa"].astype(str).str.strip() != "0")
            )
            df_top10 = df_filtrado_mes_manut[mask_veiculos_reais]

            with g1:
                st.markdown('<div class="chart-title">Top 10 veículos | Maior Quilometragem no Mês</div>', unsafe_allow_html=True)
                top10_km = df_top10[df_top10['Quilometragem'] > 0].nlargest(10, 'Quilometragem').sort_values('Quilometragem', ascending=True)
                
                if not top10_km.empty:
                    top10_km['Placa_Base'] = "<b>" + top10_km['Placa'] + "</b><br><span style='font-size:11.5px; color:#60758A; font-weight:normal;'>" + top10_km['Base'] + "</span>"
                    fig_km = px.bar(top10_km, x='Quilometragem', y='Placa_Base', orientation='h', text='Quilometragem', color_discrete_sequence=['#0288D1'])
                    fig_km.update_traces(texttemplate='<b>%{text:,.0f}</b>', textposition='outside', textfont=dict(size=13, color='#263238'), cliponaxis=False)
                    max_km = top10_km['Quilometragem'].max() if not top10_km.empty else 1
                    fig_km.update_layout(height=510, separators=',.', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(r=125, l=10, t=10, b=5), xaxis=dict(showticklabels=False, showgrid=False, zeroline=False, title=None, range=[0, max_km * 1.34]), yaxis=dict(automargin=True, tickfont=dict(size=13, color='#455A64', family="Arial, sans-serif"), title=""))
                    st.plotly_chart(fig_km, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("Nenhum dado para exibir neste mês.")
                
            with g2:
                st.markdown('<div class="chart-title">Top 10 veículos | Maior Custo de Manutenção no Mês</div>', unsafe_allow_html=True)
                top10_custo = df_top10[df_top10['Custo de manutenção'] > 0].nlargest(10, 'Custo de manutenção').sort_values('Custo de manutenção', ascending=True)
                
                if not top10_custo.empty and top10_custo['Custo de manutenção'].sum() > 0:
                    top10_custo['Placa_Base'] = "<b>" + top10_custo['Placa'] + "</b><br><span style='font-size:11.5px; color:#60758A; font-weight:normal;'>" + top10_custo['Base'] + "</span>"
                    fig_custo = px.bar(top10_custo, x='Custo de manutenção', y='Placa_Base', orientation='h', text='Custo de manutenção', color_discrete_sequence=['#F57C00'])
                    fig_custo.update_traces(texttemplate='<b>R$ %{text:,.2f}</b>', textposition='outside', textfont=dict(size=13, color='#263238'), cliponaxis=False)
                    max_c = top10_custo['Custo de manutenção'].max() if not top10_custo.empty else 1
                    fig_custo.update_layout(height=510, separators=',.', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(r=140, l=10, t=10, b=5), xaxis=dict(showticklabels=False, showgrid=False, zeroline=False, title=None, range=[0, max_c * 1.38]), yaxis=dict(automargin=True, tickfont=dict(size=13, color='#455A64', family="Arial, sans-serif"), title=""))
                    st.plotly_chart(fig_custo, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.info("Nenhum custo lançado neste mês.")

            st.markdown('<div class="manut-divider"></div>', unsafe_allow_html=True)

            # ================= VISÃO ACUMULADA =================
            st.markdown(f'<div class="manut-section-title">📈 Desempenho Acumulado | {ano_sel}</div>', unsafe_allow_html=True)
            
            ca1, ca2, ca3 = st.columns(3)
            with ca1:
                if ano_sel == 2026:
                    orc_total_manut = sum(ORCAMENTOS_MANUT_2026.get(inst, 0) for inst in inst_ativas)
                    saldo_manut = orc_total_manut - gasto_manut_acum
                    perc_manut = (gasto_manut_acum / orc_total_manut * 100) if orc_total_manut > 0 else 0
                    sub_manut = f"Orçamento Anual: <b>{fmt_br(orc_total_manut, True)}</b>"
                    prog_text_manut = f"{perc_manut:.1f}% &middot; Saldo {fmt_br(saldo_manut, True)}"
                    draw_card("EXECUÇÃO MANUT. (ACUMULADO)", fmt_br(gasto_manut_acum, True), sub_manut, progress=perc_manut, progress_text=prog_text_manut)
                else:
                    sub_manut = "Orçamento Anual: <b>A definir</b>"
                    draw_card("CUSTO DE MANUT. (ACUMULADO)", fmt_br(gasto_manut_acum, True), sub_manut)
                
            with ca2:
                km_acumulado = df_acumulado_ate_mes_manut['Quilometragem'].sum()
                sub_km = f"Total rodado em {ano_sel} até {mes_sel}"
                draw_card("QUILOMETRAGEM ACUMULADA", fmt_br(km_acumulado), subtext=sub_km, is_lower_better=False)


            with ca3:
                # Apenas placas físicas que tiveram manutenção > 0 no período acumulado.
                df_veic_manut_acum = df_acumulado_ate_mes_manut[
                    (df_acumulado_ate_mes_manut["Custo de manutenção"].fillna(0) > 0) &
                    (df_acumulado_ate_mes_manut["Placa"].astype(str).str.fullmatch(
                        r"[A-Z0-9]{7}", case=False, na=False
                    ))
                ].copy()

                qtd_veic_manut_acum = df_veic_manut_acum["Placa"].nunique()
                media_veic_manut = (
                    gasto_manut_acum / qtd_veic_manut_acum
                    if qtd_veic_manut_acum > 0 else 0
                )

                draw_card(
                    "MÉDIA POR VEÍCULO EM MANUTENÇÃO",
                    fmt_br(media_veic_manut, True),
                    subtext=f"{fmt_br(qtd_veic_manut_acum)} veículos com manutenção em {ano_sel} até {mes_sel}"
                )
            
            st.markdown('<div class="manut-divider"></div>', unsafe_allow_html=True)
            
            st.markdown(
                f'<div class="chart-title">Evolução Mensal do Custo de Manutenção | {ano_sel}</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div class="km-section-subtitle" style="margin-top:-10px;margin-bottom:10px;">'
                'Quantidade de veículos com manutenção no mês e respectivo custo mensal.'
                '</div>',
                unsafe_allow_html=True
            )

            # Cada placa física conta apenas uma vez no mês, mesmo com vários lançamentos.
            # O gráfico apresenta custo como indicador principal e veículos atendidos como apoio.
            df_evol_manut = df_acumulado_ate_mes_manut[
                (df_acumulado_ate_mes_manut["Custo de manutenção"].fillna(0) > 0) &
                (df_acumulado_ate_mes_manut["Placa"].astype(str).str.fullmatch(
                    r"[A-Z0-9]{7}", case=False, na=False
                ))
            ].copy()

            # Dicionário local: meses_pt usado no tratamento inicial dos dados
            # pertence a outro escopo e não fica disponível nesta rotina da aba.
            nomes_meses_pt = {
                1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
                5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
                9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
            }
            meses_grafico = pd.DataFrame({"Mes_Num": range(1, mes_num_atual + 1)})
            meses_grafico["Mes_Nome"] = meses_grafico["Mes_Num"].map(nomes_meses_pt)

            if not df_evol_manut.empty:
                evol_veiculos = (
                    df_evol_manut
                    .groupby("Mes_Num", as_index=False)
                    .agg(
                        Veiculos=("Placa", "nunique"),
                        Custo_Mensal=("Custo de manutenção", "sum")
                    )
                )
            else:
                evol_veiculos = pd.DataFrame(
                    columns=["Mes_Num", "Veiculos", "Custo_Mensal"]
                )

            evol_veiculos = meses_grafico.merge(
                evol_veiculos, on="Mes_Num", how="left"
            )
            evol_veiculos["Veiculos"] = evol_veiculos["Veiculos"].fillna(0).astype(int)
            evol_veiculos["Custo_Mensal"] = evol_veiculos["Custo_Mensal"].fillna(0)

            if not evol_veiculos.empty:
                fig_evol = go.Figure()

                fig_evol.add_trace(go.Bar(
                    x=evol_veiculos["Mes_Nome"],
                    y=evol_veiculos["Custo_Mensal"],
                    name="Custo mensal",
                    marker=dict(color="#1A237E"),
                    # Valores financeiros e quantidade aparecem somente no hover.
                    customdata=evol_veiculos[["Veiculos"]].to_numpy(),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Custo de manutenção: R$ %{y:,.2f}<br>"
                        "Veículos atendidos: %{customdata[0]}"
                        "<extra></extra>"
                    )
                ))

                fig_evol.add_trace(go.Scatter(
                    x=evol_veiculos["Mes_Nome"],
                    y=evol_veiculos["Veiculos"],
                    name="Veículos atendidos",
                    mode="lines+markers",
                    yaxis="y2",
                    line=dict(color="#E58A26", width=2.5),
                    marker=dict(size=7, color="#E58A26", line=dict(color="#FFFFFF", width=1)),
                    hovertemplate="<b>%{x}</b><br>Veículos atendidos: %{y}<extra></extra>"
                ))

                max_custo_graf = float(evol_veiculos["Custo_Mensal"].max())
                max_veiculos_graf = int(evol_veiculos["Veiculos"].max())

                fig_evol.update_layout(
                    height=350,
                    autosize=True,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(r=18, l=58, t=34, b=42),
                    font=dict(family="Arial, sans-serif", size=11, color="#455A64"),
                    # Espaçamento maior deixa as barras mais estreitas e prepara o gráfico para 12 meses.
                    bargap=0.58,
                    hovermode="closest",
                    legend=dict(
                        orientation="h", yanchor="bottom", y=1.02,
                        xanchor="right", x=1, font=dict(size=10)
                    ),
                    yaxis=dict(
                        title=dict(text="Custo mensal (R$)", font=dict(size=11)),
                        showgrid=True,
                        gridcolor="#E5EAF0",
                        zeroline=False,
                        rangemode="tozero",
                        range=[0, max_custo_graf * 1.22 if max_custo_graf > 0 else 1],
                        tickformat="~s",
                        separatethousands=True,
                        tickfont=dict(size=10)
                    ),
                    yaxis2=dict(
                        # Eixo secundário continua calculando a escala da linha,
                        # mas fica oculto para eliminar a coluna vertical no lado direito.
                        overlaying="y",
                        side="right",
                        showgrid=False,
                        showticklabels=False,
                        ticks="",
                        title_text="",
                        rangemode="tozero",
                        range=[0, max(1, max_veiculos_graf * 1.25)]
                    ),
                    xaxis=dict(
                        title="",
                        showgrid=False,
                        tickfont=dict(size=10),
                        automargin=True
                    ),
                    showlegend=True,
                    separators=",."
                )

                st.plotly_chart(
                    fig_evol,
                    use_container_width=True,
                    config={"displayModeBar": False, "responsive": True}
                )
            else:
                st.info("Sem dados mensais de manutenção para a seleção atual.")

            st.markdown('<div class="manut-divider"></div>', unsafe_allow_html=True)
            if inst_sel == "AMES":
                rotulo_unid_manut = "Bases Sociais"
            elif inst_sel == "IAV":
                rotulo_unid_manut = "Centros de Custo"
            else:
                rotulo_unid_manut = "Bases / Centros de Custo"

            st.markdown(
                f'<div class="chart-title">Top 10 {rotulo_unid_manut} | Maior Custo de Manutenção Acumulado</div>',
                unsafe_allow_html=True
            )
            df_rank_acum = df_acumulado_ate_mes_manut.copy()
            df_rank_acum["Unidade_Ranking"] = df_rank_acum[col_cc].apply(limpar_unidade)

            custo_total_manut_rank = df_rank_acum["Custo de manutenção"].sum()

            custo_base_acum = (
                df_rank_acum
                .groupby("Unidade_Ranking", as_index=False)["Custo de manutenção"]
                .sum()
            )
            custo_base_acum = custo_base_acum[
                custo_base_acum["Custo de manutenção"] > 0
            ].copy()

            if not custo_base_acum.empty and custo_total_manut_rank > 0:
                custo_base_acum["Participação"] = (
                    custo_base_acum["Custo de manutenção"] / custo_total_manut_rank * 100
                )

                custo_base_acum = (
                    custo_base_acum
                    .nlargest(10, "Custo de manutenção")
                    .sort_values("Custo de manutenção", ascending=True)
                )

                # Rótulo das barras: somente o custo acumulado.
                custo_base_acum["Rotulo_Profissional"] = custo_base_acum["Custo de manutenção"].apply(
                    lambda v: fmt_br(v, True)
                )

                fig_base_acum = go.Figure()
                fig_base_acum.add_trace(go.Bar(
                    x=custo_base_acum["Custo de manutenção"],
                    y=custo_base_acum["Unidade_Ranking"],
                    orientation="h",
                    marker_color="#F57C00",
                    text=custo_base_acum["Rotulo_Profissional"],
                    textposition="outside",
                    textfont=dict(size=13.5, color="#263238"),
                    cliponaxis=False,
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Manutenção acumulada: R$ %{x:,.2f}"
                        "<extra></extra>"
                    ),
                    showlegend=False
                ))

                max_cb = custo_base_acum["Custo de manutenção"].max()
                fig_base_acum.update_layout(
                    height=465,
                    separators=",.",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(r=190, l=12, t=8, b=4),
                    font=dict(family='Arial, sans-serif', size=13, color='#455A64'),
                    showlegend=False,
                    xaxis=dict(
                        showticklabels=False,
                        showgrid=False,
                        zeroline=False,
                        range=[0, max_cb * 1.46]
                    ),
                    yaxis=dict(
                        title="",
                        automargin=True,
                        tickfont=dict(size=13, color="#455A64", family="Arial, sans-serif")
                    )
                )

                st.plotly_chart(
                    fig_base_acum,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )
            else:
                st.info("Sem custo de manutenção acumulado para exibir nesta seleção.")

        with tab_comb:
            st.markdown(f'<div class="manut-section-title">⛽ Desempenho de Combustível | {mes_sel}/{ano_sel}</div>', unsafe_allow_html=True)

            # Combustível é controlado financeiramente pelas placas digitais.
            df_comb = df_base[df_base["Placa"].astype(str).str.contains("COMBUST", case=False, na=False)].copy()
            df_comb_mes = df_comb[df_comb["Mes_Num"] == mes_num_atual].copy()
            df_comb_acum = df_comb[df_comb["Mes_Num"] <= mes_num_atual].copy()
            df_comb_ant = df_comb[df_comb["Mes_Num"] == (mes_num_atual - 1)].copy() if mes_num_atual > 1 else df_comb.iloc[0:0].copy()

            # Unidade de gestão usada nos rankings de combustível.
            # Criada logo no início para estar disponível em todos os blocos.
            df_comb_mes["Unidade_Comb"] = df_comb_mes[col_cc].apply(limpar_unidade)
            df_comb_acum["Unidade_Comb"] = df_comb_acum[col_cc].apply(limpar_unidade)
            if not df_comb_ant.empty:
                df_comb_ant["Unidade_Comb"] = df_comb_ant[col_cc].apply(limpar_unidade)

            custo_comb_mes = df_comb_mes["Custo de combustível"].sum()
            custo_comb_ant = df_comb_ant["Custo de combustível"].sum()
            custo_comb_acum = df_comb_acum["Custo de combustível"].sum()
            var_comb = ((custo_comb_mes - custo_comb_ant) / custo_comb_ant * 100) if custo_comb_ant > 0 else 0

            df_comb_mes["Unidade_Comb"] = df_comb_mes[col_cc].apply(limpar_unidade)
            unidades_gasto_mes = df_comb_mes.loc[
                df_comb_mes["Custo de combustível"] > 0, "Unidade_Comb"
            ].nunique()

            orc_comb_aba = sum(
                ORCAMENTOS_COMB_2026.get(inst, 0) for inst in inst_ativas
            ) if ano_sel == 2026 else 0
            perc_comb_aba = (custo_comb_acum / orc_comb_aba * 100) if orc_comb_aba > 0 else 0

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                if custo_comb_ant > 0:
                    if var_comb > 0:
                        classe_comb, icone_comb = "vs-alta", "▲"
                    elif var_comb < 0:
                        classe_comb, icone_comb = "vs-baixa", "▼"
                    else:
                        classe_comb, icone_comb = "vs-neutro", "●"
                    sub_comb = (
                        f'Vs mês anterior: <span class="{classe_comb}">'
                        f'{icone_comb} {abs(var_comb):.1f}%</span>'
                    )
                else:
                    sub_comb = "Vs mês anterior: sem base de comparação"
                draw_card("⛽ CUSTO NO MÊS", fmt_br(custo_comb_mes, True), sub_comb)

            with c2:
                draw_card(
                    "💰 CUSTO ACUMULADO",
                    fmt_br(custo_comb_acum, True),
                    f"Até {mes_sel}/{ano_sel}"
                )

            with c3:
                draw_card(
                    "📍 UNIDADES COM GASTO",
                    fmt_br(unidades_gasto_mes),
                    "Bases/Centros de Custo no mês",
                    is_lower_better=False
                )

            with c4:
                if ano_sel == 2026 and orc_comb_aba > 0:
                    draw_card(
                        "🎯 ORÇAMENTO CONSUMIDO",
                        f"{perc_comb_aba:.1f}%",
                        f"Orçamento anual: <b>{fmt_br(orc_comb_aba, True)}</b>",
                        progress=perc_comb_aba,
                        progress_text=f"Saldo: {fmt_br(orc_comb_aba-custo_comb_acum, True)}"
                    )
                else:
                    draw_card(
                        "🎯 ORÇAMENTO CONSUMIDO",
                        "—",
                        "Orçamento não cadastrado para o ano"
                    )

            st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)

            if inst_sel == "AMES":
                rotulo_comb = "Bases Sociais"
            elif inst_sel == "IAV":
                rotulo_comb = "Centros de Custo"
            else:
                rotulo_comb = "Bases / Centros de Custo"

            g1, g2 = st.columns(2)

            with g1:
                st.markdown(
                    f'<div class="chart-title">Top 10 {rotulo_comb} | Maior Custo de Combustível no Mês</div>',
                    unsafe_allow_html=True
                )
                rank_mes = (
                    df_comb_mes.groupby("Unidade_Comb", as_index=False)["Custo de combustível"]
                    .sum()
                )
                rank_mes = rank_mes[rank_mes["Custo de combustível"] > 0].nlargest(
                    10, "Custo de combustível"
                ).sort_values("Custo de combustível", ascending=True)

                if not rank_mes.empty:
                    fig_cm = px.bar(
                        rank_mes,
                        x="Custo de combustível",
                        y="Unidade_Comb",
                        orientation="h",
                        text="Custo de combustível",
                        color_discrete_sequence=["#0288D1"]
                    )
                    fig_cm.update_traces(
                        texttemplate="<b>R$ %{text:,.2f}</b>",
                        textposition="outside",
                        textfont=dict(size=13, color="#263238"),
                        cliponaxis=False
                    )
                    max_cm = rank_mes["Custo de combustível"].max()
                    fig_cm.update_layout(
                        height=480, separators=",.",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(r=150, l=12, t=10, b=5),
                        font=dict(family='Arial, sans-serif', size=13, color='#455A64'),
                        showlegend=False,
                        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False, range=[0, max_cm*1.42]),
                        yaxis=dict(title="", automargin=True, tickfont=dict(size=13, color="#455A64", family="Arial, sans-serif"))
                    )
                    st.plotly_chart(fig_cm, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info("Sem custo de combustível no mês para esta seleção.")

            with g2:
                st.markdown(
                    f'<div class="chart-title">Top 10 {rotulo_comb} | Maior Custo de Combustível Acumulado</div>',
                    unsafe_allow_html=True
                )
                rank_ac = (
                    df_comb_acum.groupby("Unidade_Comb", as_index=False)["Custo de combustível"]
                    .sum()
                )
                rank_ac = rank_ac[rank_ac["Custo de combustível"] > 0].copy()
                total_rank_ac = rank_ac["Custo de combustível"].sum()

                if not rank_ac.empty and total_rank_ac > 0:
                    rank_ac["Participação"] = rank_ac["Custo de combustível"] / total_rank_ac * 100
                    rank_ac = rank_ac.nlargest(10, "Custo de combustível").sort_values(
                        "Custo de combustível", ascending=True
                    )
                    fig_ca = go.Figure(go.Bar(
                        x=rank_ac["Custo de combustível"],
                        y=rank_ac["Unidade_Comb"],
                        orientation="h",
                        marker_color="#0288D1",
                        text=rank_ac["Custo de combustível"],
                        texttemplate="<b>R$ %{text:,.2f}</b>",
                        textposition="outside",
                        textfont=dict(size=13, color="#263238"),
                        cliponaxis=False,
                        hovertemplate=(
                            "<b>%{y}</b><br>Custo acumulado: R$ %{x:,.2f}<extra></extra>"
                        )
                    ))
                    max_ca = rank_ac["Custo de combustível"].max()
                    fig_ca.update_layout(
                        height=480, separators=",.",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(r=150, l=12, t=10, b=5),
                        font=dict(family='Arial, sans-serif', size=13, color='#455A64'),
                        showlegend=False,
                        xaxis=dict(showticklabels=False, showgrid=False, zeroline=False, range=[0, max_ca*1.42]),
                        yaxis=dict(title="", automargin=True, tickfont=dict(size=13, color="#455A64", family="Arial, sans-serif"))
                    )
                    st.plotly_chart(fig_ca, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info("Sem custo acumulado de combustível para esta seleção.")

            st.markdown("---")
            st.markdown(
                f'<div class="chart-title">Evolução Mensal do Custo de Combustível | {ano_sel}</div>',
                unsafe_allow_html=True
            )

            evol_comb_inst = (
                df_comb_acum.groupby(["Mes_Num", "Mes_Nome", "Instituição"])["Custo de combustível"]
                .sum().reset_index().sort_values("Mes_Num")
            )
            evol_comb_total = (
                df_comb_acum.groupby(["Mes_Num", "Mes_Nome"])["Custo de combustível"]
                .sum().reset_index().sort_values("Mes_Num")
            )

            if not evol_comb_inst.empty and not evol_comb_total.empty:
                media_comb = evol_comb_total["Custo de combustível"].mean()

                fig_ec = px.line(
                    evol_comb_inst,
                    x="Mes_Nome",
                    y="Custo de combustível",
                    color="Instituição",
                    markers=True,
                    text="Custo de combustível",
                    color_discrete_map={"AMES": "#0288D1", "IAV": "#F57C00"}
                )
                fig_ec.update_traces(
                    texttemplate="<b>R$ %{text:,.0f}</b>",
                    textposition="top center",
                    textfont=dict(size=12, family="Arial, sans-serif", color="#455A64"),
                    line=dict(width=3),
                    marker=dict(size=9)
                )
                fig_ec.add_hline(
                    y=media_comb,
                    line_dash="dash",
                    line_color="#78909C",
                    line_width=1.5,
                    annotation_text=f"Média mensal total: {fmt_br(media_comb, True)}",
                    annotation_position="bottom right",
                    annotation_font=dict(size=12, color="#546E7A", family="Arial, sans-serif")
                )
                max_ec = max(evol_comb_inst["Custo de combustível"].max(), media_comb)
                fig_ec.update_layout(
                    height=440, separators=",.",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(r=20, l=12, t=42, b=8),
                    font=dict(family="Arial, sans-serif", size=13, color="#455A64"),
                    yaxis=dict(
                        title="Custo no Mês (R$)",
                        showgrid=True,
                        gridcolor="#E0E0E0",
                        range=[0, max_ec*1.30]
                    ),
                    xaxis=dict(title="", tickfont=dict(size=13)),
                    legend=dict(
                        orientation="h", yanchor="bottom", y=1.02,
                        xanchor="right", x=1, title=""
                    )
                )
                st.plotly_chart(fig_ec, use_container_width=True, config={"displayModeBar": False})

                if len(evol_comb_total) >= 2:
                    atual = float(evol_comb_total.iloc[-1]["Custo de combustível"])
                    anterior = float(evol_comb_total.iloc[-2]["Custo de combustível"])
                    nome_atual = str(evol_comb_total.iloc[-1]["Mes_Nome"])
                    nome_ant = str(evol_comb_total.iloc[-2]["Mes_Nome"])

                    if anterior > 0:
                        var_ec = (atual-anterior)/anterior*100
                        if var_ec > 0:
                            classe_ec, icone_ec = "vs-alta", "▲"
                        elif var_ec < 0:
                            classe_ec, icone_ec = "vs-baixa", "▼"
                        else:
                            classe_ec, icone_ec = "vs-neutro", "●"

                        st.markdown(
                            f'<div style="font-size:12.5px;color:#455A64;margin-top:-8px;">'
                            f'{nome_atual} vs {nome_ant}: '
                            f'<span class="{classe_ec}">{icone_ec} {abs(var_ec):.1f}%</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
            else:
                st.info("Sem dados mensais de combustível para a seleção atual.")

        with tab_seg:
            st.markdown(f'<div class="manut-section-title">🛡️ Seguro/Rastreadores | {ano_sel}</div>', unsafe_allow_html=True)
            df_fixos_acum = df_base[df_base["Mes_Num"] <= mes_num_atual]
            
            gasto_seguro = df_fixos_acum["Custo de seguro"].sum()
            gasto_rastreador = df_fixos_acum["Custo de Rastreador"].sum()
            
            cf1, cf2 = st.columns(2)
            
            with cf1:
                if ano_sel == 2026:
                    orc_seguro = sum(ORCAMENTOS_SEGURO_2026.get(inst, 0) for inst in inst_ativas)
                    saldo_seguro = orc_seguro - gasto_seguro
                    perc_seguro = (gasto_seguro / orc_seguro * 100) if orc_seguro > 0 else 0
                    sub_seguro = f"Orçamento Anual: <b>{fmt_br(orc_seguro, True)}</b>"
                    prog_text_seguro = f"{perc_seguro:.1f}% &middot; Saldo {fmt_br(saldo_seguro, True)}"
                    draw_card("EXECUÇÃO SEGURO DE VEÍCULOS", fmt_br(gasto_seguro, True), sub_seguro, progress=perc_seguro, progress_text=prog_text_seguro)
                else:
                    sub_seguro = "Orçamento Anual: <b>A definir</b>"
                    draw_card("CUSTO COM SEGURO", fmt_br(gasto_seguro, True), sub_seguro)

            with cf2:
                if ano_sel == 2026:
                    orc_rastreador = sum(ORCAMENTOS_RASTREADOR_2026.get(inst, 0) for inst in inst_ativas)
                    saldo_rastreador = orc_rastreador - gasto_rastreador
                    perc_rastreador = (gasto_rastreador / orc_rastreador * 100) if orc_rastreador > 0 else 0
                    sub_rastreador = f"Orçamento Anual: <b>{fmt_br(orc_rastreador, True)}</b>"
                    prog_text_rastreador = f"{perc_rastreador:.1f}% &middot; Saldo {fmt_br(saldo_rastreador, True)}"
                    draw_card("EXECUÇÃO RASTREADOR", fmt_br(gasto_rastreador, True), sub_rastreador, progress=perc_rastreador, progress_text=prog_text_rastreador)
                else:
                    sub_rastreador = "Orçamento Anual: <b>A definir</b>"
                    draw_card("CUSTO COM RASTREADOR", fmt_br(gasto_rastreador, True), sub_rastreador)
                
            st.markdown("---")
            st.markdown('<div class="chart-title">Evolução Mensal de Seguro e Rastreadores</div>', unsafe_allow_html=True)
            
            evol_fixos = df_fixos_acum.groupby(['Mes_Nome', 'Mes_Num'])[['Custo de seguro', 'Custo de Rastreador']].sum().reset_index().sort_values('Mes_Num')
            evol_fixos_melted = evol_fixos.melt(id_vars=['Mes_Nome', 'Mes_Num'], 
                                                value_vars=['Custo de seguro', 'Custo de Rastreador'], 
                                                var_name='Tipo Despesa', 
                                                value_name='Custo')
            
            evol_fixos_melted['Tipo Despesa'] = evol_fixos_melted['Tipo Despesa'].map({'Custo de seguro': 'Seguro', 'Custo de Rastreador': 'Rastreador'})
            
            if evol_fixos_melted['Custo'].sum() > 0:
                fig_fixos = px.bar(evol_fixos_melted, x='Mes_Nome', y='Custo', color='Tipo Despesa', barmode='group', color_discrete_map={"Seguro": "#1A237E", "Rastreador": "#0288D1"})
                
                max_f = evol_fixos_melted['Custo'].max()
                fig_fixos.update_layout(
                    height=420,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    margin=dict(l=12, r=20, t=40, b=8),
                    font=dict(family="Arial, sans-serif", size=13, color="#455A64"),
                    yaxis=dict(
                        title=dict(text="Custo (R$)", font=dict(size=12)),
                        tickfont=dict(size=12.5),
                        showgrid=True,
                        gridcolor='#E6ECF2',
                        range=[0, max_f * 1.34]
                    ),
                    xaxis=dict(title="", tickfont=dict(size=13)),
                    legend=dict(
                        orientation="h", yanchor="bottom", y=1.02,
                        xanchor="right", x=1, title="", font=dict(size=13)
                    ),
                    separators=',.'
                )

                fig_fixos.update_traces(
                    texttemplate='<b>R$ %{y:,.2f}</b>',
                    textposition='outside',
                    textfont=dict(size=12.5, family="Arial, sans-serif", color="#263238"),
                    cliponaxis=False
                )
                st.plotly_chart(fig_fixos, use_container_width=True)
            else:
                st.info("Nenhum custo de Seguro ou Rastreador lançado nestes meses.")

            # Consulta de seguro realizado por unidade, vinculada aos filtros gerais.
            st.markdown('<div class="manut-divider"></div>', unsafe_allow_html=True)
            st.markdown('<div class="manut-section-title">Consulta de Seguro por Base / Centro de Custo</div>', unsafe_allow_html=True)
            seg_ano = ano_sel
            seg_mes = mes_sel

            seg_meses = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
            seg_periodo = list(range(1, mes_num_atual + 1))
            seg_nomes = [seg_meses[i - 1] for i in seg_periodo]
            # A base completa já respeita ano, instituição e centro de custo da barra lateral.
            # Somente placas digitais iniciadas por SEGURO integram esta consulta.
            seg_mask = df_base_completa['Placa'].astype(str).str.strip().str.upper().str.startswith('SEGURO', na=False)
            seg_dados = df_base_completa.loc[seg_mask & df_base_completa['Mes_Num'].isin(seg_periodo)].copy()
            seg_dados['_unidade_seg'] = seg_dados[col_cc].fillna('').astype(str).str.strip()
            seg_dados['_unidade_seg'] = seg_dados['_unidade_seg'].replace(r'(?i)^(nan|none|0|0\.0)?$', 'Não informado', regex=True)
            seg_mov = seg_dados.loc[seg_dados['Custo de seguro'] != 0]
            seg_mensal = seg_dados.groupby('Mes_Num')['Custo de seguro'].sum().reindex(seg_periodo, fill_value=0)
            seg_total = seg_mensal.sum()
            seg_valor_mes = seg_mensal.loc[mes_num_atual]
            seg_nmeses = seg_mov['Mes_Num'].nunique()
            seg_media = seg_total / seg_nmeses if seg_nmeses else 0

            seg_c1, seg_c2 = st.columns(2, gap="small")
            with seg_c1:
                draw_card('VALOR REALIZADO NO MÊS', fmt_br(seg_valor_mes, True), f'{seg_mes} / {seg_ano}')
            with seg_c2:
                draw_card('MÉDIA MENSAL DE SEGURO', fmt_br(seg_media, True), f'Até {seg_mes} · {seg_nmeses} mês(es) com movimentação')

            if seg_mov.empty:
                st.info('Nenhum lançamento de seguro encontrado para esta seleção.')

            # Exportação do histórico e detalhamento pela mesma seleção principal.
            seg_export = seg_dados.groupby(['Instituição', '_unidade_seg', 'Mes_Num'])['Custo de seguro'].sum().unstack(fill_value=0).reindex(columns=seg_periodo, fill_value=0)
            seg_export.columns = seg_nomes
            seg_export['Total acumulado'] = seg_export.sum(axis=1)
            seg_export = seg_export.reset_index().rename(columns={'_unidade_seg': 'Base / Centro de Custo'})
            seg_export.insert(0, 'Ano', seg_ano)
            # Ordem alfabética pelo nome exibido da unidade, sem alterar a grafia nem os agrupamentos.
            seg_export = seg_export.sort_values(
                ['Base / Centro de Custo', 'Instituição'],
                key=lambda serie: serie.astype(str).map(
                    lambda nome: ''.join(
                        c for c in unicodedata.normalize('NFD', nome.casefold())
                        if not unicodedata.combining(c)
                    )
                )
            )
            if not seg_export.empty:
                # Mesmo espaçamento entre cards e subseções do Raio-X da Base.
                st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)
                st.markdown('<div class="rx-section-title" style="min-height:40px;">Detalhamento por Base / Centro de Custo</div>', unsafe_allow_html=True)
                seg_resumo = seg_export[['Instituição', 'Base / Centro de Custo', seg_nomes[-1], 'Total acumulado']].rename(columns={seg_nomes[-1]: f'{seg_mes} (R$)'})
                # Reutiliza o padrão visual das tabelas executivas do Raio-X da Base.
                linhas_seg_html = []
                for _, r in seg_resumo.iterrows():
                    linhas_seg_html.append(
                        "<tr>"
                        f"<td class='rx-left'>{html.escape(str(r['Instituição']))}</td>"
                        f"<td class='rx-left'>{html.escape(str(r['Base / Centro de Custo']))}</td>"
                        f"<td class='rx-num'>{fmt_br(r[f'{seg_mes} (R$)'], True)}</td>"
                        f"<td class='rx-num rx-total'>{fmt_br(r['Total acumulado'], True)}</td>"
                        "</tr>"
                    )

                tabela_seg_html = (
                    '<div class="rx-table-card">'
                    '<div class="rx-table-scroll rx-detail-scroll">'
                    '<table class="rx-table">'
                    '<thead><tr>'
                    '<th>Instituição</th>'
                    '<th>Base / Centro de Custo</th>'
                    f'<th style="text-align:right;">{html.escape(seg_mes)} (R$)</th>'
                    '<th style="text-align:right;">Total acumulado</th>'
                    '</tr></thead>'
                    f'<tbody>{"".join(linhas_seg_html)}</tbody>'
                    '</table></div></div>'
                )
                st.markdown(tabela_seg_html, unsafe_allow_html=True)

                # Mesmo respiro entre a relação e a ação de download do Raio-X.
                st.markdown('<div class="rx-download-spacer"></div>', unsafe_allow_html=True)

            st.download_button('Baixar consulta de seguro (CSV)', data=seg_export.to_csv(index=False, sep=';', decimal=',', float_format='%.2f').encode('utf-8-sig'), file_name=f'seguro_realizado_{seg_ano}_ate_{mes_num_atual:02d}.csv', mime='text/csv', key='download_seg_consulta')

        with tab_raiox:
            # Nomenclatura institucional
            if inst_sel == "AMES":
                rotulo_rx = "Base Social"
            elif inst_sel == "IAV":
                rotulo_rx = "Centro de Custo"
            else:
                rotulo_rx = "Unidade"

            @st.dialog(f"🔎 Detalhamento Dinâmico da {rotulo_rx}", width="large")
            def abrir_visao_dinamica_rx(df_base_dlg, nome_base_dlg, mes_sel_dlg, mes_num_dlg, ano_dlg, rotulo_dlg):
                st.markdown(
                    f'<div style="color:#1A237E;font-size:17px;font-weight:800;margin-bottom:2px;">📍 {html.escape(str(nome_base_dlg))}</div>'
                    f'<div style="color:#607D8B;font-size:12.5px;font-weight:600;margin-bottom:12px;">'
                    f'{html.escape(str(rotulo_dlg))} · Manutenção por placa e combustível da base'
                    f'</div>',
                    unsafe_allow_html=True
                )

                meses_disp_df = (
                    df_base_dlg[df_base_dlg["Mes_Num"] <= mes_num_dlg][["Mes_Num", "Mes_Nome"]]
                    .dropna()
                    .drop_duplicates()
                    .sort_values("Mes_Num")
                )
                lista_meses_dlg = meses_disp_df["Mes_Nome"].tolist()
                opcoes_periodo = [
                    f"Mês selecionado ({mes_sel_dlg})",
                    f"Acumulado até {mes_sel_dlg}"
                ] + [f"Mês: {m}" for m in lista_meses_dlg if m != mes_sel_dlg]

                f_col1, f_col2, f_col3 = st.columns([1.4, 1.1, 1.0], gap="small")
                with f_col1:
                    periodo_sel = st.selectbox("📅 Período:", opcoes_periodo, key="dlg_rx_periodo")
                with f_col2:
                    busca_placa = st.text_input("🚘 Filtrar placa:", placeholder="Ex: ABC1D23", key="dlg_rx_busca")
                with f_col3:
                    st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
                    ocultar_zeradas = st.checkbox("Só placas com gasto", value=False, key="dlg_rx_zeros")

                if periodo_sel.startswith("Acumulado"):
                    df_periodo = df_base_dlg[df_base_dlg["Mes_Num"] <= mes_num_dlg].copy()
                    subtitulo_periodo = f"Acumulado de {ano_dlg} até {mes_sel_dlg}"
                elif periodo_sel.startswith("Mês selecionado"):
                    df_periodo = df_base_dlg[df_base_dlg["Mes_Nome"] == mes_sel_dlg].copy()
                    subtitulo_periodo = f"Competência: {mes_sel_dlg}/{ano_dlg}"
                else:
                    mes_especifico = periodo_sel.replace("Mês: ", "", 1)
                    df_periodo = df_base_dlg[df_base_dlg["Mes_Nome"] == mes_especifico].copy()
                    subtitulo_periodo = f"Competência: {mes_especifico}/{ano_dlg}"

                total_manut_dlg = float(df_periodo["Custo de manutenção"].sum())
                total_comb_dlg = float(df_periodo["Custo Combustível"].sum())
                total_geral_dlg = total_manut_dlg + total_comb_dlg

                mask_comb_dlg = df_periodo["Placa"].astype(str).str.upper().str.contains("COMBUST", na=False)
                mask_fisica_dlg = df_periodo["Placa"].astype(str).str.fullmatch(r"[A-Z0-9]{7}", case=False, na=False)

                df_manut_placas = df_periodo[
                    mask_fisica_dlg | ((~mask_comb_dlg) & (df_periodo["Custo de manutenção"] > 0))
                ].copy()

                if not df_manut_placas.empty:
                    df_placas_agg = (
                        df_manut_placas.groupby("Placa", as_index=False)
                        .agg({
                            "Quilometragem": "sum",
                            "Custo de manutenção": "sum"
                        })
                        .sort_values(["Custo de manutenção", "Quilometragem"], ascending=[False, False])
                    )
                else:
                    df_placas_agg = pd.DataFrame(columns=["Placa", "Quilometragem", "Custo de manutenção"])

                qtd_placas_total = len(df_placas_agg)
                qtd_placas_gasto = int((df_placas_agg["Custo de manutenção"] > 0).sum()) if not df_placas_agg.empty else 0

                # Cards resumo da janela dinâmica
                cards_dlg_html = (
                    '<style>'
                    '.dlg-kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:4px 0 14px 0;}'
                    '.dlg-kpi-card{background:#F8FAFC;border:1px solid #DCE4EC;border-top:3px solid #1A237E;border-radius:10px;padding:10px 12px;}'
                    '.dlg-kpi-card.manut{border-top-color:#F57C00;}'
                    '.dlg-kpi-card.comb{border-top-color:#0288D1;}'
                    '.dlg-kpi-lbl{color:#60758A;font-size:11.5px;font-weight:800;text-transform:uppercase;}'
                    '.dlg-kpi-val{color:#14206F;font-size:18px;font-weight:850;margin-top:4px;white-space:nowrap;}'
                    '.dlg-kpi-sub{color:#607D8B;font-size:11px;font-weight:600;margin-top:2px;}'
                    '@media(max-width:750px){.dlg-kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}'
                    '</style>'
                    '<div class="dlg-kpi-grid">'
                    f'<div class="dlg-kpi-card manut"><div class="dlg-kpi-lbl">🔧 Manutenção</div><div class="dlg-kpi-val">{fmt_br(total_manut_dlg, True)}</div><div class="dlg-kpi-sub">{html.escape(subtitulo_periodo)}</div></div>'
                    f'<div class="dlg-kpi-card comb"><div class="dlg-kpi-lbl">⛽ Combustível</div><div class="dlg-kpi-val">{fmt_br(total_comb_dlg, True)}</div><div class="dlg-kpi-sub">{html.escape(subtitulo_periodo)}</div></div>'
                    f'<div class="dlg-kpi-card"><div class="dlg-kpi-lbl">💰 Total da Base</div><div class="dlg-kpi-val">{fmt_br(total_geral_dlg, True)}</div><div class="dlg-kpi-sub">Manutenção + Combustível</div></div>'
                    f'<div class="dlg-kpi-card"><div class="dlg-kpi-lbl">🚙 Placas Atendidas</div><div class="dlg-kpi-val">{qtd_placas_gasto} de {qtd_placas_total}</div><div class="dlg-kpi-sub">Com manutenção no período</div></div>'
                    '</div>'
                )
                st.markdown(cards_dlg_html, unsafe_allow_html=True)

                # --- TABELA 1: MANUTENÇÃO POR PLACA ---
                st.markdown('<div style="color:#1A237E;font-size:15px;font-weight:800;margin:6px 0 6px 0;">🔧 Manutenção por Placa</div>', unsafe_allow_html=True)
                df_placas_view = df_placas_agg.copy()
                if busca_placa.strip():
                    termo = busca_placa.strip().upper()
                    df_placas_view = df_placas_view[df_placas_view["Placa"].astype(str).str.upper().str.contains(termo, na=False)]
                if ocultar_zeradas:
                    df_placas_view = df_placas_view[df_placas_view["Custo de manutenção"] > 0]

                if not df_placas_view.empty:
                    linhas_dlg_placas = []
                    for _, r in df_placas_view.iterrows():
                        perc_p = (r["Custo de manutenção"] / total_manut_dlg * 100) if total_manut_dlg > 0 else 0.0
                        linhas_dlg_placas.append(
                            "<tr>"
                            f"<td class='rx-left rx-placa'>{html.escape(str(r['Placa']))}</td>"
                            f"<td class='rx-num'>{fmt_br(r['Quilometragem'])} km</td>"
                            f"<td class='rx-num rx-total'>{fmt_br(r['Custo de manutenção'], True)}</td>"
                            f"<td class='rx-num'>{perc_p:.1f}%</td>"
                            "</tr>"
                        )
                    soma_km_view = df_placas_view["Quilometragem"].sum()
                    soma_manut_view = df_placas_view["Custo de manutenção"].sum()
                    perc_view = (soma_manut_view / total_manut_dlg * 100) if total_manut_dlg > 0 else 0.0
                    linhas_dlg_placas.append(
                        "<tr style='background:#F2F5FA;font-weight:800;'>"
                        "<td class='rx-left rx-total'>TOTAL EXIBIDO</td>"
                        f"<td class='rx-num rx-total'>{fmt_br(soma_km_view)} km</td>"
                        f"<td class='rx-num rx-total'>{fmt_br(soma_manut_view, True)}</td>"
                        f"<td class='rx-num rx-total'>{perc_view:.1f}%</td>"
                        "</tr>"
                    )

                    tabela_manut_dlg_html = (
                        '<div class="rx-table-card">'
                        '<div class="rx-table-scroll" style="max-height:260px;">'
                        '<table class="rx-table">'
                        '<thead><tr>'
                        '<th>Placa</th>'
                        '<th style="text-align:right;">KM Rodado</th>'
                        '<th style="text-align:right;">Custo de Manutenção</th>'
                        '<th style="text-align:right;">% da Base</th>'
                        '</tr></thead>'
                        f'<tbody>{"".join(linhas_dlg_placas)}</tbody>'
                        '</table></div></div>'
                    )
                    st.markdown(tabela_manut_dlg_html, unsafe_allow_html=True)
                else:
                    st.info("Nenhuma placa encontrada para os filtros selecionados.")

                # --- TABELA 2: COMBUSTÍVEL DA BASE ---
                st.markdown('<div style="color:#1A237E;font-size:15px;font-weight:800;margin:14px 0 6px 0;">⛽ Combustível da Base</div>', unsafe_allow_html=True)
                df_comb_dlg = df_periodo[mask_comb_dlg | (df_periodo["Custo Combustível"] > 0)].copy()

                if not df_comb_dlg.empty:
                    df_comb_agg = (
                        df_comb_dlg.groupby(["Mes_Num", "Mes_Nome", "Placa"], as_index=False)["Custo Combustível"]
                        .sum()
                        .sort_values(["Mes_Num", "Custo Combustível"], ascending=[True, False])
                    )
                    linhas_dlg_comb = []
                    for _, r in df_comb_agg.iterrows():
                        perc_c = (r["Custo Combustível"] / total_comb_dlg * 100) if total_comb_dlg > 0 else 0.0
                        linhas_dlg_comb.append(
                            "<tr>"
                            f"<td class='rx-left'>{html.escape(str(r['Mes_Nome']))}</td>"
                            f"<td class='rx-left rx-placa'>{html.escape(str(r['Placa']))}</td>"
                            f"<td class='rx-num rx-total'>{fmt_br(r['Custo Combustível'], True)}</td>"
                            f"<td class='rx-num'>{perc_c:.1f}%</td>"
                            "</tr>"
                        )
                    linhas_dlg_comb.append(
                        "<tr style='background:#F2F5FA;font-weight:800;'>"
                        "<td class='rx-left rx-total'>TOTAL COMBUSTÍVEL</td>"
                        "<td></td>"
                        f"<td class='rx-num rx-total'>{fmt_br(total_comb_dlg, True)}</td>"
                        f"<td class='rx-num rx-total'>{'100,0%' if total_comb_dlg > 0 else '0,0%'}</td>"
                        "</tr>"
                    )

                    tabela_comb_dlg_html = (
                        '<div class="rx-table-card">'
                        '<div class="rx-table-scroll" style="max-height:220px;">'
                        '<table class="rx-table">'
                        '<thead><tr>'
                        '<th>Mês</th>'
                        '<th>Lançamento / Identificador</th>'
                        '<th style="text-align:right;">Custo Combustível</th>'
                        '<th style="text-align:right;">% do Total</th>'
                        '</tr></thead>'
                        f'<tbody>{"".join(linhas_dlg_comb)}</tbody>'
                        '</table></div></div>'
                    )
                    st.markdown(tabela_comb_dlg_html, unsafe_allow_html=True)
                else:
                    df_comb_agg = pd.DataFrame(columns=["Mes_Num", "Mes_Nome", "Placa", "Custo Combustível"])
                    st.info("Sem lançamentos de combustível no período selecionado.")

                # Exportação rápida do recorte da janela
                st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
                partes_csv = [
                    f"VISAO DINAMICA - {nome_base_dlg} ({subtitulo_periodo})",
                    "MANUTENCAO POR PLACA",
                    df_placas_view.to_csv(index=False, sep=";", decimal=",").strip(),
                    "",
                    "COMBUSTIVEL DA BASE",
                    df_comb_agg[["Mes_Nome", "Placa", "Custo Combustível"]].to_csv(index=False, sep=";", decimal=",").strip()
                    if not df_comb_agg.empty else "Sem lancamentos"
                ]
                st.download_button(
                    label="📥 Baixar Visão Dinâmica (CSV)",
                    data="\n".join(partes_csv).encode("utf-8-sig"),
                    file_name=f"Visao_Dinamica_{str(nome_base_dlg).replace(' ', '_')}_{ano_dlg}.csv",
                    mime="text/csv",
                    key="btn_dlg_rx_csv"
                )

            st.markdown(f'<div class="manut-section-title">📍 Raio-X da {rotulo_rx} | {mes_sel}/{ano_sel}</div>', unsafe_allow_html=True)

            unidades_rx = sorted(df_base[col_cc].dropna().unique())
            col_rx_sel, col_rx_btn = st.columns([3.1, 1.35], gap="small")
            with col_rx_sel:
                base_raiox = st.selectbox(
                    f"🔍 Selecione a {rotulo_rx} para análise detalhada:",
                    unidades_rx
                )
            with col_rx_btn:
                st.markdown('<div style="height:24px;"></div>', unsafe_allow_html=True)
                abrir_modal_rx = st.button(
                    "🔎 Visão Dinâmica (Placas & Comb.)",
                    use_container_width=True,
                    disabled=not bool(base_raiox),
                    key="btn_abrir_visao_dinamica_rx"
                )

            if base_raiox:
                df_rx_base = df_base[df_base[col_cc] == base_raiox].copy()
                if abrir_modal_rx:
                    abrir_visao_dinamica_rx(df_rx_base, base_raiox, mes_sel, mes_num_atual, ano_sel, rotulo_rx)

                df_rx_mes = df_rx_base[df_rx_base["Mes_Num"] == mes_num_atual].copy()
                df_rx_acum = df_rx_base[df_rx_base["Mes_Num"] <= mes_num_atual].copy()

                # Mês anterior para comparação
                df_rx_ant = (
                    df_rx_base[df_rx_base["Mes_Num"] == (mes_num_atual - 1)].copy()
                    if mes_num_atual > 1 else df_rx_base.iloc[0:0].copy()
                )

                km_mes = df_rx_mes["Quilometragem"].sum()
                km_acum = df_rx_acum["Quilometragem"].sum()

                manut_mes = df_rx_mes["Custo de manutenção"].sum()
                manut_acum = df_rx_acum["Custo de manutenção"].sum()
                manut_ant = df_rx_ant["Custo de manutenção"].sum()

                comb_mes = df_rx_mes["Custo Combustível"].sum()
                comb_acum = df_rx_acum["Custo Combustível"].sum()
                comb_ant = df_rx_ant["Custo Combustível"].sum()

                total_mes = manut_mes + comb_mes
                total_acum = manut_acum + comb_acum
                total_ant = manut_ant + comb_ant

                def variacao_rx(atual, anterior):
                    if anterior <= 0:
                        return "Sem base de comparação"
                    v = ((atual - anterior) / anterior) * 100
                    if v > 0:
                        return f'<span class="vs-alta">▲ {abs(v):.1f}%</span> vs mês anterior'
                    elif v < 0:
                        return f'<span class="vs-baixa">▼ {abs(v):.1f}%</span> vs mês anterior'
                    return '<span class="vs-neutro">● 0,0%</span> vs mês anterior'

                # Apenas placas físicas no inventário da unidade
                mask_fisica_rx = df_rx_acum["Placa"].astype(str).str.fullmatch(
                    r"[A-Z0-9]{7}", case=False, na=False
                )
                qtd_veiculos_base = df_rx_acum.loc[mask_fisica_rx, "Placa"].nunique()

                # Custo por veículo: total acumulado de Manutenção + Combustível
                # dividido pela quantidade de placas físicas vinculadas à unidade.
                custo_por_ativo = (total_acum / qtd_veiculos_base) if qtd_veiculos_base > 0 else 0

                # Referência: média simples do custo por veículo das unidades da seleção atual.
                df_rx_ref = df_base[df_base["Mes_Num"] <= mes_num_atual].copy()
                mask_fisica_ref = df_rx_ref["Placa"].astype(str).str.fullmatch(
                    r"[A-Z0-9]{7}", case=False, na=False
                )
                df_rx_ref_fisica = df_rx_ref.loc[mask_fisica_ref].copy()
                custos_unidade = (
                    df_rx_ref.groupby(col_cc)[["Custo de manutenção", "Custo Combustível"]]
                    .sum()
                    .sum(axis=1)
                )
                ativos_unidade = df_rx_ref_fisica.groupby(col_cc)["Placa"].nunique()
                custo_ativo_unidade = (custos_unidade / ativos_unidade).replace([np.inf, -np.inf], np.nan).dropna()
                custo_ativo_unidade = custo_ativo_unidade[custo_ativo_unidade >= 0]
                media_custo_por_ativo = custo_ativo_unidade.mean() if not custo_ativo_unidade.empty else 0

                # Resumo mensal orientado ao missionário
                r1, r2, r3 = st.columns(3)
                with r1:
                    draw_card(
                        "🔧 MANUTENÇÃO NO MÊS",
                        fmt_br(manut_mes, True),
                        variacao_rx(manut_mes, manut_ant)
                    )
                with r2:
                    draw_card(
                        "⛽ COMBUSTÍVEL NO MÊS",
                        fmt_br(comb_mes, True),
                        variacao_rx(comb_mes, comb_ant)
                    )
                with r3:
                    draw_card(
                        "💰 TOTAL ACOMPANHADO",
                        fmt_br(total_mes, True),
                        variacao_rx(total_mes, total_ant)
                    )

                st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)

                r4, r5, r6, r7 = st.columns(4)
                with r4:
                    draw_card(
                        "🚘 VEÍCULOS DA UNIDADE",
                        fmt_br(qtd_veiculos_base),
                        "Placas físicas vinculadas",
                        is_lower_better=False
                    )
                with r5:
                    draw_card(
                        "💳 CUSTO POR VEÍCULO",
                        fmt_br(custo_por_ativo, True),
                        f"Média das unidades: <b>{fmt_br(media_custo_por_ativo, True)}</b>",
                        is_lower_better=False
                    )
                with r6:
                    draw_card(
                        "🛣️ KM RODADO NO MÊS",
                        fmt_br(km_mes),
                        f"Acumulado: <b>{fmt_br(km_acum)}</b>",
                        is_lower_better=False
                    )
                with r7:
                    draw_card(
                        "📅 TOTAL ACUMULADO",
                        fmt_br(total_acum, True),
                        f"Manut.: <b>{fmt_br(manut_acum, True)}</b> · Comb.: <b>{fmt_br(comb_acum, True)}</b>"
                    )

                st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="rx-section-title">📊 Composição do Gasto Acompanhado | Mês</div>',
                    unsafe_allow_html=True
                )

                comp_rx = pd.DataFrame({
                    "Categoria": ["Manutenção", "Combustível"],
                    "Valor": [manut_mes, comb_mes]
                })
                comp_rx = comp_rx[comp_rx["Valor"] > 0]

                if not comp_rx.empty:
                    fig_comp_rx = px.pie(
                        comp_rx,
                        names="Categoria",
                        values="Valor",
                        hole=0.58,
                        color="Categoria",
                        color_discrete_map={"Manutenção": "#F57C00", "Combustível": "#0288D1"}
                    )
                    fig_comp_rx.update_traces(
                        textposition="outside",
                        textinfo="label+percent",
                        textfont=dict(size=13, family="Arial, sans-serif"),
                        hovertemplate="<b>%{label}</b><br>R$ %{value:,.2f}<br>%{percent}<extra></extra>"
                    )
                    fig_comp_rx.add_annotation(
                        text=f"<b>{fmt_br(total_mes, True)}</b><br>Total do mês",
                        x=0.5, y=0.5, showarrow=False,
                        font=dict(size=15, color="#263238", family="Arial, sans-serif")
                    )
                    fig_comp_rx.update_layout(
                        height=350,
                        margin=dict(l=25, r=25, t=12, b=12),
                        font=dict(family="Arial, sans-serif", size=13, color="#455A64"),
                        showlegend=False,
                        paper_bgcolor="rgba(0,0,0,0)"
                    )
                    st.plotly_chart(fig_comp_rx, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info("Sem gastos de manutenção ou combustível no mês selecionado.")

                st.markdown('<div class="rx-divider"></div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="rx-section-title">📋 Detalhamento da {rotulo_rx} | {base_raiox}</div>',
                    unsafe_allow_html=True
                )
                meses_rx = (
                    df_rx_acum[["Mes_Num", "Mes_Nome"]]
                    .dropna()
                    .drop_duplicates()
                    .sort_values("Mes_Num")
                )
                meses_ordem_rx = meses_rx["Mes_Nome"].tolist()

                # ============================================================
                # 1) RESUMO MENSAL DA UNIDADE
                # ============================================================
                resumo_mensal_rx = []

                for _, linha_mes in meses_rx.iterrows():
                    num_m = linha_mes["Mes_Num"]
                    nome_m = linha_mes["Mes_Nome"]
                    df_m = df_rx_acum[df_rx_acum["Mes_Num"] == num_m]

                    mask_fisica_m = df_m["Placa"].astype(str).str.fullmatch(
                        r"[A-Z0-9]{7}", case=False, na=False
                    )
                    km_m = df_m.loc[mask_fisica_m, "Quilometragem"].sum()
                    manut_m = df_m["Custo de manutenção"].sum()
                    comb_m = df_m["Custo Combustível"].sum()
                    total_m = manut_m + comb_m

                    resumo_mensal_rx.append({
                        "Mês": nome_m,
                        "KM Total": km_m,
                        "Manutenção": manut_m,
                        "Combustível": comb_m,
                        "Total do Mês": total_m
                    })

                df_resumo_mensal_rx = pd.DataFrame(resumo_mensal_rx)

                # Variação do total em relação ao mês anterior.
                # Redução de gasto = verde; aumento de gasto = vermelho.
                if not df_resumo_mensal_rx.empty:
                    variacoes = []
                    anterior = None
                    for valor in df_resumo_mensal_rx["Total do Mês"]:
                        if anterior is None or anterior <= 0:
                            variacoes.append("—")
                        else:
                            v = ((valor - anterior) / anterior) * 100
                            sinal = "▲" if v > 0 else ("▼" if v < 0 else "●")
                            variacoes.append(f"{sinal} {abs(v):.1f}%")
                        anterior = valor
                    df_resumo_mensal_rx["Vs mês anterior"] = variacoes

                st.markdown('<div class="rx-section-title" style="min-height:40px;">1. Evolução Mensal da Unidade</div>', unsafe_allow_html=True)

                # Tabela padronizada no mesmo visual executivo do dashboard.
                # Mantém fonte confortável (13px) e os destaques de variação.
                if not df_resumo_mensal_rx.empty:
                    linhas_resumo_html = []
                    for _, r in df_resumo_mensal_rx.iterrows():
                        var_txt = str(r["Vs mês anterior"]).strip()
                        if var_txt.startswith("▲"):
                            classe_var = "rx-var-alta"
                        elif var_txt.startswith("▼"):
                            classe_var = "rx-var-baixa"
                        else:
                            classe_var = "rx-var-neutra"

                        linhas_resumo_html.append(
                            "<tr>"
                            f"<td class='rx-left'>{html.escape(str(r['Mês']))}</td>"
                            f"<td class='rx-num'>{fmt_br(r['KM Total'])}</td>"
                            f"<td class='rx-num'>{fmt_br(r['Manutenção'], True)}</td>"
                            f"<td class='rx-num'>{fmt_br(r['Combustível'], True)}</td>"
                            f"<td class='rx-num rx-total'>{fmt_br(r['Total do Mês'], True)}</td>"
                            f"<td class='rx-var {classe_var}'>{html.escape(var_txt)}</td>"
                            "</tr>"
                        )

                    resumo_html = f"""
                    <div class="rx-table-card">
                        <div class="rx-table-scroll">
                            <table class="rx-table rx-table-resumo">
                                <thead>
                                    <tr>
                                        <th>Mês</th>
                                        <th>KM Total</th>
                                        <th>Manutenção</th>
                                        <th>Combustível</th>
                                        <th>Total do Mês</th>
                                        <th>Vs mês anterior</th>
                                    </tr>
                                </thead>
                                <tbody>{''.join(linhas_resumo_html)}</tbody>
                            </table>
                        </div>
                    </div>
                    """
                    st.markdown(resumo_html, unsafe_allow_html=True)

                st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)

                # ============================================================
                # 2) DETALHAMENTO DAS PLACAS
                # ============================================================
                st.markdown('<div class="rx-section-title" style="min-height:40px;">2. Detalhamento dos Veículos</div>', unsafe_allow_html=True)
                df_veic_acum_rx = df_rx_acum[
                    df_rx_acum["Placa"].astype(str).str.fullmatch(
                        r"[A-Z0-9]{7}", case=False, na=False
                    )
                ].copy()

                placas_rx = sorted(df_veic_acum_rx["Placa"].dropna().unique())
                df_placas_rx = pd.DataFrame({"Placa": placas_rx})

                for m in meses_ordem_rx:
                    df_m_veic = df_veic_acum_rx[
                        df_veic_acum_rx["Mes_Nome"] == m
                    ]

                    km_dict = (
                        df_m_veic.groupby("Placa")["Quilometragem"]
                        .sum()
                        .to_dict()
                    )
                    manut_dict = (
                        df_m_veic.groupby("Placa")["Custo de manutenção"]
                        .sum()
                        .to_dict()
                    )

                    df_placas_rx[f"KM | {m}"] = (
                        df_placas_rx["Placa"].map(km_dict).fillna(0)
                    )
                    df_placas_rx[f"Manutenção | {m}"] = (
                        df_placas_rx["Placa"].map(manut_dict).fillna(0)
                    )

                cols_km_rx = [f"KM | {m}" for m in meses_ordem_rx]
                cols_manut_rx = [f"Manutenção | {m}" for m in meses_ordem_rx]

                df_placas_rx["KM Total"] = (
                    df_placas_rx[cols_km_rx].sum(axis=1)
                    if cols_km_rx else 0
                )
                df_placas_rx["Manutenção Total"] = (
                    df_placas_rx[cols_manut_rx].sum(axis=1)
                    if cols_manut_rx else 0
                )

                # Ordena por maior manutenção acumulada para facilitar a leitura.
                if not df_placas_rx.empty:
                    df_placas_rx = df_placas_rx.sort_values(
                        "Manutenção Total", ascending=False
                    )

                # Detalhamento padronizado com cabeçalho azul e rolagem horizontal.
                # A fonte permanece em 13px para não perder legibilidade.
                if not df_placas_rx.empty:
                    cabecalhos_placas = ["Placa"]
                    for m in meses_ordem_rx:
                        cabecalhos_placas.extend([f"KM | {m}", f"Manutenção | {m}"])
                    cabecalhos_placas.extend(["KM Total", "Manutenção Total"])

                    th_placas = "".join(
                        f"<th>{html.escape(str(col))}</th>" for col in cabecalhos_placas
                    )

                    linhas_placas_html = []
                    for _, r in df_placas_rx.iterrows():
                        celulas = [f"<td class='rx-left rx-placa'>{html.escape(str(r['Placa']))}</td>"]
                        for m in meses_ordem_rx:
                            celulas.append(f"<td class='rx-num'>{fmt_br(r[f'KM | {m}'])}</td>")
                            celulas.append(f"<td class='rx-num'>{fmt_br(r[f'Manutenção | {m}'], True)}</td>")
                        celulas.append(f"<td class='rx-num rx-total'>{fmt_br(r['KM Total'])}</td>")
                        celulas.append(f"<td class='rx-num rx-total'>{fmt_br(r['Manutenção Total'], True)}</td>")
                        linhas_placas_html.append("<tr>" + "".join(celulas) + "</tr>")

                    placas_html = f"""
                    <div class="rx-table-card rx-detail-card">
                        <div class="rx-table-scroll rx-detail-scroll">
                            <table class="rx-table rx-table-detalhe">
                                <thead><tr>{th_placas}</tr></thead>
                                <tbody>{''.join(linhas_placas_html)}</tbody>
                            </table>
                        </div>
                    </div>
                    """
                    st.markdown(placas_html, unsafe_allow_html=True)
                else:
                    st.info("Sem placas físicas para detalhar nesta seleção.")

                # Espaço visual entre o detalhamento dos veículos e o botão de download.
                st.markdown('<div class="rx-download-spacer"></div>', unsafe_allow_html=True)

                # ============================================================
                # DOWNLOAD ÚNICO: duas seções no mesmo CSV
                # ============================================================
                linhas_csv = []
                linhas_csv.append(f"RESUMO MENSAL DA UNIDADE - {base_raiox}")
                linhas_csv.append(
                    df_resumo_mensal_rx.to_csv(
                        index=False, sep=";", decimal=","
                    ).strip()
                )
                linhas_csv.append("")
                linhas_csv.append(f"DETALHAMENTO DOS VEÍCULOS - {base_raiox}")
                linhas_csv.append(
                    df_placas_rx.to_csv(
                        index=False, sep=";", decimal=","
                    ).strip()
                )

                csv_missionario = "\n".join(linhas_csv).encode("utf-8-sig")

                st.download_button(
                    label="📥 Baixar Relatório Completo",
                    data=csv_missionario,
                    file_name=(
                        f"Relatorio_Detalhamento_{str(base_raiox).replace(' ', '_')}_"
                        f"Ate_{mes_sel}_{ano_sel}.csv"
                    ),
                    mime="text/csv",
                    use_container_width=False,
                    key="btn_rx_missionario"
                )

                st.caption(
                    "Seguro e rastreador não entram neste resumo, pois são despesas fixas administradas internamente."
                )

        with tab_km:
            st.markdown(f'<div class="manut-section-title">🛣️ Gestão de Quilometragem | {ano_sel}</div>', unsafe_allow_html=True)

            # Cards: mês em destaque; acumulado na linha de apoio.
            km_instituicoes = list(km_mensal.columns)
            if len(km_instituicoes) > 1:
                kc1, kc2, kc3 = st.columns(3, gap="small")
                for inst_km, coluna_km in zip(km_instituicoes, [kc1, kc2]):
                    with coluna_km:
                        draw_card(
                            f"KM NO MÊS | {inst_km}", fmt_km(km_mensal.loc[mes_num_atual, inst_km], True),
                            f"Acumulado até {mes_sel}: <b>{fmt_km(km_acumulado_inst.loc[inst_km], True)}</b>",
                            is_lower_better=False
                        )
                with kc3:
                    draw_card(
                        "KM NO MÊS | TOTAL", fmt_km(km_mensal.loc[mes_num_atual].sum(min_count=1), True),
                        f"Acumulado até {mes_sel}: <b>{fmt_km(km_acumulado_inst.sum(min_count=1), True)}</b>",
                        is_lower_better=False
                    )
            else:
                inst_km = km_instituicoes[0]
                kc1, kc2 = st.columns(2, gap="small")
                with kc1:
                    draw_card(f"KM NO MÊS | {inst_km}", fmt_km(km_mensal.loc[mes_num_atual, inst_km], True),
                              f"{mes_sel}/{ano_sel}", is_lower_better=False)
                with kc2:
                    draw_card(f"KM ACUMULADO | {inst_km}", fmt_km(km_acumulado_inst.loc[inst_km], True),
                              f"Janeiro a {mes_sel}/{ano_sel}", is_lower_better=False)

            st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)
            st.markdown('<div class="rx-section-title">Histórico Mensal de Quilometragem (km)</div>', unsafe_allow_html=True)

            km_historico = km_mensal.copy()
            if len(km_instituicoes) > 1:
                km_historico["Total"] = km_mensal.sum(axis=1, min_count=1)
            km_historico.index = [km_meses_nome[i] for i in km_historico.index]
            km_historico.loc["Acumulado até " + mes_sel] = km_historico.sum(axis=0, min_count=1)
            km_historico.index.name = "Mês"

            km_cabecalho = "<th>Mês</th>" + "".join(
                f'<th style="text-align:right;">{html.escape(str(c))}</th>' for c in km_historico.columns
            )
            km_linhas = []
            for nome_mes, valores in km_historico.iterrows():
                eh_total = nome_mes.startswith("Acumulado")
                estilo = ' style="background:#F2F5FA;"' if eh_total else ""
                km_linhas.append(
                    f"<tr{estilo}><td class='rx-left {'rx-total' if eh_total else ''}'>{html.escape(nome_mes)}</td>"
                    + "".join(
                        f"<td class='rx-num {'rx-total' if eh_total or c == 'Total' else ''}'>{fmt_km(v)}</td>"
                        for c, v in valores.items()
                    ) + "</tr>"
                )
            st.markdown(
                '<div class="rx-table-card"><div class="rx-table-scroll"><table class="rx-table">'
                f'<thead><tr>{km_cabecalho}</tr></thead><tbody>{"".join(km_linhas)}</tbody>'
                '</table></div></div>', unsafe_allow_html=True
            )
            qtd_km_sem_registro = int(df_km_periodo["KM_Registrado"].isna().sum())
            if km_mensal.isna().any().any() or qtd_km_sem_registro:
                nota_km = "— = sem KM informado; 0 = KM zero registrado. Totais somam os valores informados."
                if qtd_km_sem_registro:
                    nota_km += f" {fmt_br(qtd_km_sem_registro)} registro(s) de placa sem KM informado no período."
                st.caption(nota_km)
            st.markdown('<div class="rx-download-spacer"></div>', unsafe_allow_html=True)
            st.download_button(
                "📥 Baixar Histórico Mensal de KM (CSV)",
                data=km_historico.reset_index().to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                file_name=f"Historico_KM_{inst_sel}_{ano_sel}_ate_{mes_num_atual:02d}.csv",
                mime="text/csv", key="btn_historico_km"
            )

            st.markdown('<div class="km-divider"></div>', unsafe_allow_html=True)
            with st.expander("Consultar quilometragem por base e veículo", expanded=False):
                # ================= MAPA DE QUILOMETRAGEM =================
                st.markdown(f'<div class="manut-section-title">🛣️ Mapa de Quilometragem | {ano_sel}</div>', unsafe_allow_html=True)
                st.markdown('<div class="km-section-subtitle">Visão em matriz da quilometragem rodada por veículo e por base, com totais consolidados ao longo dos meses.</div>', unsafe_allow_html=True)

                df_km_matrix = df_km_periodo.copy()
                df_km_matrix[col_cc] = df_km_matrix[col_cc].fillna("").astype(str).str.strip().replace(
                    r"(?i)^(nan|none|0|0\.0)?$", "Não informado", regex=True
                )

                if not df_km_matrix.empty:
                    pt_km = (
                        df_km_matrix.groupby(["Instituição", col_cc, "Placa", "Mes_Num"], dropna=False)["KM_Registrado"]
                        .sum(min_count=1).unstack("Mes_Num").reindex(columns=km_mensal.index).reset_index()
                    )
                    meses_map = {i: nome.upper() for i, nome in km_meses_curto.items()}
                    meses_presentes = list(km_mensal.index)
                    nomes_meses_presentes = [meses_map.get(m, str(m)) for m in meses_presentes]
    
                    renames = {m: meses_map.get(m, str(m)) for m in meses_presentes}
                    pt_km.rename(columns=renames, inplace=True)
    
                    pt_km['TOTAL'] = pt_km[nomes_meses_presentes].sum(axis=1, min_count=1)
                    pt_km = pt_km.sort_values(['Instituição', col_cc, 'Placa'])
    
                    linhas_subtotal = []
                    for inst in pt_km['Instituição'].unique():
                        df_inst = pt_km[pt_km['Instituição'] == inst]
                        for base in df_inst[col_cc].unique():
                            df_b = df_inst[df_inst[col_cc] == base]
            
                            for _, row in df_b.iterrows():
                                linhas_subtotal.append(row.to_dict())
            
                            subtotal_dict = {'Instituição': inst, col_cc: base, 'Placa': 'Subtotal'}
                            for mes in nomes_meses_presentes:
                                subtotal_dict[mes] = df_b[mes].sum(min_count=1)
                            subtotal_dict['TOTAL'] = df_b['TOTAL'].sum(min_count=1)
                            linhas_subtotal.append(subtotal_dict)
        
                        total_inst_dict = {'Instituição': inst, col_cc: '', 'Placa': f'TOTAL {inst}'}
                        for mes in nomes_meses_presentes:
                            total_inst_dict[mes] = df_inst[mes].sum(min_count=1)
                        total_inst_dict['TOTAL'] = df_inst['TOTAL'].sum(min_count=1)
                        linhas_subtotal.append(total_inst_dict)
    
                    total_geral_dict = {'Instituição': '', col_cc: '', 'Placa': 'TOTAL GERAL'}
                    for mes in nomes_meses_presentes:
                        total_geral_dict[mes] = pt_km[mes].sum(min_count=1)
                    total_geral_dict['TOTAL'] = pt_km['TOTAL'].sum(min_count=1)
                    linhas_subtotal.append(total_geral_dict)
    
                    df_km_subtotals = pd.DataFrame(linhas_subtotal)
    
                    def highlight_subtotals(row):
                        placa = str(row['Placa']).upper()
                        if 'SUBTOTAL' in placa:
                            return ['background-color: #E3F2FD; font-weight: bold; color: #1A237E'] * len(row)
                        elif 'TOTAL' in placa:
                            return ['background-color: #1A237E; color: white; font-weight: bold'] * len(row)
                        return [''] * len(row)
    
                    def format_br_int(val):
                        if isinstance(val, str) and not val.strip():
                            return ""
                        return fmt_km(val) if pd.notna(val) else "—"

                    cols_valores_km = nomes_meses_presentes + ['TOTAL']
                    format_dict = {c: format_br_int for c in cols_valores_km}

                    # Mapa de calor para facilitar a leitura dos maiores volumes de KM.
                    def heatmap_km(col):
                        valores = pd.to_numeric(col, errors="coerce").fillna(0)
                        maximo = valores.max()
                        estilos = []

                        for idx, valor in zip(col.index, valores):
                            placa = str(df_km_subtotals.loc[idx, 'Placa']).upper()

                            # Subtotais e totais mantêm a identidade visual própria.
                            if placa.strip() == '' or 'SUBTOTAL' in placa or 'TOTAL' in placa or valor <= 0 or maximo <= 0:
                                estilos.append("")
                            else:
                                intensidade = valor / maximo
                                if intensidade >= 0.75:
                                    estilos.append("background-color:#90CAF9;color:#0D47A1;font-weight:700;")
                                elif intensidade >= 0.45:
                                    estilos.append("background-color:#BBDEFB;color:#0D47A1;font-weight:600;")
                                elif intensidade >= 0.20:
                                    estilos.append("background-color:#E3F2FD;color:#263238;")
                                else:
                                    estilos.append("background-color:#F5FAFF;color:#455A64;")
                        return estilos

                    df_styled = (
                        df_km_subtotals.style
                        .apply(heatmap_km, subset=cols_valores_km, axis=0)
                        .apply(highlight_subtotals, axis=1)
                        .format(format_dict)
                        .set_properties(
                            subset=['TOTAL'],
                            **{'font-weight': '700', 'border-left': '2px solid #90A4AE'}
                        )
                    )

                    # Botão alinhado à direita, com respiro curto antes da tabela.
                    col_btn_km1, col_btn_km2 = st.columns([3.35, 1.25])
                    with col_btn_km2:
                        csv_km = df_km_subtotals.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')
                        st.download_button(
                            label="📥 Baixar Mapa de KM em Excel/CSV",
                            data=csv_km,
                            file_name=f"Mapa_Quilometragem_Completo_{inst_sel}_{ano_sel}.csv",
                            mime="text/csv",
                            key="btn_download_km",
                            use_container_width=True
                        )

                    st.markdown('<div class="km-map-download-space"></div>', unsafe_allow_html=True)

                    # Tabela do Mapa de Quilometragem com cabeçalho azul no padrão executivo.
                    # Mantém o mesmo tamanho de fonte dos dados e os destaques já existentes.
                    df_styled = df_styled.set_table_styles([
                        {
                            'selector': 'thead th',
                            'props': [
                                ('background-color', '#1A237E'),
                                ('color', '#FFFFFF'),
                                ('font-weight', '700'),
                                ('font-size', '14px'),
                                ('text-align', 'left'),
                                ('border', '1px solid #D7E0EA'),
                                ('padding', '10px 9px'),
                                ('position', 'sticky'),
                                ('top', '0'),
                                ('z-index', '3')
                            ]
                        },
                        {
                            'selector': 'tbody td',
                            'props': [
                                ('font-size', '14px'),
                                ('padding', '9px 9px'),
                                ('border', '1px solid #E2E8F0')
                            ]
                        },
                        {
                            'selector': 'table',
                            'props': [
                                ('border-collapse', 'collapse'),
                                ('width', '100%')
                            ]
                        }
                    ])

                    tabela_km_html = df_styled.to_html(index=False)

                    # IMPORTANTE: o HTML é montado sem indentação inicial.
                    # Caso contrário, o Markdown do Streamlit pode interpretar o bloco como código
                    # e exibir as tags/CSS na tela em vez de renderizar a tabela.
                    mapa_km_css = f"""<style>
                .mapa-km-wrap {{
                    height: 600px;
                    width: 100%;
                    overflow: auto;
                    background: #FFFFFF;
                    border: 1px solid #DCE4EC;
                    border-radius: 9px;
                }}
                .mapa-km-wrap table {{
                    width: 100% !important;
                    min-width: max(100%, {max(720, 520 + 75 * len(meses_presentes))}px) !important;
                    table-layout: auto !important;
                    border-collapse: collapse !important;
                }}
                .mapa-km-wrap th, .mapa-km-wrap td {{
                    box-sizing: border-box;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                }}
                .mapa-km-wrap th {{
                    font-size: 14px !important;
                    font-weight: 800 !important;
                    padding: 10px 9px !important;
                }}
                .mapa-km-wrap td {{
                    font-size: 14px !important;
                    font-weight: 550 !important;
                    padding: 9px 9px !important;
                }}
                </style><div class="mapa-km-wrap">{tabela_km_html}</div>"""

                    st.markdown(mapa_km_css, unsafe_allow_html=True)
    
                else:
                    st.warning("Nenhum dado de quilometragem encontrado para esta seleção.")

            with st.expander("Top 15 veículos | Maior quilometragem total", expanded=False):
                # A origem do Top KM é uma aba de cadastro separada da quilometragem mensal.
                st.caption("Ranking da planilha Top KM (quilometragem total), independente dos filtros de competência.")

                df_top_km = load_top_km_data()

                if df_top_km.empty:
                    st.warning("⚠️ Os dados do Top KM ainda não puderam ser carregados. Verifique se há informações preenchidas na aba da planilha.")
                else:
                    col_placa = 'Placa' if 'Placa' in df_top_km.columns else df_top_km.columns[0]

                    col_km = None
                    for col in df_top_km.columns:
                        if 'KM' in col.upper() or 'QUILOMETRAGEM' in col.upper():
                            col_km = col
                            break

                    if not col_km and len(df_top_km.columns) > 1:
                        col_km = df_top_km.columns[1]

                    if col_placa and col_km:
                        df_top_km[col_km] = to_float(df_top_km[col_km])

                        if df_top_km[col_km].max() > 0 and df_top_km[col_km].max() < 3000:
                            df_top_km[col_km] = df_top_km[col_km] * 1000

                        top15 = df_top_km.nlargest(15, col_km).sort_values(col_km, ascending=True)

                        c_grafico, c_tabela = st.columns([1.22, 1], gap="medium")

                        with c_grafico:

                            def formatar_k(x):
                                if x >= 1000:
                                    return f"{x/1000:.0f}K"
                                return f"{x:,.0f}".replace(',', '.')

                            top15['KM_Formatado'] = top15[col_km].apply(formatar_k)

                            # APLICADO O DEGRADÊ DE VERMELHO ABAIXO
                            fig_top15 = px.bar(
                                top15, 
                                x=col_km, 
                                y=col_placa, 
                                orientation='h', 
                                text='KM_Formatado', 
                                color=col_km,  # Mapeia a cor para o valor da Quilometragem
                                color_continuous_scale='Reds'  # Aplica o degradê do mais claro ao mais escuro
                            )

                            fig_top15.update_traces(
                                texttemplate='<b>%{text}</b>', 
                                textposition='outside', 
                                textfont=dict(size=13, family="Arial, sans-serif", color="#263238"), 
                                cliponaxis=False
                            )
                            max_km = top15[col_km].max() if not top15.empty else 1

                            fig_top15.update_layout(
                                height=610, 
                                paper_bgcolor='rgba(0,0,0,0)', 
                                plot_bgcolor='rgba(0,0,0,0)', 
                                margin=dict(r=80, l=12, t=10, b=5),
                                font=dict(family='Arial, sans-serif', size=13, color='#455A64'), 
                                xaxis=dict(showticklabels=False, showgrid=False, zeroline=False, title=None, range=[0, max_km * 1.24]), 
                                yaxis=dict(automargin=True, tickfont=dict(size=13.5, color='#455A64', family="Arial, sans-serif"), title=""),
                                coloraxis_showscale=False  # Oculta a barrinha lateral do degradê para ficar mais limpo
                            )
                            st.plotly_chart(fig_top15, use_container_width=True, config={'displayModeBar': False})

                        with c_tabela:
                            tabela_top15 = df_top_km.nlargest(15, col_km).sort_values(col_km, ascending=False).copy()

                            # Mantém a tabela com o mesmo padrão visual executivo do dashboard.
                            col_base_top = None
                            for col in tabela_top15.columns:
                                if str(col).strip().upper() in ["BASE", "CENTRO DE CUSTO", "CENTRO DE CUSTO / BASE"]:
                                    col_base_top = col
                                    break
                            if col_base_top is None:
                                colunas_aux = [c for c in tabela_top15.columns if c not in [col_placa, col_km, "KM_Formatado"]]
                                col_base_top = colunas_aux[0] if colunas_aux else None

                            linhas_km = []
                            for _, r in tabela_top15.iterrows():
                                placa_txt = str(r[col_placa])
                                km_txt = fmt_br(r[col_km]) + " km"
                                base_txt = str(r[col_base_top]) if col_base_top is not None else "-"
                                if base_txt.strip().upper() in ["NAN", "NONE", "0", "0.0", ""]:
                                    base_txt = "-"

                                linhas_km.append(
                                    '<div class="km-table-row">'
                                    f'<div class="km-table-placa">{placa_txt}</div>'
                                    f'<div class="km-table-km">{km_txt}</div>'
                                    f'<div class="km-table-base" style="text-align:right">{base_txt}</div>'
                                    '</div>'
                                )

                            cabecalho_km = (
                                '<div class="km-table-header">'
                                '<div>🚙 Placa</div>'
                                '<div style="text-align:right">🛣️ Quilometragem</div>'
                                '<div style="text-align:right">🏢 Base</div>'
                                '</div>'
                            )

                            st.markdown(
                                '<div class="km-table-list">'
                                + cabecalho_km
                                + '<div class="km-table-scroll">' + "".join(linhas_km) + '</div>'
                                + '</div>',
                                unsafe_allow_html=True
                            )
                    else:
                        st.error("Não foi possível identificar as colunas de 'Placa' e 'KM' na sua nova planilha Top Km. Verifique os títulos das colunas.")

            with st.expander("Saúde da Frota | Consulta complementar", expanded=False):
                # ================= SAÚDE DA FROTA =================
                st.markdown('<div class="manut-section-title">🩺 Saúde da Frota</div>', unsafe_allow_html=True)
                st.markdown('<div class="km-section-subtitle">Leitura gerencial que usa a Relação da Frota como composição oficial e avalia idade, KM rodado, custo de manutenção por km e recorrência de manutenção.</div>', unsafe_allow_html=True)

                # A Relação da Frota define quais veículos existem na seleção.
                # Os dados financeiros/KM continuam sendo buscados nos lançamentos
                # reais e associados à placa física quando ela estiver disponível
                # no identificador digital da Relação da Frota.
                df_relacao_saude = df_frota_atual.copy() if not df_frota_atual.empty else pd.DataFrame()

                if not df_relacao_saude.empty:
                    df_relacao_saude["Frota_ID"] = df_relacao_saude["Frota_ID"].astype(str).str.strip().str.upper()
                    df_relacao_saude["Placa_Fisica_Normalizada"] = (
                        df_relacao_saude["Placa_Fisica"]
                        .astype(str)
                        .str.upper()
                        .str.replace(r"[^A-Z0-9]", "", regex=True)
                    )
                    df_relacao_saude.loc[
                        df_relacao_saude["Placa_Fisica"].isna(), "Placa_Fisica_Normalizada"
                    ] = ""

                    # Lançamentos reais: exclui somente os registros cadastrais digitais.
                    mask_cadastro_saude = df_base_completa["Placa"].astype(str).str.contains(
                        cadastro_pattern, case=False, na=False, regex=True
                    )
                    df_lanc_saude = df_base_completa[~mask_cadastro_saude].copy()

                    # ADICIONADO: Garante que os custos e KM da Saúde da Frota respeitem o mês selecionado
                    df_lanc_saude = df_lanc_saude[df_lanc_saude["Mes_Num"] <= mes_num_atual].copy()

                    df_lanc_saude["Placa_Normalizada"] = (
                        df_lanc_saude["Placa"]
                        .astype(str)
                        .str.upper()
                        .str.replace(r"[^A-Z0-9]", "", regex=True)
                    )

                    if not df_lanc_saude.empty:
                        agg_lanc_saude = df_lanc_saude.groupby("Placa_Normalizada", as_index=False).agg({
                            "Quilometragem": "sum",
                            "Custo de manutenção": "sum",
                            "Custo Combustível": "sum",
                        })

                        df_manut_rec = df_lanc_saude[
                            df_lanc_saude["Custo de manutenção"].fillna(0) > 0
                        ].copy()
                        meses_manut = (
                            df_manut_rec.dropna(subset=["Mes_Num"])
                            .groupby("Placa_Normalizada")["Mes_Num"]
                            .nunique()
                            .to_dict()
                        )
                    else:
                        agg_lanc_saude = pd.DataFrame(columns=[
                            "Placa_Normalizada", "Quilometragem", "Custo de manutenção", "Custo Combustível"
                        ])
                        meses_manut = {}

                    # Cada linha abaixo corresponde a uma unidade da Relação da Frota.
                    agg_saude = df_relacao_saude[[
                        "Frota_ID", "Placa", col_cc, "Ano veículo", "Placa_Fisica_Normalizada"
                    ]].copy()
                    agg_saude = agg_saude.merge(
                        agg_lanc_saude,
                        left_on="Placa_Fisica_Normalizada",
                        right_on="Placa_Normalizada",
                        how="left"
                    )
                    agg_saude.drop(columns=["Placa_Normalizada"], inplace=True, errors="ignore")

                    for col in ["Quilometragem", "Custo de manutenção", "Custo Combustível"]:
                        agg_saude[col] = pd.to_numeric(agg_saude[col], errors="coerce").fillna(0)

                    agg_saude["Ano_Veiculo"] = pd.to_numeric(agg_saude["Ano veículo"], errors="coerce")
                    agg_saude.loc[
                        ~agg_saude["Ano_Veiculo"].between(1950, 2100, inclusive="both"),
                        "Ano_Veiculo"
                    ] = np.nan
                    agg_saude["Idade"] = ano_sel - agg_saude["Ano_Veiculo"]
                    agg_saude.loc[(agg_saude["Idade"] < 0) | (agg_saude["Idade"] > 40), "Idade"] = np.nan

                    agg_saude["Custo_KM"] = np.where(
                        agg_saude["Quilometragem"] > 0,
                        agg_saude["Custo de manutenção"] / agg_saude["Quilometragem"],
                        0
                    )
                    agg_saude["Meses_Manut"] = agg_saude["Placa_Fisica_Normalizada"].map(meses_manut).fillna(0)
                    agg_saude["Tem_Dados_Operacionais"] = (
                        (agg_saude["Quilometragem"] > 0) |
                        (agg_saude["Custo de manutenção"] > 0)
                    )

                    def _q_saude(series, q):
                        serie_ok = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
                        return float(serie_ok.quantile(q)) if not serie_ok.empty else 0.0

                    # O KM rodado permanece como contexto de utilização, não como penalização.
                    cpk_q75 = _q_saude(agg_saude.loc[agg_saude["Custo_KM"] > 0, "Custo_KM"], .75)
                    idade_q75 = _q_saude(agg_saude["Idade"], .75)
                    rec_q75 = _q_saude(agg_saude["Meses_Manut"], .75)

                    def classificar_saude(row):
                        # Veículos que estão na Relação, mas não possuem lançamento
                        # operacional associado, não devem ser chamados de "Adequado".
                        if not row["Tem_Dados_Operacionais"]:
                            return "Sem dados", "nodata", "sem dados de KM/manutenção associados ao veículo"

                        score = 0
                        sinais = []
                        if cpk_q75 > 0 and row["Custo_KM"] >= cpk_q75:
                            score += 2
                            sinais.append("custo/km elevado")
                        if rec_q75 > 0 and row["Meses_Manut"] >= rec_q75 and row["Meses_Manut"] >= 2:
                            score += 2
                            sinais.append("manutenção recorrente")
                        if pd.notna(row["Idade"]) and idade_q75 > 0 and row["Idade"] >= idade_q75:
                            score += 1
                            sinais.append("idade elevada")

                        if score >= 4:
                            return "Acompanhamento prioritário", "priority", ", ".join(sinais[:3])
                        if score >= 2:
                            return "Atenção", "warning", ", ".join(sinais[:3])
                        return "Adequado", "ok", ", ".join(sinais[:2]) if sinais else "indicadores dentro do padrão"

                    classif = agg_saude.apply(classificar_saude, axis=1, result_type="expand")
                    classif.columns = ["Saude", "Classe_Saude", "Sinais_Saude"]
                    agg_saude = pd.concat([agg_saude, classif], axis=1)

                    qtd_ok = int((agg_saude["Classe_Saude"] == "ok").sum())
                    qtd_at = int((agg_saude["Classe_Saude"] == "warning").sum())
                    qtd_pr = int((agg_saude["Classe_Saude"] == "priority").sum())
                    qtd_nd = int((agg_saude["Classe_Saude"] == "nodata").sum())
                    st.markdown(
                        f'<div class="health-summary">'
                        f'<div class="health-card ok"><div class="health-label">Adequado</div><div class="health-value">{qtd_ok}</div><div class="health-note">Indicadores dentro do padrão da frota filtrada</div></div>'
                        f'<div class="health-card warning"><div class="health-label">Atenção</div><div class="health-value">{qtd_at}</div><div class="health-note">Alguns indicadores merecem acompanhamento</div></div>'
                        f'<div class="health-card priority"><div class="health-label">Acompanhamento prioritário</div><div class="health-value">{qtd_pr}</div><div class="health-note">Combinação de sinais que merece análise da Logística</div></div>'
                        f'</div>', unsafe_allow_html=True
                    )
                    if qtd_nd > 0:
                        st.caption(f"{qtd_nd} veículo(s) da Relação da Frota sem dados de KM/manutenção associados e, por isso, não foram classificados como Adequado/Atenção.")

                    status_saude = st.radio(
                        "Visualizar veículos:",
                        ["Todos", "🟢 Adequado", "🟡 Atenção", "🔴 Acompanhamento prioritário", "⚪ Sem dados"],
                        horizontal=True,
                        key="filtro_status_saude"
                    )
                    mapa_status = {
                        "🟢 Adequado": "Adequado",
                        "🟡 Atenção": "Atenção",
                        "🔴 Acompanhamento prioritário": "Acompanhamento prioritário",
                        "⚪ Sem dados": "Sem dados"
                    }
                    df_saude_view = agg_saude.copy()
                    if status_saude != "Todos":
                        df_saude_view = df_saude_view[df_saude_view["Saude"] == mapa_status[status_saude]].copy()

                    ordem_saude = {"priority": 0, "warning": 1, "ok": 2, "nodata": 3}
                    df_saude_view["_ord"] = df_saude_view["Classe_Saude"].map(ordem_saude)
                    df_saude_view = df_saude_view.sort_values(
                        ["_ord", "Custo de manutenção", "Quilometragem"],
                        ascending=[True, False, False]
                    )

                    linhas_saude = []
                    for _, r in df_saude_view.iterrows():
                        idade_txt = "—" if pd.isna(r["Idade"]) else f"{int(r['Idade'])} anos"
                        unidade_txt = html.escape(str(r[col_cc])) if pd.notna(r[col_cc]) else "—"
                        sinais_txt = html.escape(str(r["Sinais_Saude"]))
                        linhas_saude.append(
                            '<div class="health-row">'
                            f'<div class="health-plate">{html.escape(str(r["Frota_ID"]))}</div>'
                            f'<div class="health-unit">{unidade_txt}</div>'
                            f'<div class="health-num">{fmt_br(r["Quilometragem"])} km</div>'
                            f'<div class="health-num">{idade_txt}</div>'
                            f'<div class="health-num">{fmt_br(r["Custo de manutenção"], True)}</div>'
                            f'<div class="health-num health-cpk-col">R$ {r["Custo_KM"]:.2f}/km</div>'
                            f'<div class="health-num">{int(r["Meses_Manut"])} meses</div>'
                            f'<div class="health-status {r["Classe_Saude"]}" title="{sinais_txt}">{r["Saude"]}</div>'
                            '</div>'
                        )

                    if linhas_saude:
                        st.markdown(
                            '<div class="health-list"><div class="health-scroll">'
                            '<div class="health-header"><div>Veículo</div><div>Unidade</div><div style="text-align:right">KM Rodado</div><div style="text-align:right">Idade</div><div style="text-align:right">Manutenção</div><div style="text-align:right">Custo/KM</div><div style="text-align:right">Recorrência</div><div style="text-align:right">Saúde</div></div>'
                            + ''.join(linhas_saude) + '</div></div>', unsafe_allow_html=True
                        )
                        st.caption(f"{len(df_saude_view)} veículo(s) exibido(s) · Passe o mouse sobre o status para ver os principais sinais considerados.")
                    else:
                        st.info("Nenhum veículo encontrado nesta classificação para os filtros selecionados.")
                else:
                    st.info("Não há veículos na Relação da Frota para calcular a Saúde da Frota com os filtros selecionados.")

        with tab_frota:
            # ================= RELAÇÃO DA FROTA =================
            st.markdown(
                '<div class="frota-relacao-heading">'
                f'<div class="manut-section-title">📋 Relação da Frota | {ano_sel}</div>'
                '<div class="frota-subtitle">Lista atualizada da frota vinculada às bases, segmentada por categoria em uma única relação.</div>'
                '</div>',
                unsafe_allow_html=True
            )
            
            # Usa o mesmo cadastro e o mesmo vínculo por unidade da Visão Geral.
            # A relação completa continua incluindo reboques, alugados e terceirizados.
            df_frota_unica = df_frota_atual.copy()
            
            if not df_frota_unica.empty:
                
                def classificar_frota(placa):
                    texto = str(placa).strip().upper()
                    if eh_terceirizado(placa):
                        return 'Terceirizados'
                    if 'ALUGAD' in texto: return 'Alugados'
                    elif 'MOTO' in texto: return 'Moto'
                    elif 'TRICICLO' in texto: return 'Triciclo'
                    elif 'REBOQUE' in texto: return 'Reboque'
                    elif 'SPRINTER' in texto: return 'Sprinter'
                    elif 'ÔNIBUS' in texto or 'ONIBUS' in texto or 'MICRO' in texto: return 'Ônibus/Micro'
                    elif 'KOMBI' in texto: return 'Kombi'
                    else: return 'Veículos Próprios'
                    
                df_frota_unica['Categoria'] = df_frota_unica['Placa'].apply(classificar_frota)
                if 'Ano veículo' not in df_frota_unica.columns:
                    df_frota_unica['Ano veículo'] = np.nan

                # Indicadores rápidos da composição da frota
                total_frota = len(df_frota_unica)
                total_alugados = (df_frota_unica['Categoria'] == 'Alugados').sum()
                total_terceirizados = (df_frota_unica['Categoria'] == 'Terceirizados').sum()
                total_reboques = (df_frota_unica['Categoria'] == 'Reboque').sum()
                # Na relação da frota, terceirizados não compõem a frota própria.
                total_proprios = total_frota - total_alugados - total_reboques - total_terceirizados

                fc1, fc2, fc3 = st.columns(3, gap="small")
                with fc1:
                    draw_card("🚘 TOTAL DA FROTA", fmt_br(total_frota), f"Registros ativos no cadastro · {fmt_br(total_reboques)} reboques · {fmt_br(total_terceirizados)} terceirizados", is_lower_better=False)
                with fc2:
                    draw_card("🔑 FROTA PRÓPRIA", fmt_br(total_proprios), "Ativos cadastrados, exceto reboques, alugados e terceirizados", is_lower_better=False)
                with fc3:
                    draw_card("🚙 ALUGADOS", fmt_br(total_alugados), "Veículos locados", is_lower_better=False)

                st.markdown('<div class="frota-section-gap"></div>', unsafe_allow_html=True)

                ordem_cat = {"Veículos Próprios": 1, "Alugados": 2, "Terceirizados": 3, "Moto": 4, "Triciclo": 5, "Reboque": 6, "Sprinter": 7, "Kombi": 8, "Ônibus/Micro": 9}
                df_frota_unica['Ordem_Cat'] = df_frota_unica['Categoria'].map(lambda x: ordem_cat.get(x, 99))
                
                df_frota_unica = df_frota_unica.sort_values(['Instituição', 'Ordem_Cat', col_cc, 'Placa'])
                
                linhas_segmentadas = []
                for inst in df_frota_unica['Instituição'].unique():
                    df_i = df_frota_unica[df_frota_unica['Instituição'] == inst]
                    
                    for cat in df_i['Categoria'].unique():
                        linhas_segmentadas.append({
                            'Placa': f"🔸 {str(cat).upper()}",
                            'Instituição': inst,
                            col_cc: "",
                            'Modelo': "",
                            'Motorista': "",
                            'Ano veículo': ""
                        })
                        
                        df_cat = df_i[df_i['Categoria'] == cat]
                        for _, row in df_cat.iterrows():
                            ano_veic = row.get('Ano veículo', np.nan)
                            if pd.notna(ano_veic):
                                try:
                                    ano_veic = str(int(float(ano_veic)))
                                except Exception:
                                    ano_veic = str(ano_veic)
                            else:
                                ano_veic = ""
                            linhas_segmentadas.append({
                                'Placa': row['Placa'],
                                'Instituição': row['Instituição'],
                                col_cc: row.get(col_cc, ""),
                                'Modelo': row.get('Modelo', ""),
                                'Motorista': row.get('Motorista', ""),
                                'Ano veículo': ano_veic
                            })
                            
                df_apresentacao = pd.DataFrame(linhas_segmentadas)
                
                def highlight_category(row):
                    placa_val = str(row['Placa'])
                    if placa_val.startswith('🔸'):
                        return ['background-color:#1A237E;color:white;font-weight:700;border-top:8px solid white;border-bottom:2px solid white'] * len(row)
                    return [''] * len(row)
                
                df_styled = df_apresentacao.style.apply(highlight_category, axis=1)
                
                csv_relacao = df_apresentacao.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')
                st.download_button(
                    label="📥 Baixar Relação da Frota Segmentada (Excel/CSV)",
                    data=csv_relacao,
                    file_name=f"Relacao_Frota_Segmentada_{inst_sel}_{ano_sel}.csv",
                    mime="text/csv",
                    key="btn_download_relacao"
                )
                st.markdown('<div class="frota-section-gap"></div>', unsafe_allow_html=True)

                # Tabela visual padronizada no mesmo DNA das abas executivas
                linhas_frota_html = []
                for _, row in df_apresentacao.iterrows():
                    placa_txt = str(row.get('Placa', ''))
                    inst_txt = str(row.get('Instituição', ''))
                    base_txt = str(row.get(col_cc, ''))
                    modelo_txt = str(row.get('Modelo', ''))
                    motorista_txt = str(row.get('Motorista', ''))
                    ano_veic_txt = str(row.get('Ano veículo', ''))

                    if placa_txt.startswith('🔸'):
                        categoria_txt = placa_txt.replace('🔸', '').strip()
                        linhas_frota_html.append(
                            '<div class="frota-table-category">'
                            f'<div class="frota-table-category-name">◆ {html.escape(categoria_txt)}</div>'
                            f'<div class="frota-table-category-inst">{html.escape(inst_txt)}</div>'
                            '<div></div><div></div><div></div><div></div>'
                            '</div>'
                        )
                    else:
                        linhas_frota_html.append(
                            '<div class="frota-table-row">'
                            f'<div class="frota-table-placa">{html.escape(placa_txt)}</div>'
                            f'<div class="frota-table-inst">{html.escape(inst_txt)}</div>'
                            f'<div class="frota-table-base">{html.escape(base_txt)}</div>'
                            f'<div class="frota-table-modelo">{html.escape(modelo_txt)}</div>'
                            f'<div class="frota-table-motorista">{html.escape(motorista_txt)}</div>'
                            f'<div class="frota-table-ano">{html.escape(ano_veic_txt)}</div>'
                            '</div>'
                        )

                cabecalho_frota = (
                    '<div class="frota-table-header">'
                    '<div>🚘 Placa</div>'
                    '<div>🏢 Instituição</div>'
                    f'<div>📍 {"Base" if col_cc == "Base" else "Centro de Custo"}</div>'
                    '<div>🚙 Modelo</div>'
                    '<div>👤 Motorista</div>'
                    '<div>📅 Ano veículo</div>'
                    '</div>'
                )

                st.markdown(
                    '<div class="frota-table-list">'
                    + '<div class="frota-table-scroll">'
                    + cabecalho_frota
                    + ''.join(linhas_frota_html)
                    + '</div></div>',
                    unsafe_allow_html=True
                )
            else:
                st.warning("Nenhum veículo encontrado para exibir nesta aba.")

            # Separação visual entre Relação da Frota e IPVA.
            st.markdown('<div class="frota-divider"></div>', unsafe_allow_html=True)

            # ================= VEÍCULOS & IPVA =================
            st.markdown('<div class="manut-section-title">📅 Estimativas de IPVA e Dados de Veículos</div>', unsafe_allow_html=True)
            st.markdown('<div class="frota-subtitle">Consulta histórica de estimativas de IPVA e dados cadastrais dos veículos.</div>', unsafe_allow_html=True)

            df_ipva = load_ipva_data()
            
            if "Aviso" in df_ipva.columns:
                st.warning(df_ipva["Aviso"].iloc[0])
            elif not df_ipva.empty:
                
                col_filtros1, col_filtros2 = st.columns(2)
                with col_filtros1:
                    if 'Instituição' in df_ipva.columns:
                        inst_ipva = st.selectbox("Filtrar por Instituição:", ["TODAS"] + sorted(df_ipva['Instituição'].dropna().unique()), key='ipva_inst')
                    else:
                        inst_ipva = "TODAS"
                        
                with col_filtros2:
                    if 'Ano base' in df_ipva.columns:
                        ano_ipva = st.selectbox("Filtrar por Ano Base (IPVA):", ["TODOS"] + sorted(df_ipva['Ano base'].dropna().unique(), reverse=True), key='ipva_ano')
                    else:
                        ano_ipva = "TODOS"
                
                df_ipva_filtrado = df_ipva.copy()
                if inst_ipva != "TODAS":
                    df_ipva_filtrado = df_ipva_filtrado[df_ipva_filtrado['Instituição'] == inst_ipva]
                if ano_ipva != "TODOS":
                    df_ipva_filtrado = df_ipva_filtrado[df_ipva_filtrado['Ano base'] == ano_ipva]
                
                config_cols_ipva = {}
                if 'Ipva estimado' in df_ipva_filtrado.columns:
                    config_cols_ipva['Ipva estimado'] = st.column_config.NumberColumn("Ipva estimado", format="R$ %.2f")
                if 'Ano base' in df_ipva_filtrado.columns:
                    config_cols_ipva['Ano base'] = st.column_config.NumberColumn("Ano base", format="%d")
                if 'Ano do veículo' in df_ipva_filtrado.columns:
                    config_cols_ipva['Ano do veículo'] = st.column_config.NumberColumn("Ano do veículo", format="%d")
                
                total_ipva = df_ipva_filtrado['Ipva estimado'].sum() if 'Ipva estimado' in df_ipva_filtrado.columns else 0

                # Relatório histórico de IPVA mantido apenas para consulta/registro.
                st.markdown(
                    f'<div class="ipva-resumo"><strong>Total de veículos listados:</strong> {len(df_ipva_filtrado)} &nbsp;|&nbsp; '
                    f'<strong>Valor Total Estimado:</strong> {fmt_br(total_ipva, True)}</div>',
                    unsafe_allow_html=True
                )

                col_btn, col_esp = st.columns([1, 2])
                with col_btn:
                    csv_ipva = df_ipva_filtrado.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')
                    st.download_button(
                        label="📥 Baixar Tabela Filtrada de IPVA",
                        data=csv_ipva,
                        file_name=f"Base_IPVA_Frota_{inst_ipva}_{ano_ipva}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                
                st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)

                # Tabela de IPVA padronizada no mesmo visual executivo do dashboard
                def _ipva_txt(v):
                    if pd.isna(v):
                        return "-"
                    txt = str(v).strip()
                    return "-" if txt.lower() in ("nan", "none", "") else txt

                def _ipva_int(v):
                    try:
                        return str(int(float(v)))
                    except:
                        return _ipva_txt(v)

                linhas_ipva_html = []
                for _, row in df_ipva_filtrado.iterrows():
                    inst_v = _ipva_txt(row.get('Instituição', '-'))
                    ano_base_v = _ipva_int(row.get('Ano base', '-'))
                    placa_v = _ipva_txt(row.get('Placa', '-'))
                    veiculo_v = _ipva_txt(row.get('Veículo', row.get('Modelo', '-')))
                    ano_veic_v = _ipva_int(row.get('Ano do veículo', '-'))
                    tipo_v = _ipva_txt(row.get('Tipo', '-'))
                    aliquota_raw = row.get('Alíquota', row.get('Aliquota', '-'))
                    aliquota_v = _ipva_txt(aliquota_raw)
                    if aliquota_v not in ('-', '') and '%' not in aliquota_v:
                        try:
                            n = float(str(aliquota_v).replace(',', '.'))
                            aliquota_v = f"{n:g}%"
                        except:
                            pass
                    ipva_v = row.get('Ipva estimado', 0)
                    try:
                        ipva_fmt = fmt_br(float(ipva_v), True)
                    except:
                        ipva_fmt = _ipva_txt(ipva_v)

                    linhas_ipva_html.append(
                        '<div class="ipva-table-row">'
                        f'<div>{inst_v}</div>'
                        f'<div class="ipva-center">{ano_base_v}</div>'
                        f'<div class="ipva-placa">{placa_v}</div>'
                        f'<div>{veiculo_v}</div>'
                        f'<div class="ipva-center">{ano_veic_v}</div>'
                        f'<div class="ipva-center">{tipo_v}</div>'
                        f'<div class="ipva-center">{aliquota_v}</div>'
                        f'<div class="ipva-money">{ipva_fmt}</div>'
                        '</div>'
                    )

                cabecalho_ipva = (
                    '<div class="ipva-table-header">'
                    '<div>🏢 Instituição</div>'
                    '<div>📅 Ano base</div>'
                    '<div>🚘 Placa</div>'
                    '<div>🚙 Veículo</div>'
                    '<div>📅 Ano do veículo</div>'
                    '<div>🏷️ Tipo</div>'
                    '<div>% &nbsp;Alíquota</div>'
                    '<div>💲 IPVA estimado</div>'
                    '</div>'
                )

                st.markdown(
                    '<div class="ipva-table-list"><div class="ipva-table-scroll">' + cabecalho_ipva
                    + ''.join(linhas_ipva_html) + '</div>'
                    + '</div>',
                    unsafe_allow_html=True
                )
            else:
                st.warning("Nenhum dado de IPVA encontrado ou erro de carregamento.")

        with tab_detalhes:
            st.markdown('<div class="manut-section-title">📑 Detalhamento dos Dados</div>', unsafe_allow_html=True)
            
            df_download = df_base_completa.drop(columns=['Mes_Num', '_KM_Informado'], errors='ignore')
            
            csv_data = df_download.to_csv(index=False, sep=';', decimal=',').encode('utf-8-sig')
            st.download_button(
                label="📥 Baixar Relatório Completo (Excel/CSV)",
                data=csv_data,
                file_name=f"Relatorio_Frotas_{inst_sel}_{mes_sel}_{ano_sel}.csv",
                mime="text/csv"
            )
            
            st.markdown('<div class="final-download-gap"></div>', unsafe_allow_html=True)
            
            colunas_moeda = [c for c in ['Custo de manutenção', 'Custo Combustível', 'Custo de seguro', 'Custo de Rastreador'] if c in df_download.columns]
            config_cols = {col: st.column_config.NumberColumn(col, format="R$ %.2f") for col in colunas_moeda}
            
            if 'Quilometragem' in df_download.columns:
                config_cols['Quilometragem'] = st.column_config.NumberColumn('Quilometragem', format="%.0f")
                
            st.dataframe(df_download, use_container_width=True, hide_index=True, column_config=config_cols)

    else:
        sidebar_saida()
        st.warning("Verifique o link do arquivo da planilha online ou certifique-se de que os dados foram publicados.")
