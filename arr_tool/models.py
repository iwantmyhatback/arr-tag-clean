"""Provider-agnostic tagged item representation."""

from dataclasses import dataclass


@dataclass
class TaggedItem:
    """A single media item carrying a tag from any *arr provider."""

    provider: str
    item_id: int
    label: str
