# Library Inventory and Asset Management System

A beginner-friendly **Object-Oriented Programming (OOP)** project in Python 3 that manages books, magazines, and digital media, tracks checkouts and returns, computes polymorphic late fees, and prints tabular inventory and audit reports.

## Project Structure

```text
Library_Inventory_System/
├── models.py      # Abstract base class LibraryItem + Book, Magazine, DigitalMedia
├── inventory.py   # InventoryManager (CRUD, loans, late fees, audit log, reports)
├── main.py        # Interactive terminal application (LibraryCLI)
└── README.md      # Project documentation and usage guide
```

## OOP Concepts Demonstrated

- **Abstraction (`abc` module):** `LibraryItem(ABC)` defines abstract methods `calculate_fee()`, `display_metadata()`, and `__len__()`.
- **Inheritance:** `Book`, `Magazine`, and `DigitalMedia` inherit common attributes and validation from `LibraryItem`.
- **Method Overriding & Polymorphism:**
  - `Book` late fee: `$0.50/day` (`len()` returns pages)
  - `Magazine` late fee: `$0.25/day` (`len()` returns pages)
  - `DigitalMedia` late fee: `$1.00/day` (`len()` returns duration in minutes)
- **Encapsulation & Validation:** Private attributes (`__item_id`, `__title`, `__price`, etc.) guarded by `@property` and `@setter`.
- **Magic Methods:** `__str__()`, `__len__()`, `__repr__()`, and `__eq__()` (compares items by `item_id`).
- **Composition:** `InventoryManager` manages a collection of `LibraryItem` objects, and `LibraryCLI` drives `InventoryManager`.

## Requirements

- Python **3.10+** (built with standard library only — no third-party packages needed).

## How to Run

Open a terminal inside the `Library_Inventory_System` folder and run:

```powershell
python main.py
```

> **Windows tip:** If plain `python` opens a Microsoft Store alias or fails to run, use the full path or the Python launcher:
>
> ```powershell
> py main.py
> ```
>
> or:
>
> ```powershell
> & "C:\Users\Asus\AppData\Local\Python\bin\python.exe" main.py
> ```

## Menu Options

When the application starts, it loads **6 sample items** (2 Books, 2 Magazines, and 2 DigitalMedia). Magazine `M001` is pre-checked out to `Alice` with a 10-day-old checkout date (7-day loan) so you can immediately see an overdue return and late-fee calculation.

1. Add a new Book
2. Add a new Magazine
3. Add new DigitalMedia *(supported formats: `EPUB`, `M4B`, `MP3`, `MP4`, `PDF`, `WAV`)*
4. Display all inventory items
5. Search items (by exact ID or partial title)
6. Checkout an item (custom loan duration and optional date)
7. Return an item (calculates late fees automatically)
8. Remove an available item
9. Display tabular inventory report
10. Display tabular audit report
0. Exit safely

## Syntax Check & Verification

To verify that all Python files compile cleanly without syntax errors:

```powershell
& "C:\Users\Asus\AppData\Local\Python\bin\python.exe" -m py_compile models.py inventory.py main.py
```

*(You can replace the full Python path with `py` or `python` if configured on your system.)*

All core features were verified with **80 automated checks** covering abstract base class rules, inheritance, method overriding, encapsulation, property validation, all four magic methods, inventory CRUD, checkout/return date tracking, polymorphic late fees, audit logging, and tabular reports, plus a full end-to-end interactive CLI test of options `0`–`10` and `EOF`/invalid-input handling.

## Known Limitations

- **In-memory storage only:** Items, active loans, and audit logs reset each time you close the program (no JSON/CSV/SQLite persistence yet).
- **One copy per ID:** Each `item_id` represents a single copy; multiple physical copies require unique IDs (e.g., `B001`, `B002`).
- **Simple borrower tracking:** Borrower names are plain text strings without a separate `Member` class, reservations, or login system.
- **Fixed late-fee rates:** Daily rates (`$0.50` Book, `$0.25` Magazine, `$1.00` DigitalMedia) are defined as class constants in `models.py`.
- **No automated test file in repo:** Checks were executed directly against the modules during Stage 6 rather than saved as a `pytest`/`unittest` suite.
- **Currency formatting:** Prices and fees use standard `$` formatting.

