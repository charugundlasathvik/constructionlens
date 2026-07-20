"""Batch Processing Utility.

Provides segmenting tools to split large collections into smaller, manageable batches
to optimize throughput and prevent memory or GPU context overflows.
"""

from typing import List, TypeVar, Generator, Generic

T = TypeVar("T")


class BatchProcessor(Generic[T]):
    """Helper class to partition and iterate lists in batches."""

    def __init__(self, items: List[T], batch_size: int):
        """Initializes batch processor.

        Args:
            items: Full list of items to process.
            batch_size: Target size of each batch segment.
        """
        self.items = items
        self.batch_size = max(1, batch_size)

    def process(self) -> Generator[List[T], None, None]:
        """Generator yielding segments of the input list.

        Yields:
            List representing a batch slice.
        """
        for i in range(0, len(self.items), self.batch_size):
            yield self.items[i : i + self.batch_size]

    @property
    def total_batches(self) -> int:
        """Returns the total number of batches to be yielded."""
        if not self.items:
            return 0
        return (len(self.items) + self.batch_size - 1) // self.batch_size
