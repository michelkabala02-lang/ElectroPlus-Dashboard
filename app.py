import streamlit as st
import pandas as pd
import plotly.express as px

# Configuration de la page
st.set_page_config(
    page_title="ElectroPlus - Tableau de bord",
    layout="wide"
)

# Chargement des données
df = pd.read_excel(
    "Ventes_ElectroPlus_2025.xlsx",
    sheet_name="Ventes"
)

boutiques = pd.read_excel(
    "Ventes_ElectroPlus_2025.xlsx",
    sheet_name="Boutiques"
)

# Préparation des dates
df["Date"] = pd.to_datetime(df["Date"])
df["Mois"] = df["Date"].dt.to_period("M").dt.to_timestamp()

# Titre de l'application
st.markdown(
    """
    <div style="background-color:#123B5D;
                padding:25px;
                border-radius:12px;
                text-align:center;">
        <h1 style="color:white;">
            ⚡ ELECTROPLUS
        </h1>
        <h3 style="color:white;">
            Tableau de bord de pilotage commercial
        </h3>
        <p style="color:#DCE6F1;">
            Analyse des performances commerciales | Année 2025
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.success("Données chargées avec succès !")

st.write("Aperçu des ventes :")
st.dataframe(df.head())
# Filtre par type de client
st.subheader("Filtrer les ventes")

type_client = st.radio(
    "Type de client :",
    ["Tous", "Particulier", "Entreprise"],
    horizontal=True
)

# Filtre par type de client
if type_client == "Tous":
    df_filtre = df.copy()
else:
    df_filtre = df[df["Type_Client"] == type_client]

# ==================================
# BARRE LATÉRALE : FILTRES
# ==================================

st.sidebar.markdown("## ⚙️ PARAMÈTRES D'ANALYSE")
st.sidebar.caption("Personnalisez les données affichées")
st.sidebar.divider()

# Initialisation des données filtrées
if type_client == "Tous":
    df_filtre = df.copy()
else:
    df_filtre = df[df["Type_Client"] == type_client]

# Filtre par ville
villes = ["Toutes"] + sorted(
    df["Ville"].dropna().unique().tolist()
)

ville_selectionnee = st.sidebar.selectbox(
    "📍 Choisir une ville",
    villes,
    key="filtre_ville"
)

if ville_selectionnee != "Toutes":
    df_filtre = df_filtre[
        df_filtre["Ville"] == ville_selectionnee
    ]

# Filtre par catégorie
categories = ["Toutes"] + sorted(
    df["Catégorie"].dropna().unique().tolist()
)

categorie_selectionnee = st.sidebar.selectbox(
    "📦 Choisir une catégorie",
    categories,
    key="filtre_categorie"
)

if categorie_selectionnee != "Toutes":
    df_filtre = df_filtre[
        df_filtre["Catégorie"] == categorie_selectionnee
    ]

# Filtre par mode de paiement
modes_paiement = ["Tous"] + sorted(
    df["Mode_Paiement"].dropna().unique().tolist()
)

mode_selectionne = st.sidebar.selectbox(
    "💳 Choisir un mode de paiement",
    modes_paiement,
    key="filtre_paiement"
)

if mode_selectionne != "Tous":
    df_filtre = df_filtre[
        df_filtre["Mode_Paiement"] == mode_selectionne
    ]

st.sidebar.divider()

st.sidebar.write(
    f"Nombre de ventes filtrées : {len(df_filtre)}"
)
# Calcul des indicateurs après filtrage
ca_total = df_filtre["Montant_USD"].sum()

nombre_ventes = len(df_filtre)

panier_moyen = (
    ca_total / nombre_ventes
    if nombre_ventes > 0 else 0
)

# Calcul du chiffre d'affaires Mobile Money
ca_mobile = df_filtre.loc[
    df_filtre["Mode_Paiement"] == "Mobile Money",
    "Montant_USD"
].sum()

part_mobile = (
    ca_mobile / ca_total * 100
    if ca_total > 0 else 0
)
if mode_selectionne != "Tous":
    df_filtre = df_filtre[
        df_filtre["Mode_Paiement"] == mode_selectionne
    ]
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Nombre de ventes", len(df_filtre))

with col2:
    st.metric(
        "Chiffre d'affaires filtré",
        f"{df_filtre['Montant_USD'].sum():,.2f} USD"
    )

with col3:
    panier_moyen = (
        df_filtre["Montant_USD"].mean()
        if len(df_filtre) > 0 else 0
    )
    st.metric("Panier moyen", f"{panier_moyen:,.2f} USD")

# Chiffre d'affaires Mobile Money
ca_mobile = df_filtre[
    df_filtre["Mode_Paiement"] == "Mobile Money"
]["Montant_USD"].sum()

# Part du Mobile Money
part_mobile = (ca_mobile / ca_total * 100) if ca_total > 0 else 0

# Affichage du KPI
st.metric(
    "Part du Mobile Money",
    f"{part_mobile:.2f}%"
)
st.subheader("Chiffre d'affaires par catégorie")

ca_categorie = (
    df_filtre.groupby("Catégorie")["Montant_USD"]
    .sum()
    .reset_index()
)

fig_categorie = px.bar(
    ca_categorie,
    x="Catégorie",
    y="Montant_USD",
    color="Catégorie",
    text_auto=".2s",
    title="Chiffre d'affaires par catégorie"
)

st.plotly_chart(
    fig_categorie,
    use_container_width=True,
    key="graphique_ca_categorie"
)
# Distribution des montants par catégorie
st.subheader("Distribution des ventes par catégorie")

fig_box = px.box(
    df_filtre,
    x="Catégorie",
    y="Montant_USD",
    color="Catégorie",
    title="Distribution des montants des ventes par catégorie"
)

st.plotly_chart(fig_box, use_container_width=True)
# Exercice 1 : rentabilité par boutique

# Calcul du chiffre d'affaires par boutique
ca_boutique = df_filtre.groupby(
    "Code_Boutique", as_index=False
)["Montant_USD"].sum()

# Fusion avec les informations des boutiques
rentabilite = pd.merge(
    ca_boutique,
    boutiques,
    on="Code_Boutique",
    how="inner"
)

# Calcul du chiffre d'affaires par m²
rentabilite["CA_m2"] = (
    rentabilite["Montant_USD"] / rentabilite["Surface_m2"]
)

# Classement des boutiques
rentabilite = rentabilite.sort_values(
    by="CA_m2", ascending=False
)

st.subheader("Rentabilité par boutique")

st.dataframe(rentabilite)

st.success(
    f"Boutique la plus rentable : "
    f"{rentabilite.iloc[0]['Boutique']} "
    f"avec {rentabilite.iloc[0]['CA_m2']:.2f} USD/m²"
)
# Exercice 2 : évolution mensuelle du CA par catégorie

ca_mensuel = df_filtre.groupby(
    ["Mois", "Catégorie"],
    as_index=False
)["Montant_USD"].sum()

fig_mensuel = px.line(
    ca_mensuel,
    x="Mois",
    y="Montant_USD",
    color="Catégorie",
    markers=True,
    title="Évolution mensuelle du CA par catégorie"
)

st.subheader("Évolution mensuelle du chiffre d'affaires")

st.plotly_chart(
    fig_mensuel,
    use_container_width=True,
    key="graphique_mensuel_exercice"
)
# PROJET FINAL : SYNTHESE POUR LA DIRECTION

st.header("📊 Synthèse commerciale - ElectroPlus 2025")

# Graphique 1 : évolution mensuelle
st.subheader("1. Évolution mensuelle du chiffre d'affaires")
st.plotly_chart(
    fig_mensuel,
    use_container_width=True,
    key="graphique_mensuel_final"
)

# Graphique 2 : chiffre d'affaires par catégorie
st.subheader("2. Chiffre d'affaires par catégorie")

ca_categorie = df_filtre.groupby(
    "Catégorie",
    as_index=False
)["Montant_USD"].sum()

fig_categorie = px.bar(
    ca_categorie,
    x="Catégorie",
    y="Montant_USD",
    color="Catégorie",
    title="Chiffre d'affaires par catégorie"
)

st.plotly_chart(
    fig_categorie,
    use_container_width=True,
    key="graphique_categorie_final"
)

# Graphique 3 : rentabilité par boutique
st.subheader("3. Chiffre d'affaires par m² et par boutique")

fig_boutique = px.bar(
    rentabilite,
    x="Boutique",
    y="CA_m2",
    color="Boutique",
    title="Performance commerciale par m²"
)
st.plotly_chart(
    fig_boutique,
    use_container_width=True,
    key="graphique_boutique_final"
)
# Calcul du chiffre d'affaires filtré
ca_total = df_filtre["Montant_USD"].sum()
# Calcul des indicateurs KPI
nombre_ventes = len(df_filtre)

panier_moyen = (
    ca_total / nombre_ventes
    if nombre_ventes > 0 else 0
)
# Affichage des KPI
st.subheader("Indicateurs clés de performance")

col1, col2, col3, col4 = st.columns(4)

# Affichage des indicateurs KPI
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    label="💰 Chiffre d'affaires",
    value=f"{ca_total:,.2f} USD"
)

col2.metric(
    label="🛒 Nombre de ventes",
    value=f"{nombre_ventes:,}"
)

col3.metric(
    label="📊 Panier moyen",
    value=f"{panier_moyen:,.2f} USD"
)

col4.metric(
    label="📱 Part du Mobile Money",
    value=f"{part_mobile:.2f}%"
)

st.divider()

# Graphique professionnel : CA par ville
st.subheader("🌍 Chiffre d'affaires par ville")

ca_ville = (
    df_filtre.groupby("Ville", as_index=False)["Montant_USD"]
    .sum()
    .sort_values("Montant_USD", ascending=False)
)

fig_ville = px.bar(
    ca_ville,
    x="Ville",
    y="Montant_USD",
    color="Ville",
    text_auto=",.2f",
    title="Performance commerciale par ville",
    labels={
        "Ville": "Ville",
        "Montant_USD": "Chiffre d'affaires (USD)"
    }
)

fig_ville.update_layout(
    template="plotly_white",
    title_x=0.5,
    showlegend=False,
    xaxis_title="Ville",
    yaxis_title="Chiffre d'affaires (USD)",
    font=dict(size=13)
)

fig_ville.update_traces(
    textposition="outside",
    marker_line_width=1
)

st.plotly_chart(
    fig_ville,
    use_container_width=True,
    key="graphique_ca_ville"

)

st.subheader("Chiffre d'affaires par mode de paiement")

ca_paiement = (
    df_filtre.groupby("Mode_Paiement")["Montant_USD"]
    .sum()
    .reset_index()
)

fig_paiement = px.pie(
    ca_paiement,
    names="Mode_Paiement",
    values="Montant_USD",
    title="Répartition du chiffre d'affaires par paiement",
    hole=0.4
)

st.plotly_chart(
    fig_paiement,
    use_container_width=True,
    key="graphique_ca_paiement"
)
st.subheader("Évolution mensuelle du chiffre d'affaires")

ca_mensuel = (
    df_filtre.groupby("Mois")["Montant_USD"]
    .sum()
    .reset_index()
    .sort_values("Mois")
)

fig_mensuel = px.line(
    ca_mensuel,
    x="Mois",
    y="Montant_USD",
    markers=True,
    title="Évolution mensuelle du chiffre d'affaires"
)

st.plotly_chart(
    fig_mensuel,
    use_container_width=True,
    key="graphique_ca_mensuel"
)
fig_mensuel.update_traces(
    line=dict(width=3),
    marker=dict(size=9),
    mode="lines+markers+text",
    text=ca_mensuel["Montant_USD"].apply(
        lambda x: f"{x:,.0f} $"
    ),
    textposition="top center"
)
