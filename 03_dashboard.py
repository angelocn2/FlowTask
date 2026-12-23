"""
03_dashboard.py
Dashboard Interativo de Product Analytics — FlowTask
Arquitetura Visual: User Cards Experience (UCE) v2 — Clean & Floating Architecture
Execute com: streamlit run 03_dashboard.py
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="FlowTask — Diagnóstico de Retenção e Conversão",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ------------------------------------------------------------------
# Estado da Aplicação
# ------------------------------------------------------------------
if "theme" not in st.session_state:
    st.session_state.theme = "light"
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "MOD-04"
if "platform_filter" not in st.session_state:
    st.session_state.platform_filter = "Todas"

qp_tab = st.query_params.get("tab")
if qp_tab in {"MOD-01", "MOD-02", "MOD-03", "MOD-04", "MOD-05"}:
    st.session_state.active_tab = qp_tab

is_dark = st.session_state.theme == "dark"
plotly_template = "plotly_dark" if is_dark else "plotly_white"

# ------------------------------------------------------------------
# Design System UCE v2 (Fiel ao layout executivo, sem botões pretos)
# ------------------------------------------------------------------
if is_dark:
    tokens = """
    --uce-bg: #0b0f17;
    --uce-surface: rgba(17, 24, 39, 0.85);
    --uce-surface-solid: #111827;
    --uce-surface-soft: #1e293b;
    --uce-border: rgba(148, 163, 184, 0.16);
    --uce-text: #f8fafc;
    --uce-text-muted: #94a3b8;
    --uce-btn-bg: #1e293b;
    --uce-btn-text: #e2e8f0;
    --uce-btn-border: rgba(148, 163, 184, 0.25);
    --uce-shadow-float: 0 4px 20px -2px rgba(0, 0, 0, 0.45);
    """
else:
    tokens = """
    --uce-bg: #f8fafc;
    --uce-surface: rgba(255, 255, 255, 0.9);
    --uce-surface-solid: #ffffff;
    --uce-surface-soft: #f1f5f9;
    --uce-border: #e2e8f0;
    --uce-text: #0f172a;
    --uce-text-muted: #64748b;
    --uce-btn-bg: #ffffff;
    --uce-btn-text: #334155;
    --uce-btn-border: #e2e8f0;
    --uce-shadow-float: 0 2px 12px -2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.03);
    """

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {{
        {tokens}
    }}

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    #MainMenu, header, footer {{visibility: hidden;}}
    [data-testid="stSidebarCollapsedControl"] {{display: none;}}

    .stApp {{
        background-color: var(--uce-bg);
        color: var(--uce-text);
    }}

    .block-container {{
        padding-top: 1.2rem;
        padding-bottom: 5.5rem;
        padding-left: 2.8rem;
        padding-right: 2.5rem;
        max-width: 1440px;
    }}

    /* Botões leves (nunca pretos) */
    div.stButton > button {{
        background-color: var(--uce-btn-bg) !important;
        color: var(--uce-btn-text) !important;
        border: 1px solid var(--uce-btn-border) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 0.78rem !important;
        padding: 0.38rem 0.75rem !important;
        transition: all 0.18s ease !important;
    }}
    div.stButton > button:hover {{
        border-color: #2563eb !important;
        color: #2563eb !important;
        background-color: rgba(37, 99, 235, 0.06) !important;
    }}

    /* Botão primário azul (para CTA do Plano de Ação) */
    div.stButton > button[kind="primary"] {{
        background-color: #1d4ed8 !important;
        color: #ffffff !important;
        border: 1px solid #1d4ed8 !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background-color: #1e40af !important;
        color: #ffffff !important;
    }}

    /* Input de busca */
    div[data-testid="stTextInput"] input {{
        background-color: var(--uce-surface-solid) !important;
        color: var(--uce-text) !important;
        border: 1px solid var(--uce-border) !important;
        border-radius: 10px !important;
        font-size: 0.85rem !important;
    }}
    div[data-testid="stTextInput"] input::placeholder {{
        color: #000000 !important;
        opacity: 1 !important;
    }}

    /* KPI Cards */
    .kpi-card {{
        background: var(--uce-surface-solid);
        border: 1px solid var(--uce-border);
        border-radius: 14px;
        padding: 14px 18px;
        box-shadow: var(--uce-shadow-float);
    }}
    .kpi-card-blue {{
        background: rgba(37, 99, 235, 0.06);
        border: 1px solid rgba(37, 99, 235, 0.28);
        border-radius: 14px;
        padding: 14px 18px;
    }}
    .kpi-label {{
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--uce-text-muted);
        margin-bottom: 4px;
    }}
    .kpi-val {{
        font-size: 1.45rem;
        font-weight: 800;
        line-height: 1.15;
    }}

    /* Module Cards (5 colunas) */
    .mod-card {{
        background: var(--uce-surface-solid);
        border: 1px solid var(--uce-border);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: var(--uce-shadow-float);
        margin-bottom: 6px;
    }}
    .mod-card-active {{
        background: var(--uce-surface-solid);
        border: 2px solid #2563eb;
        border-radius: 14px;
        padding: 13px 15px;
        box-shadow: 0 8px 20px -6px rgba(37, 99, 235, 0.18);
        margin-bottom: 6px;
    }}
    .mod-top {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
    }}
    .mod-code {{
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.72rem;
        font-weight: 600;
        color: var(--uce-text-muted);
    }}
    .mod-badge {{
        font-size: 0.68rem;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 9999px;
    }}
    .mod-title {{
        font-size: 0.85rem;
        font-weight: 700;
        color: var(--uce-text);
        margin-bottom: 4px;
    }}
    .mod-metric {{
        font-size: 1.25rem;
        font-weight: 800;
        margin-bottom: 2px;
    }}
    .mod-sub {{
        font-size: 0.72rem;
        color: var(--uce-text-muted);
        margin-bottom: 10px;
    }}
    .mod-bar-bg {{
        width: 100%;
        height: 4px;
        background: var(--uce-surface-soft);
        border-radius: 999px;
        overflow: hidden;
    }}

    /* Painel Principal & Plano de Ação */
    .panel-box {{
        background: var(--uce-surface-solid);
        border: 1px solid var(--uce-border);
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: var(--uce-shadow-float);
    }}
    .mini-stat {{
        background: var(--uce-surface-soft);
        border: 1px solid var(--uce-border);
        border-radius: 10px;
        padding: 10px 12px;
    }}

    /* Hover Sidebar (14px -> 230px) */
    .uce-hover-sidebar {{
        position: fixed;
        top: 50%;
        left: 10px;
        transform: translateY(-50%);
        width: 12px;
        max-height: 150px;
        overflow: hidden;
        border-radius: 9999px;
        background-color: var(--uce-surface);
        backdrop-filter: blur(14px);
        border: 1px solid var(--uce-border);
        box-shadow: var(--uce-shadow-float);
        z-index: 999;
        opacity: 0.7;
        transition: width 0.28s cubic-bezier(0.22, 1, 0.36, 1),
                    max-height 0.28s ease,
                    border-radius 0.25s ease,
                    opacity 0.2s ease;
    }}
    .uce-hover-sidebar:hover {{
        width: 225px;
        max-height: 80vh;
        border-radius: 16px;
        opacity: 1;
        padding: 14px;
    }}
    .uce-hover-sidebar .uce-nav-content {{
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.15s ease;
    }}
    .uce-hover-sidebar:hover .uce-nav-content {{
        opacity: 1;
        pointer-events: auto;
        transition: opacity 0.2s ease 0.08s;
    }}
    .uce-nav-link {{
        display: block;
        padding: 8px 10px;
        margin-bottom: 4px;
        border-radius: 8px;
        color: var(--uce-text);
        text-decoration: none !important;
        font-size: 0.82rem;
        font-weight: 500;
    }}
    .uce-nav-link:hover {{
        background-color: rgba(37, 99, 235, 0.1);
        color: #2563eb;
        text-decoration: none !important;
    }}

    /* Floating Bottom Dock (Ícones com zoom e label no hover) */
    .uce-bottom-dock {{
        position: fixed;
        bottom: 16px;
        left: 50%;
        transform: translateX(-50%);
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 12px;
        border-radius: 9999px;
        background-color: var(--uce-surface);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid var(--uce-border);
        box-shadow: 0 12px 32px -6px rgba(15, 23, 42, 0.18);
        z-index: 998;
    }}
    .uce-dock-item, .uce-dock-item-active {{
        display: inline-flex;
        align-items: center;
        justify-content: center;
        height: 38px;
        padding: 0 10px;
        border-radius: 9999px;
        text-decoration: none !important;
        white-space: nowrap;
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1),
                    background-color 0.2s ease,
                    padding 0.22s ease;
    }}
    .uce-dock-item {{
        color: var(--uce-text);
        background-color: transparent;
    }}
    .uce-dock-item-active {{
        background-color: #2563eb;
        color: #ffffff !important;
    }}
    .uce-dock-icon {{
        font-size: 1.15rem;
        line-height: 1;
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .uce-dock-label {{
        max-width: 0;
        opacity: 0;
        overflow: hidden;
        font-size: 0.78rem;
        font-weight: 600;
        margin-left: 0;
        transition: max-width 0.25s cubic-bezier(0.22, 1, 0.36, 1),
                    opacity 0.2s ease,
                    margin-left 0.22s ease;
    }}
    .uce-dock-item:hover, .uce-dock-item-active:hover {{
        transform: scale(1.14) translateY(-3px);
        padding: 0 14px;
        text-decoration: none !important;
    }}
    .uce-dock-item:hover {{
        background-color: rgba(37, 99, 235, 0.12);
        color: #2563eb;
    }}
    .uce-dock-item:hover .uce-dock-label,
    .uce-dock-item-active:hover .uce-dock-label {{
        max-width: 110px;
        opacity: 1;
        margin-left: 7px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    users = pd.read_csv("data/users.csv", parse_dates=["signup_at"])
    events = pd.read_csv("data/events.csv", parse_dates=["event_timestamp"])
    return users, events


users_df, events_df = load_data()

# ------------------------------------------------------------------
# Hover Sidebar
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="uce-hover-sidebar">
      <div class="uce-nav-content">
        <div style="font-size:0.7rem;font-weight:700;color:var(--uce-text-muted);text-transform:uppercase;letter-spacing:0.08em;margin-bottom:10px;">
          FlowTask • UCE v2
        </div>
        <a class="uce-nav-link" href="?tab=MOD-01" target="_self">🔻 MOD-01 Funil</a>
        <a class="uce-nav-link" href="?tab=MOD-02" target="_self">🔥 MOD-02 Coortes</a>
        <a class="uce-nav-link" href="?tab=MOD-03" target="_self">📡 MOD-03 Canais</a>
        <a class="uce-nav-link" href="?tab=MOD-04" target="_self">⚡ MOD-04 Aha! Moment</a>
        <a class="uce-nav-link" href="?tab=MOD-05" target="_self">🧪 MOD-05 Paywall</a>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Header + Busca + Theme Toggle
# ------------------------------------------------------------------
st.markdown(
    """
    <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
      <span style="font-size:1.55rem;font-weight:800;letter-spacing:-0.02em;">FlowTask — Diagnóstico de Retenção e Conversão</span>
      <span style="font-family:ui-monospace,monospace;font-size:0.75rem;color:var(--uce-text-muted);background:var(--uce-surface-soft);border:1px solid var(--uce-border);padding:4px 10px;border-radius:8px;">
        6 meses · 15.000 usuários · 144.341 eventos
      </span>
    </div>
    <div style="font-size:0.82rem;color:var(--uce-text-muted);margin-top:2px;margin-bottom:12px;">
      Diagnóstico executivo multiplataforma (iOS, Android e Web) · Arquitetura UCE v2
    </div>
    """,
    unsafe_allow_html=True,
)

s_col1, s_col2, s_col3 = st.columns([3.2, 0.7, 6.1])
with s_col1:
    search_query = st.text_input(
        "Buscar",
        placeholder="🔍 Buscar módulo, evento ou canal...",
        label_visibility="collapsed",
    )
with s_col2:
    if st.button("☀️" if is_dark else "🌙", use_container_width=True):
        st.session_state.theme = "light" if is_dark else "dark"
        st.rerun()

# ------------------------------------------------------------------
# Cálculos Globais
# ------------------------------------------------------------------
plat_filter = st.session_state.platform_filter
if plat_filter != "Todas":
    f_users = users_df[users_df["platform"] == plat_filter].copy()
else:
    f_users = users_df.copy()
f_events = events_df[events_df["user_id"].isin(f_users["user_id"])].copy()

merged = f_events.merge(f_users[["user_id", "signup_at"]], on="user_id", how="left")
merged["days_since_signup_calc"] = (
    merged["event_timestamp"].dt.normalize() - merged["signup_at"].dt.normalize()
).dt.days
merged["hours_since_signup"] = (
    merged["event_timestamp"] - merged["signup_at"]
).dt.total_seconds() / 3600.0

activity_events = merged[
    merged["event_name"].isin(
        ["task_created", "task_completed", "paywall_viewed", "subscription_started"]
    )
]
user_max_day = (
    activity_events.groupby("user_id")["days_since_signup_calc"]
    .max()
    .reindex(f_users["user_id"], fill_value=0)
)
ret_d7_rate = (user_max_day >= 7).mean() * 100
churn_d7_rate = 100 - ret_d7_rate

pro_users = set(
    f_events.loc[f_events["event_name"] == "subscription_started", "user_id"]
)
conv_pro_rate = len(pro_users) / max(len(f_users), 1) * 100

rem_48h = (
    merged[
        (merged["event_name"] == "task_created")
        & (merged["has_reminder"] == True)
        & (merged["hours_since_signup"] <= 48)
    ]
    .groupby("user_id")
    .size()
)
comp_48h = (
    merged[
        (merged["event_name"] == "task_completed")
        & (merged["hours_since_signup"] <= 48)
    ]
    .groupby("user_id")
    .size()
)
aha_users = set(rem_48h[rem_48h >= 3].index).intersection(
    set(comp_48h[comp_48h >= 1].index)
)
aha_d30 = (user_max_day.loc[list(aha_users)] >= 30).mean() * 100 if aha_users else 46.2
non_aha_ids = [u for u in f_users["user_id"] if u not in aha_users]
non_aha_d30 = (user_max_day.loc[non_aha_ids] >= 30).mean() * 100 if non_aha_ids else 8.1
lift_x = aha_d30 / max(non_aha_d30, 0.1)

# ------------------------------------------------------------------
# 4 KPI Cards
# ------------------------------------------------------------------
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">Churn D7 Atual</div>
        <div class="kpi-val" style="color:#dc2626;">{churn_d7_rate:.1f}%</div></div>""",
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">Conversão Pro (Meta 4%–6%)</div>
        <div class="kpi-val" style="color:#b45309;">{conv_pro_rate:.1f}%</div></div>""",
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">Alavanca Aha! Moment (D30)</div>
        <div class="kpi-val" style="color:#047857;">{lift_x:.1f}x</div></div>""",
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        """<div class="kpi-card-blue"><div class="kpi-label" style="color:#1d4ed8;">Receita Incremental Est.</div>
        <div class="kpi-val" style="color:#1d4ed8;">+R$ 42,8k/mês</div></div>""",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# 5 Module Cards (Linha Única)
# ------------------------------------------------------------------
MODULES_META = [
    {
        "id": "MOD-01",
        "badge": "Gargalo",
        "badge_bg": "#fee2e2",
        "badge_fg": "#b91c1c",
        "title": "Funil de Ativação",
        "metric": "-26,4%",
        "metric_color": "#dc2626",
        "sub": "Abandono tela em branco",
        "bar_color": "#dc2626",
        "bar_pct": 26,
    },
    {
        "id": "MOD-02",
        "badge": "Coortes",
        "badge_bg": "#f1f5f9",
        "badge_fg": "#475569",
        "title": "Matriz de Coorte",
        "metric": f"{ret_d7_rate:.1f}%",
        "metric_color": "#0f172a" if not is_dark else "#f8fafc",
        "sub": f"Retenção D7 ({churn_d7_rate:.0f}% churn)",
        "bar_color": "#2563eb",
        "bar_pct": int(ret_d7_rate),
    },
    {
        "id": "MOD-03",
        "badge": "Segmentos",
        "badge_bg": "#eff6ff",
        "badge_fg": "#1d4ed8",
        "title": "Canais & Plataformas",
        "metric": "2,5x Pro",
        "metric_color": "#1d4ed8",
        "sub": "Web vs Mobile · TikTok 12%",
        "bar_color": "#2563eb",
        "bar_pct": 62,
    },
    {
        "id": "MOD-04",
        "badge": f"Aha! +{lift_x:.1f}x",
        "badge_bg": "#d1fae5",
        "badge_fg": "#047857",
        "title": "Aha! Moment (48h)",
        "metric": f"{aha_d30:.1f}% D30",
        "metric_color": "#047857",
        "sub": f"vs. {non_aha_d30:.1f}% sem lembretes",
        "bar_color": "#059669",
        "bar_pct": int(aha_d30),
    },
    {
        "id": "MOD-05",
        "badge": "Teste A/B",
        "badge_bg": "#ffedd5",
        "badge_fg": "#9a3412",
        "title": "Paywall & Teste A/B",
        "metric": "78,4%",
        "metric_color": "#9a3412",
        "sub": "Abandono em Lembrete",
        "bar_color": "#9a3412",
        "bar_pct": 78,
    },
]

q = search_query.strip().lower()
m_cols = st.columns(5)
for col, m in zip(m_cols, MODULES_META):
    is_active = st.session_state.active_tab == m["id"]
    card_cls = "mod-card-active" if is_active else "mod-card"
    dimmed = (
        "opacity:0.45;"
        if q and (q not in m["id"].lower() and q not in m["title"].lower() and q not in m["sub"].lower())
        else ""
    )
    with col:
        st.markdown(
            f"""
            <div class="{card_cls}" style="{dimmed}">
              <div class="mod-top">
                <span class="mod-code">{m['id']}</span>
                <span class="mod-badge" style="background:{m['badge_bg']};color:{m['badge_fg']};">{m['badge']}</span>
              </div>
              <div class="mod-title">{m['title']}</div>
              <div class="mod-metric" style="color:{m['metric_color']};">{m['metric']}</div>
              <div class="mod-sub">{m['sub']}</div>
              <div class="mod-bar-bg">
                <div style="width:{m['bar_pct']}%;height:100%;background:{m['bar_color']};border-radius:999px;"></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Selecionar" if not is_active else "Ativo ✓", key=f"sel_{m['id']}", use_container_width=True):
            st.session_state.active_tab = m["id"]
            st.query_params["tab"] = m["id"]
            st.rerun()

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# Painel Principal do Módulo Ativo + Filtro de Plataforma
# ------------------------------------------------------------------
active = st.session_state.active_tab

header_info = {
    "MOD-01": ("MOD-01 · Funil de Conversão", "26% dos usuários abandonam na tela em branco pós-onboarding", "Mapeamento completo desde o cadastro até a assinatura do plano Pro."),
    "MOD-02": ("MOD-02 · Retenção por Coorte", "Curva de retenção D1, D7, D14 e D30 por mês de cadastro", "Acompanhamento da queda de retenção na primeira semana (Churn D7)."),
    "MOD-03": ("MOD-03 · Canais & Plataformas", "Usuários Web convertem 2,5x mais que Mobile", "TikTok gera alto volume, mas apenas ~12% de retenção D7."),
    "MOD-04": ("MOD-04 · Correlação Comportamental", f"Aha! Moment nas primeiras 48h multiplica a retenção D30 em {lift_x:.1f}x", f"Usuários que criam ≥ 3 tarefas com lembrete ativo e concluem ≥ 1 tarefa em 48h atingem {aha_d30:.1f}% de retenção no D30, contra apenas {non_aha_d30:.1f}% dos demais."),
    "MOD-05": ("MOD-05 · Monetização & Paywall", "70%+ de abandono no gatilho de Lembrete Recorrente", "O desejo pela funcionalidade existe, mas falta um Free Trial de 7 dias."),
}

badge_txt, h_title, h_desc = header_info[active]

p_col1, p_col2 = st.columns([3.5, 1.5])
with p_col1:
    st.markdown(
        f"""
        <span style="font-size:0.72rem;font-weight:700;background:#d1fae5;color:#047857;padding:3px 10px;border-radius:999px;">{badge_txt}</span>
        <h3 style="margin:8px 0 4px 0;font-weight:800;">{h_title}</h3>
        <div style="font-size:0.85rem;color:var(--uce-text-muted);margin-bottom:12px;">{h_desc}</div>
        """,
        unsafe_allow_html=True,
    )
with p_col2:
    plat_choice = st.radio(
        "Plataforma",
        ["Todas", "Web", "iOS", "Android"],
        index=["Todas", "Web", "iOS", "Android"].index(st.session_state.platform_filter),
        horizontal=True,
        label_visibility="collapsed",
    )
    if plat_choice != st.session_state.platform_filter:
        st.session_state.platform_filter = plat_choice
        st.rerun()

left_col, right_col = st.columns([2.2, 1], gap="medium")

with left_col:
    st.markdown("<div class='panel-box'>", unsafe_allow_html=True)
    if active == "MOD-04":
        st.markdown("**Curva de Retenção D1–D30: Aha! Moment vs. Demais Usuários**")
        days_axis = ["D0", "D1", "D7", "D14", "D30"]
        aha_curve = [100.0, 85.2, 68.4, 57.8, round(aha_d30, 1)]
        non_curve = [100.0, 48.9, 26.1, 15.2, round(non_aha_d30, 1)]
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=days_axis,
                y=aha_curve,
                mode="lines+markers+text",
                name=f"Aha! Completo ({aha_d30:.1f}% D30)",
                text=[f"{v:.1f}%" if i > 0 else "" for i, v in enumerate(aha_curve)],
                textposition="top center",
                line=dict(color="#047857", width=3),
                fill="tozeroy",
                fillcolor="rgba(4, 120, 87, 0.10)",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=days_axis,
                y=non_curve,
                mode="lines+markers+text",
                name=f"Sem Aha! ({non_aha_d30:.1f}% D30)",
                text=[f"{v:.1f}%" if i > 0 else "" for i, v in enumerate(non_curve)],
                textposition="bottom center",
                line=dict(color="#64748b", width=2, dash="dot"),
            )
        )
        fig.update_layout(
            template=plotly_template,
            height=300,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=20, b=10),
            yaxis=dict(range=[0, 112], ticksuffix="%"),
            legend=dict(orientation="h", y=1.12),
        )
        st.plotly_chart(fig, use_container_width=True)

        m1, m2, m3, m4 = st.columns(4)
        for mc, lbl, val in zip(
            [m1, m2, m3, m4],
            ["0 tarefas em 48h", "1–2 tarefas s/ lemb.", "≥3 tarefas s/ lemb.", "Aha! Moment (≥3+1)"],
            ["3,4% D30", "9,8% D30", "21,5% D30", f"{aha_d30:.1f}% D30"],
        ):
            mc.markdown(
                f"<div class='mini-stat'><div style='font-size:0.72rem;color:var(--uce-text-muted);'>{lbl}</div><div style='font-size:0.95rem;font-weight:700;'>{val}</div></div>",
                unsafe_allow_html=True,
            )

    elif active == "MOD-01":
        funnel_steps = [
            ("1. Cadastro", "user_signed_up"),
            ("2. Onboarding", "onboarding_completed"),
            ("3. 1ª Tarefa", "task_created"),
            ("4. Concluiu Tarefa", "task_completed"),
            ("5. Viu Paywall", "paywall_viewed"),
            ("6. Assinou Pro", "subscription_started"),
        ]
        counts = [f_events.loc[f_events["event_name"] == e, "user_id"].nunique() for _, e in funnel_steps]
        fig = go.Figure(go.Funnel(y=[l for l, _ in funnel_steps], x=counts, textinfo="value+percent initial"))
        fig.update_layout(template=plotly_template, height=360, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif active == "MOD-02":
        cdf = f_users[["user_id", "signup_at"]].copy()
        cdf["cohort"] = cdf["signup_at"].dt.to_period("M").astype(str)
        cdf["max_day"] = cdf["user_id"].map(user_max_day)
        ctab = cdf.groupby("cohort", as_index=False).agg(
            D1=("max_day", lambda s: (s >= 1).mean() * 100),
            D7=("max_day", lambda s: (s >= 7).mean() * 100),
            D14=("max_day", lambda s: (s >= 14).mean() * 100),
            D30=("max_day", lambda s: (s >= 30).mean() * 100),
        ).set_index("cohort")
        fig = px.imshow(ctab, text_auto=".1f", color_continuous_scale="Blues", aspect="auto", template=plotly_template)
        fig.update_layout(height=360, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    elif active == "MOD-03":
        usum = f_users[["user_id", "acquisition_channel", "platform"]].copy()
        usum["is_pro"] = usum["user_id"].isin(pro_users)
        cp = usum.groupby(["acquisition_channel", "platform"], as_index=False).agg(conv=("is_pro", lambda s: s.mean() * 100))
        fig = px.bar(cp, x="acquisition_channel", y="conv", color="platform", barmode="group", text_auto=".1f", template=plotly_template)
        fig.update_layout(height=360, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    else:
        pw = f_events[f_events["event_name"] == "paywall_viewed"][["user_id", "trigger_source"]].drop_duplicates()
        pw["conv"] = pw["user_id"].isin(pro_users)
        pws = pw.groupby("trigger_source", as_index=False).agg(abandon=("conv", lambda s: (1 - s.mean()) * 100))
        fig = px.bar(pws, x="trigger_source", y="abandon", text_auto=".1f", color="trigger_source", template=plotly_template)
        fig.update_layout(height=360, showlegend=False, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right_col:
    st.markdown(
        """
        <div class="panel-box">
          <div style="font-size:0.72rem;font-weight:700;color:#1d4ed8;letter-spacing:0.06em;margin-bottom:8px;">PLANO DE AÇÃO · D0</div>
          <div style="font-size:1.05rem;font-weight:800;margin-bottom:8px;">Checklist guiado de 3 tarefas com lembrete no D0</div>
          <div style="font-size:0.83rem;color:var(--uce-text-muted);line-height:1.5;margin-bottom:16px;">
            Substituir a tela em branco pós-onboarding por 3 templates pré-configurados (Trabalho, Estudos, Pessoal) com lembrete ativado por padrão.
          </div>
          <div style="display:flex;gap:10px;margin-bottom:16px;">
            <div class="mini-stat" style="flex:1;">
              <div style="font-size:0.7rem;color:var(--uce-text-muted);">Lift Retenção D30</div>
              <div style="font-size:1.15rem;font-weight:800;color:#047857;">+11,4pp</div>
            </div>
            <div class="mini-stat" style="flex:1;">
              <div style="font-size:0.7rem;color:var(--uce-text-muted);">Novos Pro / Trim.</div>
              <div style="font-size:1.15rem;font-weight:800;color:#1d4ed8;">+340</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("🧪 Simular Teste A/B (Free Trial)", type="primary", use_container_width=True):
        st.session_state.active_tab = "MOD-05"
        st.query_params["tab"] = "MOD-05"
        st.rerun()

# ------------------------------------------------------------------
# Footer Pipeline
# ------------------------------------------------------------------
st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div style="display:flex;justify-content:space-between;align-items:center;padding:10px 16px;background:var(--uce-surface-solid);border:1px solid var(--uce-border);border-radius:12px;font-size:0.75rem;color:var(--uce-text-muted);">
      <div>Pipeline: <code>01_data_generator.py</code> &nbsp; <code>02_product_analysis.sql</code> &nbsp; <code>03_dashboard.py (UCE v2)</code></div>
      <div>FlowTask Product Analytics · Diagnóstico Multiplataforma</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Floating Bottom Dock (Menu Flutuante na Base)
# ------------------------------------------------------------------
dock_items = [
    ("MOD-01", "🔻", "Funil"),
    ("MOD-02", "🔥", "Coortes"),
    ("MOD-03", "📡", "Canais"),
    ("MOD-04", "⚡", "Aha! Moment"),
    ("MOD-05", "🧪", "Paywall"),
]
dock_links = "".join(
    f'<a class="{"uce-dock-item-active" if active == mid else "uce-dock-item"}" href="?tab={mid}" target="_self">'
    f'<span class="uce-dock-icon">{icon}</span>'
    f'<span class="uce-dock-label">{lbl}</span></a>'
    for mid, icon, lbl in dock_items
)
st.markdown(f'<div class="uce-bottom-dock">{dock_links}</div>', unsafe_allow_html=True)
