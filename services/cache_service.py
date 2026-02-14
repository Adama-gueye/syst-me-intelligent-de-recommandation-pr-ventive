from db.redis_client import get_redis_client

redis = get_redis_client()

def save_recommendation(driver_id, message):
    """Save a recommendation to Redis if available."""
    if redis is None:
        print("Redis client not available — recommendation non sauvegardée.")
        return

    try:
        redis.set(f"driver:{driver_id}:recommendation", message)
        print("Recommendation sauvegardée dans Redis.")
    except Exception as e:
        print(f"Erreur lors de la sauvegarde dans Redis: {e}")
