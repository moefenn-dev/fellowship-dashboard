"""Load the Excel workbook created by fellowship-pipeline into a SQLite database.

    python load.py                               # data/fellowships.xlsx -> fellowships.db
    python load.py my_workbook.xlsx my_data.db   # other files

The database is rebuilt each time. If the workbook cannot be loaded, the
previous database is kept.
"""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from openpyxl import load_workbook

SCHEMA = Path(__file__).with_name("schema.sql")
VIEWS = Path(__file__).with_name("views.sql")

# Excel sheet -> (SQL table, {Excel column: SQL column})
TABLES = {
    "Candidates": ("candidates", {
        "Candidate ID": "candidate_id",
        "Family Name": "family_name",
        "First Name": "first_name",
        "Date of Birth": "date_of_birth",
        "Place of Birth": "place_of_birth",
        "Nationality": "nationality",
        "Marital Status": "marital_status",
        "Sex": "sex",
        "Permanent Address": "permanent_address",
        "Permanent Telephone": "permanent_telephone",
        "Present Address": "present_address",
        "Present Telephone": "present_telephone",
        "Mobile Phone": "mobile_phone",
        "Email": "email",
        "Office Telephone": "office_telephone",
        "Office Fax": "office_fax",
        "Emergency Contact": "emergency_contact",
        "Mother Tongue": "mother_tongue",
        "Memberships and Activities": "memberships",
        "Publications": "publications",
        "Preferred Field of Study": "field_of_study",
        "Practical Use of Experience": "practical_use",
        "Preferred Countries": "preferred_countries",
        "Regions Objected To": "regions_objected_to",
        "Earliest Start Date": "earliest_start_date",
        "Unavailable Periods": "unavailable_periods",
        "Previous Fellowships": "previous_fellowships",
        "Date Signed": "date_signed",
        "Source File": "source_file",
    }),
    "Languages": ("languages", {
        "Candidate ID": "candidate_id",
        "Language": "language",
        "Read": "read_level",
        "Write": "write_level",
        "Speak": "speak_level",
        "Understand": "understand_level",
    }),
    "Education": ("education", {
        "Candidate ID": "candidate_id",
        "Institution": "institution",
        "From": "start_month",
        "To": "end_month",
        "Degree": "degree",
        "Main Course of Study": "main_course",
    }),
    "Residence Abroad": ("residence_abroad", {
        "Candidate ID": "candidate_id",
        "Year": "years",
        "Country": "country",
        "Length of Stay": "length_of_stay",
    }),
    "Employment": ("employment", {
        "Candidate ID": "candidate_id",
        "From": "start_month",
        "To": "end_month",
        "Post Title": "post_title",
        "Employer": "employer",
        "Type of Business": "type_of_business",
        "Employer Address": "employer_address",
        "Supervisor": "supervisor",
        "Duty Station": "duty_station",
        "Duties": "duties",
    }),
    "Issues": ("issues", {
        "Candidate ID": "candidate_id",
        "Source File": "source_file",
        "Sheet": "sheet",
        "Excel Row": "excel_row",
        "Column": "column_name",
        "Value": "value",
        "Problem": "problem",
    }),
}


def read_sheet(workbook, name, columns):
    """Return the rows of a sheet, in the order of `columns`. Empty boxes become None (NULL in SQL)."""
    if name not in workbook.sheetnames:
        raise ValueError(f"Sheet not found: {name}")
    rows = workbook[name].iter_rows(values_only=True)
    titles = list(next(rows, []))
    missing = [column for column in columns if column not in titles]
    if missing:
        raise ValueError(f"Columns not found in {name}: {', '.join(missing)}")
    positions = [titles.index(column) for column in columns]
    return [[None if row[i] == "" else row[i] for i in positions]
            for row in rows if any(value not in (None, "") for value in row)]


def load(excel_path, database_path):
    """Create the database from the workbook. Return {table: number of rows}."""
    database_path = Path(database_path)
    temporary = database_path.with_name(database_path.name + ".tmp")
    temporary.unlink(missing_ok=True)
    counts = {}
    try:
        with closing(load_workbook(excel_path, read_only=True)) as workbook, \
                closing(sqlite3.connect(temporary)) as database:
            database.execute("PRAGMA foreign_keys = ON")  # refuse a row without its candidate
            database.executescript(SCHEMA.read_text(encoding="utf-8"))
            for sheet, (table, columns) in TABLES.items():
                rows = read_sheet(workbook, sheet, columns)
                marks = ", ".join("?" for _ in columns)
                database.executemany(
                    f"INSERT INTO {table} ({', '.join(columns.values())}) VALUES ({marks})", rows)
                counts[table] = len(rows)
            database.executescript(VIEWS.read_text(encoding="utf-8"))
            database.commit()
        temporary.replace(database_path)
    finally:
        temporary.unlink(missing_ok=True)
    return counts


if __name__ == "__main__":
    excel = sys.argv[1] if len(sys.argv) > 1 else "data/fellowships.xlsx"
    target = sys.argv[2] if len(sys.argv) > 2 else "fellowships.db"
    for table_name, count in load(excel, target).items():
        print(f"{table_name:18} {count:6} rows")
    print(f"Created {target}")
