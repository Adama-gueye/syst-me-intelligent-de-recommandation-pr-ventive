def compute_stress(data):
    score = 0.0

    # Vitesse moyenne
    vitesse = data.get("vitesse_moyenne", 0)
    if vitesse > 130:
        score += 0.5
    elif vitesse > 100:
        score += 0.3

    # Freinages brutaux
    freinages = data.get("freinage_brutal", 0)
    if freinages > 50:
        score += 0.3
    elif freinages > 10:
        score += 0.15

    # Conditions météo
    meteo = data.get("meteo", "")
    if meteo in ["Pluie", "Brouillard"]:
        score += 0.2

    return min(score, 1.0)


def compute_risk(stress_score):
    if stress_score >= 0.7:
        return "Élevé"
    elif stress_score >= 0.4:
        return "Moyen"
    return "Faible"

