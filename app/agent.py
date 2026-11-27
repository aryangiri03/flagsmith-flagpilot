
import json
import re

from groq import Groq

from app.config import get_settings
from app.tools.flagsmith_tools import list_features


CREATE_TOOL = [
    {
        "type": "function",
        "function": {
            "name": "create_feature",
            "description": "Prepare a new Flagsmith feature flag.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Feature flag name in snake_case"
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of the feature flag"
                    }
                },
                "required": ["name", "description"],
                "additionalProperties": False
            }
        }
    }
]


def extract_features(response):
    """Handle list and paginated Flagsmith API responses."""

    data = response.get("features", response)

    if isinstance(data, dict):
        data = data.get(
            "results",
            data.get("data", [])
        )

    if isinstance(data, list):
        return data

    return []


def is_create_request(request):
    """Identify requests to create a feature flag."""

    text = request.lower()

    create_words = [
        "create", "add", "make", "introduce"
    ]

    feature_words = [
        "feature", "flag"
    ]

    return (
        any(word in text for word in create_words)
        and any(word in text for word in feature_words)
    )


def propose_action(user_request: str) -> dict:

    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)

    # STEP 1: Handle feature creation requests.
    if is_create_request(user_request):

        # Fetch existing Flagsmith features automatically.
        existing_response = list_features()
        existing_features = extract_features(existing_response)

        existing_names = {
            str(feature.get("name", "")).strip().casefold()
            for feature in existing_features
            if isinstance(feature, dict)
        }

        # STEP 2: Force Groq to call create_feature.
        response = client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {
                    "role": "system",
                    "content": """
You are FlagPilot, an assistant for Flagsmith.

Extract the requested feature flag name and description.

Rules:
- Use snake_case for feature names.
- Preserve the intended meaning.
- If no description is supplied, generate a short description.
- Do not execute anything.
- Always call the create_feature function.
"""
                },
                {
                    "role": "user",
                    "content": user_request
                }
            ],
            tools=CREATE_TOOL,
            tool_choice={
                "type": "function",
                "function": {
                    "name": "create_feature"
                }
            },
            temperature=0
        )

        message = response.choices[0].message

        if not message.tool_calls:
            return {
                "kind": "error",
                "message": "Groq did not return the required create_feature call."
            }

        # STEP 3: Extract function arguments.
        arguments = json.loads(
            message.tool_calls[0].function.arguments
        )

        name = str(arguments.get("name", "")).strip()
        description = str(
            arguments.get("description", "")
        ).strip()

        if not name or not description:
            return {
                "kind": "error",
                "message": "Feature name or description is missing."
            }

        if len(name) > 200 or len(description) > 500:
            return {
                "kind": "error",
                "message": "Feature name or description is too long."
            }

        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            return {
                "kind": "error",
                "message": "Invalid feature name. Use letters, numbers, underscores or hyphens."
            }

        # STEP 4: Check for duplicates.
        if name.casefold() in existing_names:
            return {
                "kind": "duplicate",
                "message": f"The feature flag '{name}' already exists.",
                "feature_name": name
            }

        # STEP 5: Return a proposal for approval.
        return {
            "kind": "tool_proposal",
            "tool_name": "create_feature",
            "arguments": {
                "name": name,
                "description": description
            },
            "requires_approval": True
        }

    # STEP 6: Handle read-only listing requests.
    if "list" in user_request.lower() and (
        "feature" in user_request.lower()
        or "flag" in user_request.lower()
    ):
        return {
            "kind": "message",
            "message": json.dumps(
                list_features(),
                indent=2,
                default=str
            )
        }

    return {
        "kind": "message",
        "message": (
            "I currently support listing and creating "
            "Flagsmith feature flags. Other operations "
            "will be added in the next development phase."
        )
    }
