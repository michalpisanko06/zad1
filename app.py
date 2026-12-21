import streamlit as st

from magazyn import generuj_towary, niskie_stany, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")

st.title("Magazyn (Etap 1 – pamięć RAM)")
st.caption("Dane istnieją tylko w pamięci sesji Streamlit – bez zapisu na dysk.")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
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
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, ilosc
            )
            st.success(f"Przyjęto {ilosc} szt. towaru: {towar.strip()}.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, ilosc
            )
            st.success(f"Wydano {ilosc} szt. towaru: {towar.strip()}.")
    except ValueError as exc:
        st.error(str(exc))

st.subheader("Stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

with st.expander("Niskie stany (próg ≤ 5 szt.)"):
    st.dataframe(
        niskie_stany(st.session_state["towary"], prog=5),
        use_container_width=True,
        hide_index=True,
    )
