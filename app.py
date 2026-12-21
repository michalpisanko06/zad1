from datetime import datetime
import pandas as pd
import streamlit as st

from magazyn import generuj_towary, niskie_stany, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1+", layout="centered")

st.title("Magazyn (Etap 1 – ulepszony)")
st.caption("Dane istnieją tylko w pamięci sesji Streamlit – bez zapisu na dysk.")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = []

with st.sidebar:
    st.header("Ustawienia widoku")
    prog_niskiego_stanu = st.slider(
        "Próg niskich stanów (szt.)",
        min_value=0,
        max_value=20,
        value=5,
    )
    szukaj = st.text_input("Szukaj towaru", placeholder="np. Paleta")
    tylko_niskie = st.checkbox("Pokaż tylko niskie stany")

    if st.button("Resetuj sesję (seed=42)", use_container_width=True):
        st.session_state["towary"] = generuj_towary(seed=42)
        st.session_state["historia"] = []
        st.rerun()

df_aktualny = st.session_state["towary"]
df_niskie = niskie_stany(df_aktualny, prog=prog_niskiego_stanu)

col1, col2, col3 = st.columns(3)
col1.metric("Łącznie sztuk", int(df_aktualny["liczba"].sum()))
col2.metric("Pozycje", len(df_aktualny))
col3.metric(f"Niskie stany (≤ {prog_niskiego_stanu})", len(df_niskie))

dostepne_nazwy = df_aktualny["nazwa"].tolist()

with st.form("formularz_operacji"):
    tryb_wpisu = st.radio(
        "Źródło nazwy towaru",
        options=["Wybierz z listy", "Wpisz nową nazwę"],
        horizontal=True,
    )

    if tryb_wpisu == "Wybierz z listy" and dostepne_nazwy:
        towar = st.selectbox("Towar", options=dostepne_nazwy)
    else:
        towar = st.text_input("Towar", placeholder="np. Paleta H1")

    ilosc = int(st.number_input("Ilość", min_value=1, step=1, value=1))
    operacja = st.selectbox("Operacja", options=["Przyjęcie", "Wydanie"])
    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    nazwa_czystsza = towar.strip()
    try:
        if operacja == "Przyjęcie":
            nowy_df = przyjecie(df_aktualny, nazwa_czystsza, ilosc)
            komunikat = f"Przyjęto {ilosc} szt. towaru: {nazwa_czystsza}."
        else:
            nowy_df = wydanie(df_aktualny, nazwa_czystsza, ilosc)
            komunikat = f"Wydano {ilosc} szt. towaru: {nazwa_czystsza}."

        stan_po = int(
            nowy_df.loc[
                nowy_df["nazwa"].str.lower() == nazwa_czystsza.lower(),
                "liczba",
            ].iloc[0]
        )

        st.session_state["towary"] = nowy_df
        st.session_state["historia"].insert(
            0,
            {
                "czas": datetime.now().strftime("%H:%M:%S"),
                "operacja": operacja,
                "towar": nazwa_czystsza,
                "ilość": ilosc,
                "stan_po": stan_po,
            },
        )
        st.success(komunikat)
    except ValueError as exc:
        st.error(str(exc))

df_widok = st.session_state["towary"].copy()
if szukaj.strip():
    df_widok = df_widok[
        df_widok["nazwa"].str.contains(szukaj.strip(), case=False, na=False)
    ]
if tylko_niskie:
    df_widok = df_widok[df_widok["liczba"] <= prog_niskiego_stanu]

st.subheader("Stan magazynu")
st.dataframe(df_widok, use_container_width=True, hide_index=True)

with st.expander(f"Niskie stany (próg ≤ {prog_niskiego_stanu} szt.)"):
    st.dataframe(
        niskie_stany(st.session_state["towary"], prog=prog_niskiego_stanu),
        use_container_width=True,
        hide_index=True,
    )

st.subheader("Historia operacji (w tej sesji)")
if st.session_state["historia"]:
    st.dataframe(
        pd.DataFrame(st.session_state["historia"]),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Brak wykonanych operacji w bieżącej sesji.")
