"""Sonarr provider implementation.

Tags are on series, not episodes. The bulk editor operates on series IDs.
API mapping (v3): GET /api/v3/series, PUT /api/v3/series/editor.
"""

from arr_tool.http import ArrClient
from arr_tool.models import TaggedItem
from arr_tool.providers.base import ArrProvider


class SonarrProvider(ArrProvider):
    """Sonarr API v3 provider."""

    name = "sonarr"

    def __init__(self, client: ArrClient) -> None:
        self._client = client

    def test_connection(self) -> None:
        """Raise on connection or auth failure."""
        self._client.get("system/status")

    def get_tag_id(self, tag_name: str) -> int | None:
        """Return tag ID for tag_name (case-insensitive), or None if not found."""
        tags = self._client.get("tag")
        for tag in tags:
            if tag["label"].lower() == tag_name.lower():
                return tag["id"]
        return None

    def get_tagged(self, tag_id: int) -> list[TaggedItem]:
        """Fetch full series library, return items carrying tag_id."""
        series_list = self._client.get("series")
        items = []
        for series in series_list:
            if tag_id in series["tags"]:
                items.append(
                    TaggedItem(
                        provider=self.name,
                        item_id=series["id"],
                        label=series["title"],
                    )
                )
        return items

    def remove_tag(self, item_ids: list[int], tag_id: int) -> None:
        """Bulk-remove tag_id from item_ids via the Sonarr series editor."""
        self._client.put(
            "series/editor",
            {"seriesIds": item_ids, "tags": [tag_id], "applyTags": "remove"},
        )
