from app.flagsmith_client import FlagsmithClient

def list_features() -> dict:
    """List feature flags in the configured Flagsmith project."""
    return {"features": FlagsmithClient().list_features()}

def create_feature(name: str, description: str) -> dict:
    """Create a standard feature flag. It is not automatically enabled."""
    return {"created": FlagsmithClient().create_feature(name, description)}

def update_feature(feature_id: int, name: str | None = None,
                   description: str | None = None) -> dict:
    """Update a feature's name and/or description. Does not change rollout state."""
    return {"updated": FlagsmithClient().update_feature(feature_id, name, description)}
