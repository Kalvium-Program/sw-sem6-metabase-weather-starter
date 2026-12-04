\set ON_ERROR_STOP on
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE ROLE dashboard_reader LOGIN PASSWORD 'dashboard_lab_read';
CREATE SCHEMA private_data;
CREATE SCHEMA reporting;
CREATE TABLE private_data.daily (
    report_date date PRIMARY KEY,
    rides integer NOT NULL CHECK (rides >= 0),
    trip_complete boolean NOT NULL,
    weather_group text NOT NULL CHECK (weather_group IN ('wet','dry','trace','light','unknown'))
);
INSERT INTO private_data.daily VALUES
    ('2026-03-02', 40, true, 'wet'),
    ('2026-03-03', 80, true, 'wet'),
    ('2026-03-04', 100, true, 'dry'),
    ('2026-03-05', 80, true, 'dry'),
    ('2026-03-06', 150, true, 'light');
CREATE TABLE private_data.publication (published_at timestamptz NOT NULL);
INSERT INTO private_data.publication VALUES ('2026-03-07 16:00:00+00');

CREATE VIEW reporting.daily_rides AS
SELECT report_date, rides, weather_group
FROM private_data.daily WHERE trip_complete;

CREATE VIEW reporting.eligible_days AS
SELECT report_date, rides, weather_group
FROM reporting.daily_rides WHERE weather_group IN ('wet', 'dry');

CREATE VIEW reporting.report_status AS
SELECT MIN(report_date) AS window_start, MAX(report_date) AS window_end,
       COUNT(*) AS requested_days,
       COUNT(*) FILTER (WHERE trip_complete AND weather_group IN ('wet','dry')) AS eligible_days,
       COUNT(*) FILTER (WHERE trip_complete AND weather_group = 'wet') AS wet_days,
       COUNT(*) FILTER (WHERE trip_complete AND weather_group = 'dry') AS dry_days,
       COUNT(*) FILTER (WHERE NOT trip_complete AND weather_group IN ('wet','dry')) AS excluded_partial,
       COUNT(*) FILTER (WHERE weather_group = 'trace') AS excluded_trace,
       COUNT(*) FILTER (WHERE weather_group = 'light') AS excluded_light,
       COUNT(*) FILTER (WHERE weather_group = 'unknown') AS excluded_unknown,
       to_char(p.published_at AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI "UTC"') AS last_publication_utc
FROM private_data.daily CROSS JOIN private_data.publication AS p
GROUP BY p.published_at;

GRANT USAGE ON SCHEMA reporting TO dashboard_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA reporting TO dashboard_reader;
