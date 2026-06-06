"""Abstract base class for *arr providers."""

from abc import ABC, abstractmethod

from arr_tool.models import TaggedItem


class ArrProvider(ABC):
    """Interface every *arr provider must implement."""

    name: str

    @abstractmethod
    def test_connection(self) -> None:
        """Verify connectivity; raises on failure."""

    @abstractmethod
    def get_tag_id(self, tag_name: str) -> int | None:
        """Return the ID of the tag matching tag_name (case-insensitive), or None."""

    @abstractmethod
    def get_tagged(self, tag_id: int) -> list[TaggedItem]:
        """Return items that carry the given tag."""

    @abstractmethod
    def remove_tag(self, item_ids: list[int], tag_id: int) -> None:
        """Remove tag_id from all item_ids via the bulk editor."""
