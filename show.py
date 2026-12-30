"""Show the views of the database in the terminal.

    python show.py                          # lists the views
    python show.py candidates_by_country    # shows the first 20 rows of a view
"""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

DATABASE = "fellowships.db"

if __name__ == "__main__":
    if not Path(DATABASE).exists():
        raise SystemExit(f"{DATABASE} not found. Create it first: python load.py")
    with closing(sqlite3.connect(DATABASE)) as database:
        views = [name for (name,) in database.execute("SELECT name FROM sqlite_master WHERE type = 'view' ORDER BY name")]
        if len(sys.argv) < 2:
            print("\n".join(views))
        elif sys.argv[1] not in views:
            raise SystemExit(f"Unknown view: {sys.argv[1]}. Choose from: {', '.join(views)}")
        else:
            result = database.execute(f"SELECT * FROM {sys.argv[1]} LIMIT 20")
            rows = [[column[0] for column in result.description]] + [[str(v) for v in row] for row in result]
            widths = [max(map(len, column)) for column in zip(*rows)]
            for row in rows:
                print("  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())
