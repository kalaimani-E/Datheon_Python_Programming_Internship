"""Core data models for the Library Inventory and Asset Management System.

Stage 2: Defines the abstract base class ``LibraryItem`` using Python's ``abc``
module, private attributes for encapsulation, and ``@property`` / ``@setter``
methods for input validation.
Stage 3: Adds the concrete subclasses ``Book``, ``Magazine``, and
``DigitalMedia`` with inheritance, method overriding, validation, and magic
methods (``__str__``, ``__len__``, ``__repr__``, and ``__eq__``).
"""

from abc import ABC, abstractmethod
import math
import re


class LibraryItem(ABC):
    """Abstract blueprint for every asset managed by the library.

    This class cannot be instantiated directly. Concrete subclasses
    (such as Book, Magazine, and DigitalMedia) must inherit from it and
    implement all abstract methods.
    """

    # Valid IDs start with a letter or digit and may include letters, digits,
    # hyphens, or underscores (for example: "B001", "BK-102", "DM_05").
    _ITEM_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

    def __init__(self, item_id: str, title: str, price: float) -> None:
        """Initialize a library item with validated ID, title, and price.

        Assigning through ``self.<property>`` automatically runs each
        corresponding ``@setter`` validation rule.
        """
        self.__item_id: str = ""
        self.__title: str = ""
        self.__price: float = 0.0
        self.__is_available: bool = True

        self.item_id = item_id
        self.title = title
        self.price = price

    # ------------------------------------------------------------------
    # Properties & Setters (Encapsulation + Validation)
    # ------------------------------------------------------------------

    @property
    def item_id(self) -> str:
        """Return the unique identifier of the library item."""
        return self.__item_id

    @item_id.setter
    def item_id(self, value: str) -> None:
        """Validate and set the item's unique identifier."""
        if not isinstance(value, str):
            raise TypeError("item_id must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("item_id cannot be empty.")
        if not self._ITEM_ID_PATTERN.fullmatch(cleaned):
            raise ValueError(
                "item_id is invalid. Use only letters, digits, '-' or '_', "
                "starting with a letter or digit (e.g., 'B001' or 'LIB-101')."
            )
        self.__item_id = cleaned

    @property
    def title(self) -> str:
        """Return the title of the library item."""
        return self.__title

    @title.setter
    def title(self, value: str) -> None:
        """Validate and set the item's title."""
        if not isinstance(value, str):
            raise TypeError("title must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("title cannot be empty.")
        self.__title = cleaned

    @property
    def price(self) -> float:
        """Return the price/value of the library item."""
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        """Validate and set a non-negative finite numeric price."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("price must be a number (int or float).")
        numeric_value = float(value)
        if not math.isfinite(numeric_value):
            raise ValueError("price must be a finite number.")
        if numeric_value < 0:
            raise ValueError("price cannot be negative.")
        self.__price = numeric_value

    @property
    def is_available(self) -> bool:
        """Return True if the item is currently available for checkout."""
        return self.__is_available

    @is_available.setter
    def is_available(self, value: bool) -> None:
        """Validate and update the availability status of the item."""
        if not isinstance(value, bool):
            raise TypeError("is_available must be a boolean (True or False).")
        self.__is_available = value

    # ------------------------------------------------------------------
    # Abstract Methods (Must be implemented by every child class)
    # ------------------------------------------------------------------

    @abstractmethod
    def calculate_fee(self, days_late: int = 0) -> float:
        """Calculate the borrowing or late fee for this item.

        Args:
            days_late: Number of days overdue (defaults to 0).

        Returns:
            The calculated fee as a non-negative float.
        """

    @abstractmethod
    def display_metadata(self) -> str:
        """Return a formatted summary of the item's metadata."""

    @abstractmethod
    def __len__(self) -> int:
        """Return the natural length of the item (pages or minutes)."""

    # ------------------------------------------------------------------
    # Shared Validation Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_non_empty_str(value: str, field_name: str) -> str:
        """Validate that a value is a non-empty string and strip whitespace."""
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field_name} cannot be empty.")
        return cleaned

    @staticmethod
    def _validate_positive_int(value: int, field_name: str) -> int:
        """Validate that a value is a positive integer (rejecting booleans)."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{field_name} must be an integer.")
        if value <= 0:
            raise ValueError(f"{field_name} must be greater than 0.")
        return value

    @staticmethod
    def _validate_days_late(days_late: int) -> int:
        """Validate that days_late is a non-negative integer."""
        if isinstance(days_late, bool) or not isinstance(days_late, int):
            raise TypeError("days_late must be an integer.")
        if days_late < 0:
            raise ValueError("days_late cannot be negative.")
        return days_late

    # ------------------------------------------------------------------
    # Magic Methods (Shared behavior)
    # ------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        """Two library items are equal if they share the same item_id."""
        if not isinstance(other, LibraryItem):
            return NotImplemented
        return self.item_id == other.item_id

    def __str__(self) -> str:
        """Return a readable one-line summary for end users."""
        status = "Available" if self.is_available else "Checked Out"
        return f"{self.__class__.__name__}: '{self.title}' [{self.item_id}] - {status}"

    def __repr__(self) -> str:
        """Return an unambiguous developer-friendly representation."""
        return (
            f"{self.__class__.__name__}(item_id={self.item_id!r}, "
            f"title={self.title!r}, price={self.price!r})"
        )


# ======================================================================
# Concrete Subclasses (Inheritance + Method Overriding)
# ======================================================================


class Book(LibraryItem):
    """Represents a printed book in the library."""

    LATE_FEE_PER_DAY: float = 0.50

    def __init__(
        self,
        item_id: str,
        title: str,
        price: float,
        author: str,
        pages: int,
    ) -> None:
        super().__init__(item_id, title, price)
        self.__author: str = ""
        self.__pages: int = 0

        self.author = author
        self.pages = pages

    @property
    def author(self) -> str:
        """Return the author's name."""
        return self.__author

    @author.setter
    def author(self, value: str) -> None:
        """Validate and set the book's author."""
        self.__author = self._validate_non_empty_str(value, "author")

    @property
    def pages(self) -> int:
        """Return the number of pages in the book."""
        return self.__pages

    @pages.setter
    def pages(self, value: int) -> None:
        """Validate and set the book's page count."""
        self.__pages = self._validate_positive_int(value, "pages")

    def calculate_fee(self, days_late: int = 0) -> float:
        """Charge $0.50 per late day for books."""
        valid_days = self._validate_days_late(days_late)
        return round(valid_days * self.LATE_FEE_PER_DAY, 2)

    def display_metadata(self) -> str:
        """Return detailed metadata for the book."""
        status = "Available" if self.is_available else "Checked Out"
        return (
            f"[Book] ID: {self.item_id} | Title: {self.title} | "
            f"Author: {self.author} | Pages: {self.pages} | "
            f"Price: ${self.price:.2f} | Status: {status}"
        )

    def __len__(self) -> int:
        """Return the length of the book in pages."""
        return self.pages

    def __str__(self) -> str:
        """Return a friendly summary of the book."""
        status = "Available" if self.is_available else "Checked Out"
        return (
            f"Book: '{self.title}' by {self.author} "
            f"({self.pages} pages) [{self.item_id}] - {status}"
        )

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the book."""
        return (
            f"Book(item_id={self.item_id!r}, title={self.title!r}, "
            f"price={self.price!r}, author={self.author!r}, pages={self.pages!r})"
        )


class Magazine(LibraryItem):
    """Represents a periodical magazine issue in the library."""

    LATE_FEE_PER_DAY: float = 0.25

    def __init__(
        self,
        item_id: str,
        title: str,
        price: float,
        issue_number: int,
        pages: int,
    ) -> None:
        super().__init__(item_id, title, price)
        self.__issue_number: int = 0
        self.__pages: int = 0

        self.issue_number = issue_number
        self.pages = pages

    @property
    def issue_number(self) -> int:
        """Return the magazine issue number."""
        return self.__issue_number

    @issue_number.setter
    def issue_number(self, value: int) -> None:
        """Validate and set the magazine issue number."""
        self.__issue_number = self._validate_positive_int(value, "issue_number")

    @property
    def pages(self) -> int:
        """Return the number of pages in the magazine."""
        return self.__pages

    @pages.setter
    def pages(self, value: int) -> None:
        """Validate and set the magazine page count."""
        self.__pages = self._validate_positive_int(value, "pages")

    def calculate_fee(self, days_late: int = 0) -> float:
        """Charge $0.25 per late day for magazines."""
        valid_days = self._validate_days_late(days_late)
        return round(valid_days * self.LATE_FEE_PER_DAY, 2)

    def display_metadata(self) -> str:
        """Return detailed metadata for the magazine."""
        status = "Available" if self.is_available else "Checked Out"
        return (
            f"[Magazine] ID: {self.item_id} | Title: {self.title} | "
            f"Issue: #{self.issue_number} | Pages: {self.pages} | "
            f"Price: ${self.price:.2f} | Status: {status}"
        )

    def __len__(self) -> int:
        """Return the length of the magazine in pages."""
        return self.pages

    def __str__(self) -> str:
        """Return a friendly summary of the magazine."""
        status = "Available" if self.is_available else "Checked Out"
        return (
            f"Magazine: '{self.title}' Issue #{self.issue_number} "
            f"({self.pages} pages) [{self.item_id}] - {status}"
        )

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the magazine."""
        return (
            f"Magazine(item_id={self.item_id!r}, title={self.title!r}, "
            f"price={self.price!r}, issue_number={self.issue_number!r}, "
            f"pages={self.pages!r})"
        )


class DigitalMedia(LibraryItem):
    """Represents digital library assets such as audiobooks, videos, or eBooks."""

    LATE_FEE_PER_DAY: float = 1.00
    SUPPORTED_FORMATS: frozenset[str] = frozenset(
        {"PDF", "EPUB", "MP3", "MP4", "WAV", "M4B"}
    )

    def __init__(
        self,
        item_id: str,
        title: str,
        price: float,
        media_format: str,
        duration_minutes: int,
    ) -> None:
        super().__init__(item_id, title, price)
        self.__media_format: str = ""
        self.__duration_minutes: int = 0

        self.media_format = media_format
        self.duration_minutes = duration_minutes

    @property
    def media_format(self) -> str:
        """Return the uppercase file format of the digital media."""
        return self.__media_format

    @media_format.setter
    def media_format(self, value: str) -> None:
        """Validate and normalize the digital media format."""
        cleaned = self._validate_non_empty_str(value, "media_format").upper()
        if cleaned not in self.SUPPORTED_FORMATS:
            allowed = ", ".join(sorted(self.SUPPORTED_FORMATS))
            raise ValueError(
                f"Unsupported media_format '{cleaned}'. Choose one of: {allowed}."
            )
        self.__media_format = cleaned

    @property
    def duration_minutes(self) -> int:
        """Return the duration (or estimated read time) in minutes."""
        return self.__duration_minutes

    @duration_minutes.setter
    def duration_minutes(self, value: int) -> None:
        """Validate and set the duration in minutes."""
        self.__duration_minutes = self._validate_positive_int(
            value, "duration_minutes"
        )

    def calculate_fee(self, days_late: int = 0) -> float:
        """Charge $1.00 per late day for digital media."""
        valid_days = self._validate_days_late(days_late)
        return round(valid_days * self.LATE_FEE_PER_DAY, 2)

    def display_metadata(self) -> str:
        """Return detailed metadata for the digital media item."""
        status = "Available" if self.is_available else "Checked Out"
        return (
            f"[DigitalMedia] ID: {self.item_id} | Title: {self.title} | "
            f"Format: {self.media_format} | Duration: {self.duration_minutes} min | "
            f"Price: ${self.price:.2f} | Status: {status}"
        )

    def __len__(self) -> int:
        """Return the duration of the digital media in minutes."""
        return self.duration_minutes

    def __str__(self) -> str:
        """Return a friendly summary of the digital media item."""
        status = "Available" if self.is_available else "Checked Out"
        return (
            f"DigitalMedia: '{self.title}' [{self.media_format}, "
            f"{self.duration_minutes} min] [{self.item_id}] - {status}"
        )

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the digital media item."""
        return (
            f"DigitalMedia(item_id={self.item_id!r}, title={self.title!r}, "
            f"price={self.price!r}, media_format={self.media_format!r}, "
            f"duration_minutes={self.duration_minutes!r})"
        )

