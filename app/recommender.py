"""
Système intelligent de recommandation préventive pour la sécurité routière.

Ce module implémente un algorithme de recommandation basé sur :
- Les comportements de conduite (vitesse, freinages)
- Le contexte routier (zone, météo)
- L'analyse historique (données Cassandra)
- Le graphe de risque (Neo4j)
"""

from typing import Dict, List, Tuple


def compute_recommendations(
    data: Dict,
    stress: float,
    risk: str,
    historical_data: List[Dict] = None,
) -> Tuple[List[str], Dict]:
    """Générer des recommandations préventives intelligentes.

    Args:
        data: Données de conduite actuelles (vitesse, freinages, zone, météo)
        stress: Score de stress (0.0 à 1.0)
        risk: Niveau de risque ("Faible", "Moyen", "Élevé")
        historical_data: Données historiques du conducteur (optionnelles)

    Returns:
        Tuple (liste de recommandations, dict de détails)
    """
    recommendations = []
    details = {
        "risk_factors": [],
        "priority": "LOW" if risk == "Faible" else "MEDIUM" if risk == "Moyen" else "HIGH",
        "actions": [],
    }

    vitesse = data.get("vitesse_moyenne", 0)
    freinages = data.get("freinage_brutal", 0)
    zone = data.get("zone", "")
    meteo = data.get("meteo", "")

    # ===== Analyse du comportement de vitesse =====
    if vitesse > 130:
        recommendations.append(
            "⚠️ RALENTIR : votre vitesse est excessive. "
            "Réduisez-la de 20-30 km/h pour améliorer votre sécurité."
        )
        details["risk_factors"].append("Vitesse élevée")
        details["actions"].append("reduce_speed")

    elif vitesse > 100 and zone == "Urbaine":
        recommendations.append(
            "🚗 Ajuster votre vitesse : vous êtes en zone urbaine. "
            "Limitez-vous à 50-90 km/h."
        )
        details["risk_factors"].append("Vitesse inappropriée pour zone urbaine")
        details["actions"].append("adjust_speed_urban")

    # ===== Analyse des freinages =====
    if freinages > 20:
        recommendations.append(
            "🛑 Freinages trop fréquents : adoptez une conduite plus fluide. "
            "Anticipez votre freinage et maintenez des distances de sécurité."
        )
        details["risk_factors"].append("Freinages brutaux fréquents")
        details["actions"].append("smooth_braking")

    # ===== Analyse du contexte météorologique =====
    if meteo == "Brouillard":
        recommendations.append(
            "🌫️ Attention brouillard : réduisez votre vitesse de 30%. "
            "Augmentez votre distance de sécurité et allumez vos feux."
        )
        details["risk_factors"].append("Conditions météo dégradées (brouillard)")
        details["actions"].append("fog_protocol")

    elif meteo == "Pluie":
        recommendations.append(
            "🌧️ Pluie détectée : réduisez votre vitesse de 20%. "
            "Augmentez votre distance de sécurité (2x en conditions normales)."
        )
        details["risk_factors"].append("Conditions météo dégradées (pluie)")
        details["actions"].append("rain_protocol")

    # ===== Analyse du stress et du risque =====
    if stress >= 0.7:
        recommendations.append(
            "😰 Stress élevé détecté : "
            "prenez une pause de 15-20 minutes dans un endroit sûr. "
            "Hydratez-vous et respirez profondément."
        )
        details["risk_factors"].append("Stress élevé")
        details["actions"].append("take_break")

    elif stress >= 0.4:
        recommendations.append(
            "⚡ Stress modéré : restez vigilant. "
            "Écoutez de la musique calme si cela vous aide."
        )
        details["risk_factors"].append("Stress modéré")
        details["actions"].append("reduce_stress")

    # ===== Recommandations contextuelles par zone =====
    if zone == "Autoroute":
        if vitesse < 80:
            recommendations.append(
                "🛣️ Autoroute : augmentez votre vitesse. "
                "Vous rolez trop lentement pour une autoroute (vitesse minimale ~80 km/h)."
            )
        if freinages > 5:
            recommendations.append(
                "🛣️ Autoroute : planifiez votre sortie à l'avance. "
                "Trop de freinages successifs relévent une mauvaise planification."
            )

    elif zone == "Rurale":
        recommendations.append(
            "🌄 Route rurale : attention aux animaux et aux virages. "
            "Restez vigilant et respectez les limitations."
        )

    # ===== Recommandations par défaut =====
    if not recommendations:
        recommendations.append(
            "✅ Bonne conduite ! Continuez à respecter les règles de sécurité."
        )
        details["actions"].append("maintain_safe_driving")

    return recommendations, details


def get_risk_mitigation_plan(
    data: Dict,
    stress: float,
    risk: str,
) -> Dict:
    """Générer un plan d'atténuation des risques adapté au contexte.

    Returns:
        Dict contenant les objectifs à court/moyen terme et les actions.
    """
    recommendations, details = compute_recommendations(data, stress, risk)

    plan = {
        "risk_level": risk,
        "stress_score": stress,
        "immediate_actions": [
            action for action in details["actions"]
            if action in ["reduce_speed", "smooth_braking", "take_break"]
        ],
        "monitoring_actions": [
            action for action in details["actions"]
            if action not in ["reduce_speed", "smooth_braking", "take_break"]
        ],
        "recommendations": recommendations,
    }

    return plan


# Fonction de compatibilité retrodef generate_recommendation(risk_level):
    if risk_level == "Élevé":
        return "Ralentir immédiatement et faire une pause"
    elif risk_level == "Moyen":
        return "Adopter une conduite plus prudente"
    return "Conduite normale"
