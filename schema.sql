-- One table per sheet of the Excel workbook.
-- candidate_id links every table to candidates.
-- Dates are text: 1982-12-07 for a day, 2007-09 for a month.
-- Answers that looked wrong are kept as written and listed in issues.

CREATE TABLE candidates (
    candidate_id         TEXT PRIMARY KEY,
    family_name          TEXT,
    first_name           TEXT,
    date_of_birth        TEXT,
    place_of_birth       TEXT,
    nationality          TEXT,
    marital_status       TEXT,
    sex                  TEXT,
    permanent_address    TEXT,
    permanent_telephone  TEXT,
    present_address      TEXT,
    present_telephone    TEXT,
    mobile_phone         TEXT,
    email                TEXT,
    office_telephone     TEXT,
    office_fax           TEXT,
    emergency_contact    TEXT,
    mother_tongue        TEXT,
    memberships          TEXT,
    publications         TEXT,
    field_of_study       TEXT,
    practical_use        TEXT,
    preferred_countries  TEXT,
    regions_objected_to  TEXT,
    earliest_start_date  TEXT,
    unavailable_periods  TEXT,
    previous_fellowships TEXT,
    date_signed          TEXT,
    source_file          TEXT
);

CREATE TABLE languages (
    id                INTEGER PRIMARY KEY,
    candidate_id      TEXT NOT NULL REFERENCES candidates (candidate_id),
    language          TEXT,
    read_level        TEXT,
    write_level       TEXT,
    speak_level       TEXT,
    understand_level  TEXT
);

CREATE TABLE education (
    id            INTEGER PRIMARY KEY,
    candidate_id  TEXT NOT NULL REFERENCES candidates (candidate_id),
    institution   TEXT,
    start_month   TEXT,
    end_month     TEXT,
    degree        TEXT,
    main_course   TEXT
);

CREATE TABLE residence_abroad (
    id              INTEGER PRIMARY KEY,
    candidate_id    TEXT NOT NULL REFERENCES candidates (candidate_id),
    years           TEXT,
    country         TEXT,
    length_of_stay  TEXT
);

CREATE TABLE employment (
    id                INTEGER PRIMARY KEY,
    candidate_id      TEXT NOT NULL REFERENCES candidates (candidate_id),
    start_month       TEXT,
    end_month         TEXT,  -- 'Present' for the current post
    post_title        TEXT,
    employer          TEXT,
    type_of_business  TEXT,
    employer_address  TEXT,
    supervisor        TEXT,
    duty_station      TEXT,
    duties            TEXT
);

-- No link to candidates here: a form that could not be read has an issue but no candidate.
CREATE TABLE issues (
    id            INTEGER PRIMARY KEY,
    candidate_id  TEXT,
    source_file   TEXT,
    sheet         TEXT,
    excel_row     INTEGER,
    column_name   TEXT,
    value         TEXT,
    problem       TEXT
);

CREATE INDEX languages_candidate ON languages (candidate_id);
CREATE INDEX education_candidate ON education (candidate_id);
CREATE INDEX residence_abroad_candidate ON residence_abroad (candidate_id);
CREATE INDEX employment_candidate ON employment (candidate_id);
