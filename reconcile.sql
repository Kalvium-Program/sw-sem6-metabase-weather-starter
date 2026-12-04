SELECT weather_group, COUNT(*) AS days, SUM(rides) AS total_rides,
       ROUND(AVG(rides), 2) AS rides_per_day
FROM reporting.eligible_days
GROUP BY weather_group
ORDER BY weather_group;

\x on
SELECT window_start, window_end, requested_days, eligible_days,
       wet_days, dry_days, excluded_partial, excluded_trace, excluded_light,
       excluded_unknown, last_publication_utc
FROM reporting.report_status;
