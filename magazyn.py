from __future__ import annotations

import random
import pandas as pd

KOLUMNY = ["nazwa", "liczba"]

PRZYKLADOWE_TOWARY = [
    "Paleta EUR",
    "Folia stretch",
    "Karton 60x40",
    "Taśma pakowa",
    "Łożysko 6205",
    "Czujnik indukcyjny",
    "Złączka pneumatyczna",
]


def _normalizuj_df(df: pd.DataFrame) -> pd.DataFrame:
    """Zwraca kopię DataFrame z poprawnymi kolumnami i typami."""
    kopia = df.copy()
    if list(kopia.columns) != KOLUMNY:
        raise ValueError("DataFrame musi mieć kolumny dokładnie: 'nazwa' i 'liczba'.")
    kopia["nazwa"] = kopia["nazwa"].astype(str).str.strip()
    kopia["liczba"] = kopia["liczba"].astype(int)
    return kopia


def _waliduj_operacje(nazwa: str, n: int, etykieta: str) -> str:
    """Sprawdza nazwę towaru oraz dodatnią ilość całkowitą."""
    nazwa_czystsza = str(nazwa).strip()
    if not nazwa_czystsza:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError(f"Ilość ({etykieta}) musi być liczbą całkowitą większą od 0.")
    return nazwa_czystsza


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy magazynu wyłącznie w pamięci."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": rng.randint(1, 25)}
        for nazwa in PRZYKLADOWE_TOWARY
    ]
    return pd.DataFrame(wiersze, columns=KOLUMNY)


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Przyjmuje n sztuk towaru i zwraca nowy DataFrame (nie modyfikuje wejścia)."""
    nazwa_czystsza = _waliduj_operacje(nazwa, n, "przyjęcia")

    wynik = _normalizuj_df(df)
    maska = wynik["nazwa"].str.lower() == nazwa_czystsza.lower()

    if maska.any():
        indeksy = wynik.index[maska]
        aktualny_stan = int(wynik.loc[indeksy[0], "liczba"])
        wynik.loc[indeksy[0], "liczba"] = aktualny_stan + n
        return wynik

    nowy_wiersz = pd.DataFrame(
        [{"nazwa": nazwa_czystsza, "liczba": int(n)}],
        columns=KOLUMNY,
    )
    return pd.concat([wynik, nowy_wiersz], ignore_index=True)


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Wydaje n sztuk towaru i zwraca nowy DataFrame; przy 0 wiersz pozostaje."""
    nazwa_czystsza = _waliduj_operacje(nazwa, n, "wydania")

    wynik = _normalizuj_df(df)
    maska = wynik["nazwa"].str.lower() == nazwa_czystsza.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czystsza}' nie istnieje w magazynie.")

    idx = wynik.index[maska][0]
    stan_obecny = int(wynik.loc[idx, "liczba"])

    if n > stan_obecny:
        raise ValueError(
            f"Za mało towaru '{nazwa_czystsza}': dostępnych {stan_obecny}, żądano {n}."
        )

    wynik.loc[idx, "liczba"] = stan_obecny - n
    return wynik


def niskie_stany(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię towarów ze stanem mniejszym lub równym progowi."""
    if isinstance(prog, bool) or prog < 0:
        raise ValueError("Próg stanu nie może być ujemny.")
    wynik = _normalizuj_df(df)
    filtrowane = wynik[wynik["liczba"] <= prog].sort_values(
        by=["liczba", "nazwa"], ascending=[True, True]
    )
    return filtrowane.reset_index(drop=True)
