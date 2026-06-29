import os

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, inspect, text

_HOST = os.environ.get("DB_HOST", "localhost")
_PORT = os.environ.get("DB_PORT", "5432")
_DB   = os.environ.get("DB_NAME", "northwind")


@st.cache_resource
def get_engine(user: str, password: str):
    return create_engine(
        f"postgresql+psycopg2://{user}:{password}@{_HOST}:{_PORT}/{_DB}"
    )


@st.cache_data(ttl=30)
def list_views(user: str, password: str) -> list[str]:
    engine = get_engine(user, password)
    return sorted(inspect(engine).get_view_names(schema="public"))


def fetch_definition(user: str, password: str, view: str) -> str:
    engine = get_engine(user, password)
    with engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT definition FROM pg_views "
                "WHERE schemaname = 'public' AND viewname = :v"
            ),
            {"v": view},
        ).fetchone()
    return (row[0] or "").strip()


def apply_view(user: str, password: str, view: str, body: str) -> None:
    engine = get_engine(user, password)
    with engine.begin() as conn:
        conn.execute(text(f'DROP VIEW IF EXISTS public."{view}" CASCADE'))
        conn.execute(text(f'CREATE VIEW public."{view}" AS\n{body}'))


@st.cache_data(ttl=300, show_spinner=False)
def load_view(user: str, password: str, view: str, version: int) -> pd.DataFrame:
    engine = get_engine(user, password)
    with engine.connect() as conn:
        return pd.read_sql(f'SELECT * FROM public."{view}"', conn)


@st.cache_data(ttl=60)
def list_tables(user: str, password: str) -> list[str]:
    engine = get_engine(user, password)
    return sorted(inspect(engine).get_table_names(schema="public"))


@st.cache_data(ttl=60, show_spinner=False)
def load_table(user: str, password: str, table: str) -> pd.DataFrame:
    engine = get_engine(user, password)
    with engine.connect() as conn:
        result = conn.execute(text(f'SELECT * FROM public."{table}"'))
        df = pd.DataFrame(result.fetchall(), columns=result.keys())
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].apply(
                lambda x: "<binary>" if isinstance(x, (bytes, memoryview)) else x
            )
    return df
