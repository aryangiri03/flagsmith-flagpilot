import requests
from app.config import get_settings

class FlagsmithAPIError(RuntimeError):
    pass

class FlagsmithClient:
    def __init__(self):
        settings = get_settings()
        self.base_url = settings.flagsmith_api_url.rstrip("/")
        self.project_id = settings.flagsmith_project_id
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Api-Key {settings.flagsmith_management_api_token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        })

    def _request(self, method: str, path: str, **kwargs):
        response = self.session.request(
            method, f"{self.base_url}{path}", timeout=25, **kwargs
        )
        if not response.ok:
            # Do not include request headers or secrets in errors/logs.
            raise FlagsmithAPIError(
                f"Flagsmith returned HTTP {response.status_code}: "
                f"{response.text[:1000]}"
            )
        if response.status_code == 204 or not response.content:
            return {"success": True}
        return response.json()

    def list_projects(self):
        return self._request("GET", "/projects/")

    def list_features(self):
        return self._request("GET", f"/projects/{self.project_id}/features/")

    def create_feature(self, name: str, description: str):
        payload = {
            "name": name,
            "type": "STANDARD",
            "description": description,
        }
        return self._request(
            "POST", f"/projects/{self.project_id}/features/", json=payload
        )

    def update_feature(self, feature_id: int, name: str | None = None,
                       description: str | None = None):
        # Flagsmith's feature detail endpoint accepts feature updates.
        current = self._request(
            "GET", f"/projects/{self.project_id}/features/{feature_id}/"
        )
        payload = dict(current)
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        # Avoid sending read-only nested/project fields back to the API.
        payload = {
            key: payload[key] for key in ("name", "description", "type")
            if key in payload
        }
        return self._request(
            "PUT",
            f"/projects/{self.project_id}/features/{feature_id}/",
            json=payload,
        )
