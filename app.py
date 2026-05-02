import sqlite3
from datetime import date

import pandas as pd
import streamlit as st


DB_NAME = "allenamenti.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS allenamenti (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            settimana TEXT NOT NULL,
            tipo TEXT NOT NULL,
            numero INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def salva_allenamento(settimana, tipo, numero):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO allenamenti (settimana, tipo, numero) VALUES (?, ?, ?)",
        (settimana, tipo, numero),
    )
    conn.commit()
    conn.close()


def carica_dati():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(
        "SELECT settimana, tipo, numero FROM allenamenti ORDER BY settimana",
        conn,
    )
    conn.close()
    return df


init_db()

st.title("Monitor allenamenti")

st.subheader("Carica allenamenti settimanali")

settimana = st.date_input("Settimana", value=date.today())

with st.form("form_allenamenti"):
    testo = st.text_input(
        "Allenamenti",
        placeholder="Esempio: 2 palestra, 1 corsa, 1 kayak",
    )

    carica = st.form_submit_button("Carica")

    if carica:
        elementi = testo.split(",")

        for elemento in elementi:
            parti = elemento.strip().split(" ", 1)

            if len(parti) == 2:
                numero = int(parti[0])
                tipo = parti[1].strip().lower()
                salva_allenamento(str(settimana), tipo, numero)

        st.success("Allenamenti caricati")

df = carica_dati()

st.subheader("Tabella allenamenti")
st.dataframe(df, use_container_width=True)

st.subheader("Grafico allenamenti")

if not df.empty:
    grafico = df.pivot_table(
        index="settimana",
        columns="tipo",
        values="numero",
        aggfunc="sum",
        fill_value=0,
    )

    st.bar_chart(grafico)
else:
    st.info("Nessun allenamento caricato")