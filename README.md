# Parts List Manager

A small local desktop app to manage multiple lists of part numbers and quantities with:

- Tabbed lists with titles
- Open/Closed statuses per list
- Duplicate warnings within the same list (with choice to replace or increment)
- Duplicate warnings across lists (with option to remove from other lists)
- Special Considerations: per-part notes that pop up when the part is added
- Local JSON persistence (`lists_data.json`)

## Requirements

- Python 3.8+
- Tkinter installed for your Python (often included by default)
  - Windows: usually included
  - macOS: included with system Python; for Homebrew Python, run `brew install python-tk@3.12` (adjust version as needed)
  - Linux (Debian/Ubuntu): `sudo apt-get update && sudo apt-get install -y python3-tk`

## Run

```bash
python3 app.py
```

A window titled "Parts List Manager" will open.

## Usage

- File → New List: create a new tabbed list and set its title.
- Enter part number and quantity, then press Enter or click Add Item.
- If the part already exists in the same list, choose Replace quantity or Increment quantity.
- If the part exists in other lists, you can choose lists to remove it from; leave all unchecked to keep it there.
- Tools → Special Considerations: manage notes for specific part numbers. When such a part is added, a small popup appears.
- Use the Status toggle (Mark Closed/Reopen) to lock/unlock adding items to the list.

## Data Storage

- Data is stored in `lists_data.json` next to `app.py`.
- A `.bak` backup may be created if a corrupted file is detected.

## Notes

- Part numbers are normalized to uppercase and trimmed for comparison.
- Quantities must be non-negative integers.