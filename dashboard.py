import streamlit as st
import pandas as pd
import plotly.express as px

# Configurazione pagina
st.set_page_config(page_title="Dashboard Analisi Attività", layout="wide")

st.title("Dashboard Attività Chiuse")
st.markdown(
    "Questa app locale mostra le attività CLOSED per anno, con filtri per risorsa e metriche riassuntive."
)

@st.cache_data
def load_data():
    file_path = "C:/Users/Corbelli.DOMEUROSETS/Documents/Training ML/ACTIVE.xlsx"
    df = pd.read_excel(file_path, sheet_name="Attività-sDBR")
    return df

# Carica i dati
df = load_data()

df["year"] = pd.to_numeric(df["year"], errors="coerce")

anni = sorted(df["year"].dropna().unique())
anno_selezionato = st.sidebar.selectbox(
    "Seleziona anno",
    anni,
    index=anni.index(2026) if 2026 in anni else 0,
)

# Filtri
st.sidebar.header("Filtri")
risorse = df["Principale risorsa coinvolta R&D"].dropna().unique()
risorse = sorted(risorse)
risorse_selezionate = st.sidebar.multiselect(
    "Seleziona risorse",
    risorse,
    default=risorse[:5] if len(risorse) >= 5 else risorse,
)

# Calcolo dei dati chiusi
df_closed = df[(df["STATUS"] == "CLOSED") & (df["year"] == anno_selezionato)].copy()
df_closed = df_closed.dropna(subset=["Completion date"])
df_closed["suggested relesase date"] = pd.to_numeric(
    df_closed["suggested relesase date"], errors="coerce"
)
df_closed["Completion date"] = pd.to_numeric(
    df_closed["Completion date"], errors="coerce"
)
df_closed["duration"] = df_closed["Completion date"] - df_closed["suggested relesase date"]
df_closed.loc[
    (df_closed["duration"] > 40) & (df_closed["suggested relesase date"] < 15),
    "duration",
] -= 52

if df_closed.empty:
    st.warning("Nessuna attività chiusa trovata per l'anno selezionato.")
    st.stop()

# Metriche principali
st.subheader(f"Riepilogo anno {anno_selezionato}")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Attività chiuse", len(df_closed))
col2.metric("Durata media", f"{df_closed['duration'].mean():.1f}")
col3.metric("Durata mediana", f"{df_closed['duration'].median():.1f}")
col4.metric("Risorse uniche", len(risorse))

# Grafico distribuzione generale
fig_overall = px.histogram(
    df_closed,
    x="duration",
    nbins=40,
    title="Distribuzione della durata delle attività chiuse",
    labels={"duration": "Durata (giorni)", "count": "Conteggio"},
    marginal="box",
)
fig_overall.update_traces(marker_color="steelblue")
fig_overall.update_layout(bargap=0.1)

# Grafico top 10 risorse per durata media
top10 = (
    df_closed.groupby("Principale risorsa coinvolta R&D")["duration"]
    .agg(["mean", "count"])
    .sort_values("mean", ascending=False)
    .head(10)
    .reset_index()
)
top10["mean"] = top10["mean"].round(1)
fig_top10 = px.bar(
    top10,
    x="mean",
    y="Principale risorsa coinvolta R&D",
    orientation="h",
    title="Top 10 risorse per durata media",
    labels={
        "mean": "Durata media (giorni)",
        "Principale risorsa coinvolta R&D": "Risorsa",
    },
)
fig_top10.update_layout(yaxis={"categoryorder": "total ascending"})

st.plotly_chart(fig_overall, use_container_width=True)
st.plotly_chart(fig_top10, use_container_width=True)

if risorse_selezionate:
    st.header("Analisi per risorsa selezionata")
    for risorsa in risorse_selezionate:
        data_risorsa = df_closed[df_closed["Principale risorsa coinvolta R&D"] == risorsa]
        if data_risorsa.empty:
            st.write(f"Nessun dato per {risorsa}")
            continue

        fig = px.histogram(
            data_risorsa,
            x="duration",
            nbins=30,
            title=f"Durata attività per {risorsa}",
            labels={"duration": "Durata (giorni)", "count": "Conteggio"},
            marginal="box",
        )
        fig.update_traces(marker_color="orange")
        st.plotly_chart(fig, use_container_width=True)

        stats = data_risorsa["duration"].describe()
        st.write(
            f"Attività: {len(data_risorsa)} | media: {stats['mean']:.1f} | mediana: {stats['50%']:.1f} | min: {stats['min']:.1f} | max: {stats['max']:.1f}"
        )
else:
    st.info("Seleziona una o più risorse nella barra laterale per vedere i grafici dettagliati.")

st.header("Statistiche riassuntive")
st.write(f"Durata media: {df_closed['duration'].mean():.2f} giorni")
st.write(f"Durata mediana: {df_closed['duration'].median():.2f} giorni")
st.write(f"Durata minima: {df_closed['duration'].min():.2f} giorni")
st.write(f"Durata massima: {df_closed['duration'].max():.2f} giorni")
