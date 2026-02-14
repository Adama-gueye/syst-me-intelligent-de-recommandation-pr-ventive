import sys
from pathlib import Path
import uuid
from datetime import datetime

# Add parent directory to path to allow imports from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st

# Imports from project packages
from app.simulator import simulate_drive
from app.scoring import compute_stress, compute_risk
from app.recommender import compute_recommendations, get_risk_mitigation_plan
from services.graph_service import update_graph
from services.cache_service import save_recommendation

# Import DB clients
from db.cassandra_client import get_cassandra_session
from db.redis_client import get_redis_client
from db.neo4j_client import get_neo4j_driver

# ===== Database connections =====
session = get_cassandra_session()
redis = get_redis_client()
neo4j_driver = get_neo4j_driver()


def save_historique(data, stress=None, risk=None):
    """Save driving history into Cassandra if available."""
    if session is None:
        print("Cassandra session not available — historique non enregistré.")
        return

    try:
        # Convert driver_id string to UUID for Cassandra
        conducteur_uuid = uuid.UUID(data["driver_id"])

        # Insert into Cassandra
        session.execute(
            """
            INSERT INTO historique_conduite (
                id_conducteur,
                date_event,
                zone,
                meteo,
                vitesse_moyenne,
                freinage_brutal,
                stress_score,
                risk_level
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                conducteur_uuid,
                datetime.now(),
                data.get("zone"),
                data.get("meteo"),
                data.get("vitesse_moyenne"),
                data.get("freinage_brutal"),
                stress,
                risk,
            ),
        )
        print("Historique enregistré dans Cassandra.")
    except Exception as e:
        print(f"Erreur lors de l'enregistrement dans Cassandra: {e}")


def save_recommendation_redis(driver_id, message):
    """Save a recommendation to Redis if available."""
    if redis is None:
        print("Redis client not available — recommendation non sauvegardée.")
        return

    try:
        redis.set(f"driver:{driver_id}:recommendation", message)
        print("Recommendation sauvegardée dans Redis.")
    except Exception as e:
        print(f"Erreur lors de la sauvegarde dans Redis: {e}")


# ===== Streamlit UI =====
st.set_page_config(page_title="Système de Prévention des Accidents", layout="wide")

st.title("🚗 Système Intelligent de Prévention des Accidents Routiers")
st.markdown(
    """
    Bienvenue sur notre système de recommandation préventive basé sur IA.
    Entrez vos données de conduite pour recevoir des recommandations intelligentes.
    """
)

# Sidebar with DB status
with st.sidebar:
    st.header("📊 État des connexions")
    cassandra_status = "✅ Connectée" if session is not None else "❌ Non disponible"
    redis_status = "✅ Connectée" if redis is not None else "❌ Non disponible"
    neo4j_status = "✅ Connectée" if neo4j_driver is not None else "❌ Non disponible"

    st.write(f"**Cassandra**: {cassandra_status}")
    st.write(f"**Redis**: {redis_status}")
    st.write(f"**Neo4j**: {neo4j_status}")

# Main form
st.subheader("📝 Entrer les données de conduite")

with st.form("form_conduite"):
    col1, col2 = st.columns(2)

    with col1:
        zone = st.selectbox("📍 Zone", ["Urbaine", "Autoroute", "Rurale"])
        meteo = st.selectbox("🌤️ Météo", ["Soleil", "Pluie", "Brouillard"])

    with col2:
        vitesse_moyenne = st.number_input(
            "🏎️ Vitesse moyenne (km/h)", min_value=0, max_value=200, value=0
        )
        freinage_brutal = st.number_input(
            "🛑 Nombre de freinages brutaux", min_value=0, value=0
        )

    submitted = st.form_submit_button("📊 Analyser la conduite", use_container_width=True)

# Process the form
if submitted:
    # Prepare data
    data = {
        "driver_id": str(uuid.uuid4()),
        "zone": zone,
        "meteo": meteo,
        "vitesse_moyenne": vitesse_moyenne,
        "freinage_brutal": freinage_brutal,
    }

    # Compute stress and risk
    stress = compute_stress(data)
    risk = compute_risk(stress)

    # Save to database
    save_historique(data, stress, risk)

    # ===== Display Results =====
    st.success("✅ Données de conduite enregistrées !")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Stress Score", f"{stress:.2f}", delta=None)
    with col2:
        color = "🔴" if risk == "Élevé" else "🟡" if risk == "Moyen" else "🟢"
        st.metric("Niveau de Risque", f"{color} {risk}", delta=None)
    with col3:
        st.metric("Zone", zone, delta=None)

    # ===== Recommendations =====
    st.subheader("💡 Recommandations Préventives")

    recommendations, details = compute_recommendations(data, stress, risk)

    for i, rec in enumerate(recommendations, 1):
        st.info(rec)

    # ===== Risk Mitigation Plan =====
    st.subheader("📋 Plan d'Atténuation des Risques")
    plan = get_risk_mitigation_plan(data, stress, risk)

    col1, col2 = st.columns(2)
    with col1:
        st.write("**Actions Immédiates:**")
        if plan["immediate_actions"]:
            for action in plan["immediate_actions"]:
                st.write(f"- {action}")
        else:
            st.write("Aucune action immédiate requise.")

    with col2:
        st.write("**Actions de Suivi:**")
        if plan["monitoring_actions"]:
            for action in plan["monitoring_actions"]:
                st.write(f"- {action}")
        else:
            st.write("Aucune action de suivi requise.")

    # ===== Update Neo4j Graph =====
    if risk == "Élevé":
        st.warning("⚠️ Risque élevé détecté ! Mise à jour du graphe d'analyse...")
        update_graph(
            driver_id=data["driver_id"],
            behavior="Conduite agressive" if vitesse_moyenne > 130 else "Conduite prudente",
            emotion="Stress élevé" if stress >= 0.7 else "Stress normal",
            risk=risk,
            recommendation=recommendations[0] if recommendations else "Conduire prudemment",
        )

    # ===== Save Recommendations to Redis =====
    if recommendations:
        main_recommendation = recommendations[0]
        save_recommendation_redis(data["driver_id"], main_recommendation)

    # ===== Data Summary =====
    st.subheader("📊 Résumé des Données")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.write(f"**Vitesse**: {vitesse_moyenne} km/h")
    with col2:
        st.write(f"**Freinages**: {freinage_brutal}")
    with col3:
        st.write(f"**Zone**: {zone}")
    with col4:
        st.write(f"**Météo**: {meteo}")


# ===== Mode Simulation =====
st.divider()
st.subheader("🎯 Mode Simulation Automatique")

if st.button("🔄 Générer une conduite aléatoire", use_container_width=True):
    simulated_data = simulate_drive()

    st.info(f"**Données simulées générées (ID: {simulated_data['driver_id'][:8]}...)**")

    stress = compute_stress(simulated_data)
    risk = compute_risk(stress)

    save_historique(simulated_data, stress, risk)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Vitesse", f"{simulated_data['vitesse_moyenne']:.1f} km/h")
    with col2:
        st.metric("Freinages", simulated_data["freinage_brutal"])
    with col3:
        st.metric("Stress", f"{stress:.2f}")
    with col4:
        st.metric("Risque", risk)

    recommendations, _ = compute_recommendations(simulated_data, stress, risk)
    st.info(f"**Recommandation principale**: {recommendations[0]}")
