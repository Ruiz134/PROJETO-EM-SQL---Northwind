from pathlib import Path

import streamlit as st
from streamlit_ace import st_ace

import auth
import db
from views_metadata import VIEW_META


def inject_custom_css() -> None:
    css = Path("style.css").read_text()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


st.set_page_config(
    page_title="Northwind SQL Views",
    page_icon="🗄️",
    layout="wide",
)

inject_custom_css()

with st.sidebar:

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.image("pics/LOGO_QUADRADA.png", width=140)

    st.markdown("## SQL Views Explorer")
    st.caption(
        "Portfólio de análises SQL · Northwind  \n"
        "by [Alan Ruiz](https://github.com/Ruiz134)"
    )
    st.divider()

    st.markdown("## Créditos")
    st.markdown(
        "**Luciano Vasconcelos**  \n"
        "Professor da Jornada de Dados  \n"
    )

    img_col, link_col = st.columns([1, 6])
    with img_col:
        st.image("pics/git.gif", width=28)
    with link_col:
        st.markdown("[Repositório Luciano](https://github.com/lvgalvao/Northwind-SQL-Analytics/tree/main)")

    img_col, link_col = st.columns([1, 6])
    with img_col:
        st.image("pics/party28.gif", width=28)
    with link_col:
        st.markdown("[Jornada de Dados](https://suajornadadedados.com.br/)")

    st.divider()

    auth.render_auth_sidebar()

    st.divider()

    st.markdown(
        "**Stack técnica**\n"
        "- PostgreSQL 16\n"
        "- Docker Compose\n"
        "- Streamlit\n"
        "- SQLAlchemy"
    )

user, pwd = auth.active_credentials()

views = db.list_views(user, pwd)
if not views:
    st.error("Nenhuma view encontrada no schema `public`.")
    st.stop()

views_ordenadas = sorted(
    views,
    key=lambda v: VIEW_META.get(v, {}).get("question", v)
)

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-eyebrow">Jornada de Dados &nbsp;·&nbsp; Northwind Analytics</div>
        <div class="hero-title">📝 Desafio SQL — Northwind</div>
        <div class="hero-sub">
            7 queries avançadas sobre o banco Northwind — Window Functions, CTEs, JOINs, NTILE e mais.
        </div>
        <div class="hero-chips">
            <span class="hero-chip">🐘 PostgreSQL 16</span>
            <span class="hero-chip">🐳 Docker</span>
            <span class="hero-chip">⚡ Streamlit</span>
            <span class="hero-chip">🔗 SQLAlchemy</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-label">
        <div class="section-label-icon">📋</div>
        <div>
            <div class="section-label-sub">Navegação</div>
            <div class="section-label-text">Selecione a pergunta de análise</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
selected = st.selectbox(
    "📋 Selecione a pergunta de análise",
    options=views_ordenadas,
    format_func=lambda v: VIEW_META.get(v, {}).get("question", v),
    label_visibility="collapsed",
)
st.divider()

_state_key = f"{selected}@{user}"
if st.session_state.get("_active_key") != _state_key:
    st.session_state["_active_key"]   = _state_key
    st.session_state["_data_version"] = 0

_view_sql = VIEW_META.get(selected, {}).get("sql") or db.fetch_definition(user, pwd, selected)

title = VIEW_META.get(selected, {}).get("title", selected)
desc  = VIEW_META.get(selected, {}).get("desc", "")
tags  = VIEW_META.get(selected, {}).get("tags", [])

badges = "".join(f'<span class="sql-tag">{t}</span>' for t in tags)

st.markdown(
    f"""
    <div class="view-header-card">
        <div class="view-header-title">{title}</div>
        <div>{badges}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if desc:
    st.markdown(desc)

st.markdown(
    """
    <div class="section-label" style="margin-top: 0.5rem;">
        <div class="section-label-icon">📝</div>
        <div>
            <div class="section-label-sub">Editor</div>
            <div class="section-label-text">SQL Studio</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.info(
    "Abaixo esta a query SQL que criei para responder cada pergunta do desafio.  \n"
    "Edite o SQL abaixo e clique em **Executar alteração** para aplicar no banco.  \n"
    "Use **Restaurar original** para desfazer.",
    icon="ℹ️",
)
key_base = f"ace_sql_{selected}"
editor_version_key = f"_editor_version_{selected}"

if editor_version_key not in st.session_state:
    st.session_state[editor_version_key] = 0

if st.session_state.get(f"_reset_pending_{selected}"):
    st.session_state[editor_version_key] += 1
    st.session_state[f"_reset_pending_{selected}"] = False

key = f"{key_base}_{st.session_state[editor_version_key]}"

if key not in st.session_state:
    st.session_state[key] = _view_sql

sql_input = st_ace(
    value=st.session_state[key],
    language="sql",
    theme="monokai",
    font_size=14,
    tab_size=4,
    show_gutter=True,
    show_print_margin=False,
    wrap=False,
    auto_update=True,
    height=560,
    key=key,
)

col_run, col_reset, _ = st.columns([1, 1, 0.01])

with col_run:
    if st.button("▶️ Executar alteração", use_container_width=True, type="primary"):
        if sql_input and sql_input.strip():
            try:
                db.apply_view(user, pwd, selected, sql_input)
                st.session_state["_data_version"] = (
                    st.session_state.get("_data_version", 0) + 1
                )
                st.success(f"✅ View `{selected}` atualizada com sucesso!")
            except Exception as exc:
                st.error(f"**Erro PostgreSQL:**\n\n```\n{exc}\n```")
        else:
            st.warning("O editor está vazio.")

with col_reset:
    if st.button("🔄 Restaurar original", use_container_width=True):
        st.session_state[f"_reset_pending_{selected}"] = True
        st.rerun()

st.divider()
st.markdown(
    """
    <div class="section-label">
        <div class="section-label-icon">✅</div>
        <div>
            <div class="section-label-sub">Output</div>
            <div class="section-label-text">Resultado</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    df_view = db.load_view(
        user, pwd, selected, version=st.session_state.get("_data_version", 0)
    )
    m1, m2, _ = st.columns([1, 1, 0.1])
    m1.metric("Linhas", f"{len(df_view):,}")
    m2.metric("Colunas", len(df_view.columns))
    st.dataframe(df_view, use_container_width=True, hide_index=True)
except Exception as exc:
    st.error(f"**Erro ao consultar view:**\n\n```\n{exc}\n```")


st.divider()
st.markdown(
    """
    <div class="section-label">
        <div class="section-label-icon">🗂️</div>
        <div>
            <div class="section-label-sub">Explorador</div>
            <div class="section-label-text">Tabelas do Banco Northwind</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    "Consulte qualquer tabela base do banco para entender a estrutura dos dados que alimentam as análises acima."
)

tables = db.list_tables(user, pwd)
if tables:
    col_sel, col_info = st.columns([3, 7])

    with col_sel:
        selected_table = st.selectbox(
            "Selecione uma tabela",
            options=tables,
            key="table_selector",
        )

    try:
        df_table = db.load_table(user, pwd, selected_table)

        with col_info:
            t1, t2 = st.columns(2)
            t1.metric("Linhas", f"{len(df_table):,}")
            t2.metric("Colunas", len(df_table.columns))

        st.dataframe(df_table, use_container_width=True, hide_index=True)

    except Exception as exc:
        st.error(f"**Erro ao consultar tabela `{selected_table}`:**\n\n```\n{exc}\n```")
else:
    st.warning("Nenhuma tabela encontrada no schema `public`.")
