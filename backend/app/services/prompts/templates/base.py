"""Base Prompt Template interface.

Defines the contract for prompt template engines, separating raw instructions
from core service orchestrators.
"""

from abc import ABC, abstractmethod


class BasePromptTemplate(ABC):
    """Abstract Base Class specifying prompt message rendering layouts."""

    @abstractmethod
    def render_system(self, **kwargs) -> str:
        """Compiles the system instruction message string.

        Args:
            **kwargs: Placeholder format parameters.

        Returns:
            Rendered system instruction string.
        """
        pass

    @abstractmethod
    def render_user(self, **kwargs) -> str:
        """Compiles the user context query message string.

        Args:
            **kwargs: Placeholder format parameters.

        Returns:
            Rendered user query string.
        """
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        """Returns the version code of the template string."""
        pass
