"""Check that the database holds exactly what the workbook holds."""

import sqlite3
from contextlib import closing

import pytest
from openpyxl import Workbook, load_workbook

from load import TABLES, load

WORKBOOK = "data/fellowships.xlsx"


def query(database_path, sql):
    with closing(sqlite3.connect(database_path)) as database:
        return database.execute(sql).fetchall()


def small_workbook(path, sheets):
    """Create a workbook with every sheet and only the given rows ({sheet: [{column: value}]})."""
    workbook = Workbook()
    workbook.remove(workbook.active)
    for sheet, (_, columns) in TABLES.items():
        workbook.create_sheet(sheet).append(list(columns))
        for row in sheets.get(sheet, []):
            workbook[sheet].append([row.get(column) for column in columns])
    workbook.save(path)
    return path


def test_every_box_is_loaded(tmp_path):
    database = tmp_path / "test.db"
    load(WORKBOOK, database)
    workbook = load_workbook(WORKBOOK, read_only=True)
    for sheet, (table, columns) in TABLES.items():
        titles, *expected = workbook[sheet].iter_rows(values_only=True)
        assert list(titles) == list(columns)
        expected = [tuple(value or None for value in row) for row in expected]
        assert query(database, f"SELECT {', '.join(columns.values())} FROM {table} ORDER BY rowid") == expected
    workbook.close()


def test_loading_twice_does_not_duplicate(tmp_path):
    database = tmp_path / "test.db"
    assert load(WORKBOOK, database) == load(WORKBOOK, database)
    assert query(database, "SELECT COUNT(*) FROM candidates") == [(1000,)]


def test_empty_answer_is_null(tmp_path):
    excel = small_workbook(tmp_path / "a.xlsx", {"Candidates": [{"Candidate ID": "C0001", "Office Fax": ""}]})
    load(excel, tmp_path / "test.db")
    assert query(tmp_path / "test.db", "SELECT office_fax FROM candidates") == [(None,)]


def test_unread_form_is_kept_in_issues(tmp_path):
    """A form that could not be read has an issue but no candidate."""
    excel = small_workbook(tmp_path / "a.xlsx", {"Issues": [{"Candidate ID": "C0002", "Problem": "Form not read"}]})
    load(excel, tmp_path / "test.db")
    assert query(tmp_path / "test.db", "SELECT candidate_id, problem FROM issues") == [("C0002", "Form not read")]


def test_bad_workbook_keeps_the_previous_database(tmp_path):
    database = tmp_path / "test.db"
    load(small_workbook(tmp_path / "good.xlsx", {"Candidates": [{"Candidate ID": "C0001"}]}), database)

    # A language row whose candidate does not exist
    bad = small_workbook(tmp_path / "bad.xlsx", {"Languages": [{"Candidate ID": "C9999", "Language": "French"}]})
    with pytest.raises(sqlite3.IntegrityError):
        load(bad, database)

    # A missing column
    workbook = load_workbook(tmp_path / "good.xlsx")
    workbook["Education"].delete_cols(2)
    workbook.save(tmp_path / "missing.xlsx")
    with pytest.raises(ValueError, match="Columns not found in Education: Institution"):
        load(tmp_path / "missing.xlsx", database)

    assert query(database, "SELECT candidate_id FROM candidates") == [("C0001",)]
    assert not list(tmp_path.glob("*.tmp"))
