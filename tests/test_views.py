"""Check the figures of the views against a separate calculation made in Python."""

from collections import Counter, defaultdict
from datetime import date

import pytest
from openpyxl import load_workbook

from load import load
from test_load import WORKBOOK, query, small_workbook


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    path = tmp_path_factory.mktemp("views") / "test.db"
    load(WORKBOOK, path)
    return path


@pytest.fixture(scope="module")
def sheets():
    workbook = load_workbook(WORKBOOK, read_only=True)
    result = {}
    for sheet in workbook:
        titles, *rows = sheet.iter_rows(values_only=True)
        result[sheet.title] = [dict(zip(titles, row)) for row in rows]
    workbook.close()
    return result


def test_country_and_field(database, sheets):
    candidates = sheets["Candidates"]
    countries = Counter(row["Place of Birth"].split(", ")[-1] for row in candidates)
    fields = Counter(row["Preferred Field of Study"] for row in candidates)
    assert dict(query(database, "SELECT * FROM candidates_by_country")) == countries
    assert dict(query(database, "SELECT * FROM candidates_by_field")) == fields


def test_degree(database, sheets):
    order = ["Bachelor", "Master", "Doctorate"]
    best = {}
    for row in sheets["Education"]:
        level = order.index(row["Degree"].split()[0].replace("Doctor", "Doctorate"))
        best[row["Candidate ID"]] = max(level, best.get(row["Candidate ID"], 0))
    assert dict(query(database, "SELECT * FROM candidates_by_degree")) == Counter(order[i] for i in best.values())


def test_language(database, sheets):
    speakers, excellent = defaultdict(set), defaultdict(set)
    for row in sheets["Languages"]:
        speakers[row["Language"]].add(row["Candidate ID"])
        if row["Speak"] == "Excellent":
            excellent[row["Language"]].add(row["Candidate ID"])
    expected = {(name, len(ids), len(excellent[name])) for name, ids in speakers.items()}
    assert set(query(database, "SELECT * FROM candidates_by_language")) == expected


def test_profile(database, sheets):
    abroad = {row["Candidate ID"] for row in sheets["Residence Abroad"]}
    languages = Counter(row["Candidate ID"] for row in sheets["Languages"])
    expected = []
    for row in sheets["Candidates"]:
        born, signed = (date.fromisoformat(row[column]) for column in ["Date of Birth", "Date Signed"])
        age = signed.year - born.year - ((signed.month, signed.day) < (born.month, born.day))
        expected.append((row["Candidate ID"], age, languages[row["Candidate ID"]], int(row["Candidate ID"] in abroad)))
    assert query(database, "SELECT candidate_id, age, languages_spoken, lived_abroad "
                           "FROM candidate_profile ORDER BY candidate_id") == expected


def test_missing_and_wrong_answers(tmp_path):
    """They stay visible as 'Unknown' or empty: no candidate disappears and nothing is guessed."""
    excel = small_workbook(tmp_path / "a.xlsx", {
        "Candidates": [
            {"Candidate ID": "C0001"},
            {"Candidate ID": "C0002", "Place of Birth": "Morocco", "Date of Birth": "31.02.1990",
             "Date Signed": "2026-01-01"},
            {"Candidate ID": "C0003", "Place of Birth": "Old Town, Rabat, Morocco", "Date of Birth": "1990-02-01",
             "Date Signed": "2026-01-31"},
        ],
        "Education": [{"Candidate ID": "C0003", "Degree": "Certificate"}],
    })
    load(excel, tmp_path / "test.db")
    assert query(tmp_path / "test.db", "SELECT country_of_birth, age, field_of_study, highest_degree "
                                       "FROM candidate_profile ORDER BY candidate_id") == [
        ("Unknown", None, "Unknown", "None listed"),
        ("Morocco", None, "Unknown", "None listed"),
        ("Morocco", 35, "Unknown", "Other"),
    ]
