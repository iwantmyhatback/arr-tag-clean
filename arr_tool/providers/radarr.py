"""Radarr provider implementation."""

from arr_tool.http import ArrClient
from arr_tool.models import TaggedItem
from arr_tool.providers.base import ArrProvider


class RadarrProvider(ArrProvider):
    """Radarr API v3 provider."""

    name = "radarr"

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
        """Fetch full movie library, return items carrying tag_id."""
        movies = self._client.get("movie")
        items = []
        for movie in movies:
            if tag_id in movie["tags"]:
                items.append(
                    TaggedItem(
                        provider=self.name,
                        item_id=movie["id"],
                        label=f"{movie['title']} ({movie['year']})",
                    )
                )
        return items

    def remove_tag(self, item_ids: list[int], tag_id: int) -> None:
        """Bulk-remove tag_id from item_ids via the Radarr movie editor."""
        self._client.put(
            "movie/editor",
            {"movieIds": item_ids, "tags": [tag_id], "applyTags": "remove"},
        )
