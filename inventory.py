"""Inventory management and reporting module for the Library Inventory System.

Stage 4: Defines ``InventoryManager``, which composes ``LibraryItem`` objects
(``Book``, ``Magazine``, ``DigitalMedia``) to handle adding, removing,
searching, checkout/return date tracking, polymorphic late-fee calculation,
audit logging, and formatted tabular reports.
"""

from datetime import date, datetime, timedelta

from models import LibraryItem


class InventoryManager:
    """Manages a collection of library assets, active loans, and audit logs."""

    def __init__(self) -> None:
        """Initialize empty private storage for items, loans, and audit logs."""
        self.__items: dict[str, LibraryItem] = {}
        self.__active_loans: dict[str, dict[str, object]] = {}
        self.__audit_log: list[dict[str, str]] = []

    # ------------------------------------------------------------------
    # Read-only Encapsulated Views
    # ------------------------------------------------------------------

    @property
    def audit_log(self) -> list[dict[str, str]]:
        """Return a shallow copy of audit records to protect internal state."""
        return [entry.copy() for entry in self.__audit_log]

    @property
    def active_loans(self) -> dict[str, dict[str, object]]:
        """Return a copy of active loan records."""
        return {item_id: info.copy() for item_id, info in self.__active_loans.items()}

    def __len__(self) -> int:
        """Return the total number of items stored in inventory."""
        return len(self.__items)

    # ------------------------------------------------------------------
    # Private Helpers
    # ------------------------------------------------------------------

    def _record_audit(
        self,
        action: str,
        item_id: str,
        title: str,
        details: str,
    ) -> None:
        """Append a timestamped event to the internal audit log."""
        self.__audit_log.append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "item_id": item_id,
                "title": title,
                "details": details,
            }
        )

    @staticmethod
    def _normalize_id(item_id: str) -> str:
        """Validate and strip an item ID string."""
        if not isinstance(item_id, str):
            raise TypeError("item_id must be a string.")
        cleaned = item_id.strip()
        if not cleaned:
            raise ValueError("item_id cannot be empty.")
        return cleaned

    @staticmethod
    def _normalize_date(value: date | None, field_name: str) -> date:
        """Return today's date if None, or validate that value is a date."""
        if value is None:
            return date.today()
        if isinstance(value, datetime):
            return value.date()
        if not isinstance(value, date):
            raise TypeError(f"{field_name} must be a datetime.date object or None.")
        return value

    def _get_existing_item(self, item_id: str) -> LibraryItem:
        """Return an item by ID or raise KeyError if it does not exist."""
        cleaned_id = self._normalize_id(item_id)
        item = self.__items.get(cleaned_id)
        if item is None:
            raise KeyError(f"Item with ID '{cleaned_id}' was not found in inventory.")
        return item

    @staticmethod
    def _truncate(text: str, width: int) -> str:
        """Shorten long text neatly for fixed-width report tables."""
        if len(text) <= width:
            return text
        if width <= 3:
            return text[:width]
        return text[: width - 3] + "..."

    # ------------------------------------------------------------------
    # Core Inventory Operations
    # ------------------------------------------------------------------

    def add_item(self, item: LibraryItem) -> None:
        """Add a LibraryItem subclass instance to the inventory.

        Raises:
            TypeError: If ``item`` is not a ``LibraryItem``.
            ValueError: If an item with the same ``item_id`` already exists.
        """
        if not isinstance(item, LibraryItem):
            raise TypeError("Only LibraryItem instances can be added to inventory.")
        if item.item_id in self.__items:
            raise ValueError(
                f"Duplicate item ID '{item.item_id}'. An item with this ID already exists."
            )

        self.__items[item.item_id] = item
        self._record_audit(
            action="ADD",
            item_id=item.item_id,
            title=item.title,
            details=f"Added {item.__class__.__name__} (${item.price:.2f}, len={len(item)})",
        )

    def remove_item(self, item_id: str) -> LibraryItem:
        """Remove and return an available item from the inventory.

        Raises:
            KeyError: If the item ID does not exist.
            ValueError: If the item is currently checked out.
        """
        item = self._get_existing_item(item_id)
        if not item.is_available:
            raise ValueError(
                f"Cannot remove '{item.title}' ({item.item_id}) because it is currently checked out."
            )

        del self.__items[item.item_id]
        self._record_audit(
            action="REMOVE",
            item_id=item.item_id,
            title=item.title,
            details=f"Removed {item.__class__.__name__} from inventory",
        )
        return item

    def list_items(self) -> list[LibraryItem]:
        """Return a list of all items currently in inventory."""
        return list(self.__items.values())

    def search_by_id(self, item_id: str) -> LibraryItem | None:
        """Find and return an item by exact ID, or None if not found."""
        cleaned_id = self._normalize_id(item_id)
        return self.__items.get(cleaned_id)

    def search_by_title(self, query: str) -> list[LibraryItem]:
        """Search items whose title contains ``query`` (case-insensitive)."""
        if not isinstance(query, str):
            raise TypeError("Search query must be a string.")
        cleaned = query.strip().lower()
        if not cleaned:
            raise ValueError("Search query cannot be empty.")
        return [
            item
            for item in self.__items.values()
            if cleaned in item.title.lower()
        ]

    # ------------------------------------------------------------------
    # Checkout & Return Operations (Date Tracking + Late Fees)
    # ------------------------------------------------------------------

    def checkout_item(
        self,
        item_id: str,
        borrower: str,
        loan_days: int = 14,
        checkout_date: date | None = None,
    ) -> dict[str, object]:
        """Check out an available library item and record its loan dates.

        Raises:
            KeyError: If the item does not exist.
            TypeError: If ``borrower``, ``loan_days``, or ``checkout_date`` has an invalid type.
            ValueError: If the item is unavailable, borrower is empty, or loan_days <= 0.
        """
        item = self._get_existing_item(item_id)

        if not isinstance(borrower, str):
            raise TypeError("borrower must be a string.")
        cleaned_borrower = borrower.strip()
        if not cleaned_borrower:
            raise ValueError("borrower name cannot be empty.")

        if isinstance(loan_days, bool) or not isinstance(loan_days, int):
            raise TypeError("loan_days must be an integer.")
        if loan_days <= 0:
            raise ValueError("loan_days must be greater than 0.")

        if not item.is_available:
            loan = self.__active_loans.get(item.item_id, {})
            due_str = loan["due_date"].isoformat() if "due_date" in loan else "unknown"
            raise ValueError(
                f"Item '{item.title}' ({item.item_id}) is already checked out "
                f"(due {due_str})."
            )

        start_date = self._normalize_date(checkout_date, "checkout_date")
        due_date = start_date + timedelta(days=loan_days)

        item.is_available = False
        loan_record: dict[str, object] = {
            "borrower": cleaned_borrower,
            "checkout_date": start_date,
            "due_date": due_date,
        }
        self.__active_loans[item.item_id] = loan_record

        self._record_audit(
            action="CHECKOUT",
            item_id=item.item_id,
            title=item.title,
            details=(
                f"Borrower: {cleaned_borrower} | "
                f"Out: {start_date.isoformat()} | Due: {due_date.isoformat()}"
            ),
        )
        return {
            "item": item,
            "borrower": cleaned_borrower,
            "checkout_date": start_date,
            "due_date": due_date,
        }

    def return_item(
        self,
        item_id: str,
        return_date: date | None = None,
    ) -> dict[str, object]:
        """Return a checked-out item and compute any late fee polymorphically.

        Calls ``item.calculate_fee(days_late)`` so Book, Magazine, and
        DigitalMedia each apply their own pricing rule automatically.

        Raises:
            KeyError: If the item does not exist.
            ValueError: If the item is not checked out or return_date precedes checkout_date.
        """
        item = self._get_existing_item(item_id)

        if item.is_available or item.item_id not in self.__active_loans:
            raise ValueError(
                f"Item '{item.title}' ({item.item_id}) is not currently checked out."
            )

        actual_return = self._normalize_date(return_date, "return_date")
        loan = self.__active_loans[item.item_id]
        checkout_date = loan["checkout_date"]
        due_date = loan["due_date"]
        borrower = str(loan["borrower"])

        assert isinstance(checkout_date, date)
        assert isinstance(due_date, date)

        if actual_return < checkout_date:
            raise ValueError(
                f"return_date ({actual_return.isoformat()}) cannot be earlier "
                f"than checkout_date ({checkout_date.isoformat()})."
            )

        days_late = max(0, (actual_return - due_date).days)
        # Polymorphism: the correct subclass fee formula runs automatically!
        late_fee = item.calculate_fee(days_late)

        del self.__active_loans[item.item_id]
        item.is_available = True

        self._record_audit(
            action="RETURN",
            item_id=item.item_id,
            title=item.title,
            details=(
                f"Borrower: {borrower} | Returned: {actual_return.isoformat()} | "
                f"Late: {days_late}d | Fee: ${late_fee:.2f}"
            ),
        )
        return {
            "item": item,
            "borrower": borrower,
            "checkout_date": checkout_date,
            "due_date": due_date,
            "return_date": actual_return,
            "days_late": days_late,
            "late_fee": late_fee,
        }

    # ------------------------------------------------------------------
    # Tabular Reporting
    # ------------------------------------------------------------------

    def generate_inventory_report(self) -> str:
        """Build a formatted tabular inventory report for all items."""
        header_cols = (
            f"{'ID':<8} | {'Type':<12} | {'Title':<24} | "
            f"{'Len':>5} | {'Price':>8} | {'Status':<11} | {'Borrower / Due':<22}"
        )
        divider = "-" * len(header_cols)
        lines = [
            "LIBRARY INVENTORY REPORT",
            divider,
            header_cols,
            divider,
        ]

        if not self.__items:
            lines.append("Inventory is currently empty.")
            lines.append(divider)
            return "\n".join(lines)

        available_count = 0
        total_value = 0.0

        for item in self.__items.values():
            if item.is_available:
                available_count += 1
                status = "Available"
                loan_info = "-"
            else:
                status = "Checked Out"
                loan = self.__active_loans.get(item.item_id)
                if loan is not None:
                    due_date = loan["due_date"]
                    borrower = self._truncate(str(loan["borrower"]), 10)
                    due_str = due_date.isoformat() if isinstance(due_date, date) else "?"
                    loan_info = f"{borrower} ({due_str})"
                else:
                    loan_info = "Unknown"

            total_value += item.price
            lines.append(
                f"{self._truncate(item.item_id, 8):<8} | "
                f"{self._truncate(item.__class__.__name__, 12):<12} | "
                f"{self._truncate(item.title, 24):<24} | "
                f"{len(item):>5} | "
                f"${item.price:>7.2f} | "
                f"{status:<11} | "
                f"{self._truncate(loan_info, 22):<22}"
            )

        checked_out_count = len(self.__items) - available_count
        lines.append(divider)
        lines.append(
            f"Summary -> Total: {len(self.__items)} | Available: {available_count} | "
            f"Checked Out: {checked_out_count} | Total Value: ${total_value:.2f}"
        )
        lines.append("Note: 'Len' shows pages for Book/Magazine and minutes for DigitalMedia.")
        return "\n".join(lines)

    def generate_audit_report(self) -> str:
        """Build a formatted tabular audit log of all inventory operations."""
        details_width = max(
            (len(entry["details"]) for entry in self.__audit_log),
            default=40,
        )
        details_width = max(details_width, len("Details"))
        header_cols = (
            f"{'Timestamp':<19} | {'Action':<8} | {'ID':<8} | "
            f"{'Title':<20} | {'Details':<{details_width}}"
        )
        divider = "-" * len(header_cols)
        lines = [
            "LIBRARY AUDIT LOG REPORT",
            divider,
            header_cols,
            divider,
        ]

        if not self.__audit_log:
            lines.append("No operations recorded yet.")
            lines.append(divider)
            return "\n".join(lines)

        for entry in self.__audit_log:
            lines.append(
                f"{entry['timestamp']:<19} | "
                f"{entry['action']:<8} | "
                f"{self._truncate(entry['item_id'], 8):<8} | "
                f"{self._truncate(entry['title'], 20):<20} | "
                f"{entry['details']:<{details_width}}"
            )

        lines.append(divider)
        lines.append(f"Total Audit Entries: {len(self.__audit_log)}")
        return "\n".join(lines)
