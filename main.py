"""Interactive terminal application for the Library Inventory System.

Stage 5: Provides a beginner-friendly command-line interface (``LibraryCLI``)
powered by ``InventoryManager`` from ``inventory.py`` and the item classes from
``models.py``.
"""

from collections.abc import Callable
from datetime import date, timedelta

from inventory import InventoryManager
from models import Book, DigitalMedia, Magazine


class LibraryCLI:
    """Menu-driven terminal interface for managing library inventory."""

    def __init__(self, manager: InventoryManager | None = None) -> None:
        """Initialize the CLI with an InventoryManager and action dispatch map."""
        self.__manager = manager if manager is not None else InventoryManager()
        self.__running = False
        self.__actions: dict[str, Callable[[], None]] = {
            "1": self._handle_add_book,
            "2": self._handle_add_magazine,
            "3": self._handle_add_digital_media,
            "4": self._handle_display_all,
            "5": self._handle_search,
            "6": self._handle_checkout,
            "7": self._handle_return,
            "8": self._handle_remove,
            "9": self._handle_inventory_report,
            "10": self._handle_audit_report,
            "0": self._handle_exit,
        }

    # ------------------------------------------------------------------
    # Public Entry Point
    # ------------------------------------------------------------------

    def load_sample_data(self) -> None:
        """Populate the inventory with sample books, magazines, and media."""
        sample_items = [
            Book("B001", "Python Crash Course", 34.50, "Eric Matthes", 544),
            Book("B002", "Dune", 19.99, "Frank Herbert", 412),
            Magazine("M001", "National Geographic", 8.50, 204, 96),
            Magazine("M002", "Scientific American", 9.99, 312, 84),
            DigitalMedia("DM001", "Clean Code Audiobook", 24.00, "MP3", 960),
            DigitalMedia("DM002", "SQL Pocket Guide", 12.00, "PDF", 180),
        ]
        for item in sample_items:
            self.__manager.add_item(item)

        # Pre-checkout one magazine 10 days ago (7-day loan) so the user can
        # immediately see both Available/Checked Out statuses and test late fees.
        self.__manager.checkout_item(
            "M001",
            borrower="Alice",
            loan_days=7,
            checkout_date=date.today() - timedelta(days=10),
        )

    def run(self) -> None:
        """Display the welcome screen and loop through the main menu."""
        self.__running = True
        self._show_welcome()

        try:
            while self.__running:
                self._show_menu()
                choice = input("Enter your choice (0-10): ").strip()
                action = self.__actions.get(choice)
                if action is None:
                    print("\n[Error] Invalid menu choice. Please enter a number from 0 to 10.")
                    continue

                print()
                try:
                    action()
                except KeyError as exc:
                    message = exc.args[0] if exc.args else str(exc)
                    print(f"[Error] {message}")
                except (ValueError, TypeError) as exc:
                    print(f"[Error] {exc}")
                except Exception as exc:  # Safety net so the CLI never crashes
                    print(f"[Unexpected Error] {exc}")
        except (KeyboardInterrupt, EOFError):
            print("\n\nSession interrupted. Exiting Library Inventory System safely.")

    # ------------------------------------------------------------------
    # Display Helpers
    # ------------------------------------------------------------------

    def _show_welcome(self) -> None:
        """Print the welcome banner."""
        border = "=" * 62
        print(border)
        print("   WELCOME TO THE LIBRARY INVENTORY & ASSET MANAGEMENT SYSTEM")
        print(border)
        print(f"Loaded {len(self.__manager)} sample library items to help you explore.")
        print("Tip: Try option 9 to view the report or option 7 to return M001.")

    @staticmethod
    def _show_menu() -> None:
        """Print the main menu options."""
        print("\n" + "-" * 42)
        print("MAIN MENU")
        print("-" * 42)
        print(" 1. Add a new Book")
        print(" 2. Add a new Magazine")
        print(" 3. Add new DigitalMedia")
        print(" 4. Display all inventory items")
        print(" 5. Search items (by ID or title)")
        print(" 6. Checkout an item")
        print(" 7. Return an item")
        print(" 8. Remove an item")
        print(" 9. Display inventory report")
        print("10. Display audit report")
        print(" 0. Exit")
        print("-" * 42)

    # ------------------------------------------------------------------
    # Reusable Input Helpers (Avoid Duplication + Validate Early)
    # ------------------------------------------------------------------

    @staticmethod
    def _prompt_non_empty(prompt: str) -> str:
        """Prompt until the user enters a non-empty string."""
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("[Input Error] This field cannot be empty. Please try again.")

    @staticmethod
    def _prompt_positive_int(prompt: str, default: int | None = None) -> int:
        """Prompt until the user enters an integer greater than 0."""
        while True:
            raw = input(prompt).strip()
            if not raw and default is not None:
                return default
            try:
                value = int(raw)
                if value <= 0:
                    print("[Input Error] Please enter a whole number greater than 0.")
                    continue
                return value
            except ValueError:
                print("[Input Error] Invalid integer. Please enter a whole number.")

    @staticmethod
    def _prompt_non_negative_float(prompt: str) -> float:
        """Prompt until the user enters a non-negative number."""
        while True:
            raw = input(prompt).strip()
            try:
                value = float(raw)
                if value < 0 or value != value or value == float("inf"):
                    print("[Input Error] Price must be a valid number >= 0.")
                    continue
                return value
            except ValueError:
                print("[Input Error] Invalid number. Example: 19.99")

    @staticmethod
    def _prompt_optional_date(prompt: str) -> date | None:
        """Prompt for a YYYY-MM-DD date, or return None if left blank."""
        while True:
            raw = input(prompt).strip()
            if not raw:
                return None
            try:
                return date.fromisoformat(raw)
            except ValueError:
                print("[Input Error] Invalid date format. Use YYYY-MM-DD (e.g., 2027-01-15).")

    def _prompt_common_fields(self) -> tuple[str, str, float]:
        """Collect fields shared by every LibraryItem subclass."""
        item_id = self._prompt_non_empty("Item ID (e.g., B003, M003, DM003): ")
        title = self._prompt_non_empty("Title: ")
        price = self._prompt_non_negative_float("Price ($): ")
        return item_id, title, price

    # ------------------------------------------------------------------
    # Menu Action Handlers
    # ------------------------------------------------------------------

    def _handle_add_book(self) -> None:
        """Prompt for details and add a new Book to inventory."""
        print("--- Add a New Book ---")
        item_id, title, price = self._prompt_common_fields()
        author = self._prompt_non_empty("Author: ")
        pages = self._prompt_positive_int("Number of pages: ")

        book = Book(item_id, title, price, author, pages)
        self.__manager.add_item(book)
        print(f"[Success] Added: {book}")

    def _handle_add_magazine(self) -> None:
        """Prompt for details and add a new Magazine to inventory."""
        print("--- Add a New Magazine ---")
        item_id, title, price = self._prompt_common_fields()
        issue_number = self._prompt_positive_int("Issue number: ")
        pages = self._prompt_positive_int("Number of pages: ")

        magazine = Magazine(item_id, title, price, issue_number, pages)
        self.__manager.add_item(magazine)
        print(f"[Success] Added: {magazine}")

    def _handle_add_digital_media(self) -> None:
        """Prompt for details and add new DigitalMedia to inventory."""
        print("--- Add New DigitalMedia ---")
        allowed = ", ".join(sorted(DigitalMedia.SUPPORTED_FORMATS))
        item_id, title, price = self._prompt_common_fields()
        media_format = self._prompt_non_empty(f"Format ({allowed}): ")
        duration = self._prompt_positive_int("Duration (minutes): ")

        media = DigitalMedia(item_id, title, price, media_format, duration)
        self.__manager.add_item(media)
        print(f"[Success] Added: {media}")

    def _handle_display_all(self) -> None:
        """Display detailed metadata for all items in inventory."""
        print("--- All Library Inventory Items ---")
        items = self.__manager.list_items()
        if not items:
            print("Inventory is currently empty.")
            return
        for index, item in enumerate(items, start=1):
            print(f"{index}. {item.display_metadata()}")
        print(f"\nTotal items: {len(items)}")

    def _handle_search(self) -> None:
        """Search inventory by exact ID or partial title match."""
        print("--- Search Items ---")
        print("1. Search by ID")
        print("2. Search by Title")
        mode = input("Choose search option (1 or 2): ").strip()

        if mode == "1":
            item_id = self._prompt_non_empty("Enter Item ID: ")
            item = self.__manager.search_by_id(item_id)
            if item is None:
                print(f"[Not Found] No item found with ID '{item_id}'.")
            else:
                print(f"[Found] {item.display_metadata()}")
                print(f"        Summary: {item}")
        elif mode == "2":
            query = self._prompt_non_empty("Enter title keyword: ")
            matches = self.__manager.search_by_title(query)
            if not matches:
                print(f"[Not Found] No items matched '{query}'.")
            else:
                print(f"[Found {len(matches)} item(s)]")
                for item in matches:
                    print(f" - {item.display_metadata()}")
        else:
            print("[Error] Invalid search option. Please enter 1 or 2.")

    def _handle_checkout(self) -> None:
        """Check out an available item to a borrower."""
        print("--- Checkout an Item ---")
        item_id = self._prompt_non_empty("Item ID to checkout: ")
        existing = self.__manager.search_by_id(item_id)
        if existing is None:
            print(f"[Error] Item with ID '{item_id}' was not found in inventory.")
            return
        if not existing.is_available:
            print(f"[Error] Item '{existing.title}' ({existing.item_id}) is already checked out.")
            return

        borrower = self._prompt_non_empty("Borrower name: ")
        loan_days = self._prompt_positive_int(
            "Loan duration in days [press Enter for 14]: ",
            default=14,
        )
        checkout_date = self._prompt_optional_date(
            "Checkout date YYYY-MM-DD [press Enter for today]: "
        )

        receipt = self.__manager.checkout_item(
            item_id=item_id,
            borrower=borrower,
            loan_days=loan_days,
            checkout_date=checkout_date,
        )
        print("[Success] Item checked out!")
        print(f"  Item     : {receipt['item']}")
        print(f"  Borrower : {receipt['borrower']}")
        print(f"  Out Date : {receipt['checkout_date'].isoformat()}")
        print(f"  Due Date : {receipt['due_date'].isoformat()}")

    def _handle_return(self) -> None:
        """Return a checked-out item and display any late fee."""
        print("--- Return an Item ---")
        item_id = self._prompt_non_empty("Item ID to return: ")
        return_date = self._prompt_optional_date(
            "Return date YYYY-MM-DD [press Enter for today]: "
        )

        receipt = self.__manager.return_item(
            item_id=item_id,
            return_date=return_date,
        )
        print("[Success] Item returned!")
        print(f"  Item        : {receipt['item']}")
        print(f"  Borrower    : {receipt['borrower']}")
        print(f"  Due Date    : {receipt['due_date'].isoformat()}")
        print(f"  Return Date : {receipt['return_date'].isoformat()}")
        print(f"  Days Late   : {receipt['days_late']}")
        print(f"  Late Fee    : ${receipt['late_fee']:.2f}")

    def _handle_remove(self) -> None:
        """Remove an available item from the inventory."""
        print("--- Remove an Item ---")
        item_id = self._prompt_non_empty("Item ID to remove: ")
        removed = self.__manager.remove_item(item_id)
        print(f"[Success] Removed: {removed.display_metadata()}")

    def _handle_inventory_report(self) -> None:
        """Print the tabular inventory report."""
        print(self.__manager.generate_inventory_report())

    def _handle_audit_report(self) -> None:
        """Print the tabular audit log report."""
        print(self.__manager.generate_audit_report())

    def _handle_exit(self) -> None:
        """Exit the application loop safely."""
        print("Thank you for using the Library Inventory System. Goodbye!")
        self.__running = False


def main() -> None:
    """Create the CLI app, load sample data, and start the menu loop."""
    app = LibraryCLI()
    app.load_sample_data()
    app.run()


if __name__ == "__main__":
    main()
