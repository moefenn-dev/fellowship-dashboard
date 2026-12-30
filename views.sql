-- Views: saved queries that give the figures for the dashboards.
-- candidate_profile has one row per candidate; the other views count candidates.

CREATE VIEW candidate_profile AS
WITH degree_ranks AS (
    SELECT candidate_id,
           MAX(CASE
                   WHEN degree LIKE 'Doctor%' OR degree LIKE 'PhD%' THEN 3
                   WHEN degree LIKE 'Master%' THEN 2
                   WHEN degree LIKE 'Bachelor%' THEN 1
                   ELSE 0
               END) AS best
    FROM education
    GROUP BY candidate_id
)
SELECT c.candidate_id,
       -- The country is the text after the last comma: 'Rabat, Morocco' -> 'Morocco'
       COALESCE(TRIM(SUBSTR(c.place_of_birth,
                            LENGTH(RTRIM(c.place_of_birth, REPLACE(c.place_of_birth, ',', ''))) + 1)),
                'Unknown') AS country_of_birth,
       c.nationality,
       c.sex,
       -- Age on the day the form was signed, empty if one of the two dates is not valid
       CASE WHEN DATE(c.date_of_birth) = c.date_of_birth AND DATE(c.date_signed) = c.date_signed
            THEN STRFTIME('%Y', c.date_signed) - STRFTIME('%Y', c.date_of_birth)
                 - (STRFTIME('%m-%d', c.date_signed) < STRFTIME('%m-%d', c.date_of_birth))
       END AS age,
       COALESCE(c.field_of_study, 'Unknown') AS field_of_study,
       CASE d.best WHEN 3 THEN 'Doctorate' WHEN 2 THEN 'Master' WHEN 1 THEN 'Bachelor'
                   WHEN 0 THEN 'Other' ELSE 'None listed' END AS highest_degree,
       (SELECT COUNT(DISTINCT language) FROM languages l WHERE l.candidate_id = c.candidate_id) AS languages_spoken,
       EXISTS (SELECT 1 FROM residence_abroad r WHERE r.candidate_id = c.candidate_id) AS lived_abroad
FROM candidates c
LEFT JOIN degree_ranks d ON d.candidate_id = c.candidate_id;

CREATE VIEW candidates_by_country AS
SELECT country_of_birth, COUNT(*) AS candidates
FROM candidate_profile
GROUP BY country_of_birth
ORDER BY candidates DESC, country_of_birth;

CREATE VIEW candidates_by_degree AS
SELECT highest_degree, COUNT(*) AS candidates
FROM candidate_profile
GROUP BY highest_degree
ORDER BY candidates DESC, highest_degree;

CREATE VIEW candidates_by_field AS
SELECT field_of_study, COUNT(*) AS candidates
FROM candidate_profile
GROUP BY field_of_study
ORDER BY candidates DESC, field_of_study;

-- A candidate who speaks three languages is counted once in each of them
CREATE VIEW candidates_by_language AS
SELECT language,
       COUNT(DISTINCT candidate_id) AS candidates,
       COUNT(DISTINCT CASE WHEN speak_level = 'Excellent' THEN candidate_id END) AS speak_excellent
FROM languages
WHERE language IS NOT NULL
GROUP BY language
ORDER BY candidates DESC, language;
