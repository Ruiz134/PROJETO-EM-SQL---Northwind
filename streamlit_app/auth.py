import os

import streamlit as st

USERS: dict[str, dict] = {
    "avaliador": {
        "label": "🔒 avaliador — restrito",
        "password": "avaliador123",
        "caption": "Pode criar/substituir views. Sem INSERT, DELETE ou DROP TABLE.",
    },
    "postgres": {
        "label": "🔑 postgres — admin",
        "password": os.environ.get("DB_PASSWORD_ADMIN", "postgres"),
        "caption": "Superusuário com acesso completo ao banco.",
    },
}


def active_user() -> str:
    """Retorna o usuário efetivo considerando se a sessão admin está autenticada."""
    if (
        st.session_state.get("_db_user") == "postgres"
        and st.session_state.get("_admin_auth")
    ):
        return "postgres"
    return "avaliador"


def active_credentials() -> tuple[str, str]:
    """Retorna (usuário, senha) do usuário efetivo atual."""
    user = active_user()
    return user, USERS[user]["password"]


def render_auth_sidebar() -> None:
    """Renderiza o bloco de conexão/autenticação. Chamar dentro de 'with st.sidebar:'."""
    st.markdown("**Conexão com o banco**")

    db_user_sel = st.radio(
        "Usuário",
        options=list(USERS.keys()),
        format_func=lambda u: USERS[u]["label"],
        key="_db_user",
        label_visibility="collapsed",
    )

    if db_user_sel == "postgres":
        if not st.session_state.get("_admin_auth"):
            with st.form("admin_login", clear_on_submit=True):
                pwd_input = st.text_input(
                    "Senha do postgres",
                    type="password",
                    placeholder="••••••••",
                )
                login_ok = st.form_submit_button(
                    "Acessar como admin", use_container_width=True
                )

            if login_ok:
                if pwd_input == USERS["postgres"]["password"]:
                    st.session_state["_admin_auth"] = True
                    st.rerun()
                else:
                    st.error("Senha incorreta.")

            st.caption("⚠️ Usando **avaliador** até autenticar.")
        else:
            st.success("✅ Conectado como **postgres (admin)**.")
            if st.button("🔓 Encerrar sessão admin", use_container_width=True):
                st.session_state["_admin_auth"] = False
                st.rerun()
    else:
        st.session_state.pop("_admin_auth", None)
        st.caption(USERS["avaliador"]["caption"])
