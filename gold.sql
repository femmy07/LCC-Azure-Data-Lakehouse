-- One metric contribution per event. Avoid joining unrelated facts on date.
WITH events AS (
 SELECT event_date, 1 AS visits, 0 AS guests, 0 AS bookings, 0 AS impressions, 0 AS receipts, 0 AS expenses FROM attendance
 UNION ALL SELECT event_date,0,1,0,0,0,0 FROM visitors
 UNION ALL SELECT event_date,0,0,1,0,0,0 FROM registrations
 UNION ALL SELECT event_date,0,0,0,views,0,0 FROM digital
 UNION ALL SELECT event_date,0,0,0,0,
 CASE WHEN category IN ('Offering','Donation') THEN amount_pence ELSE 0 END,
 CASE WHEN category IN ('Programme cost','Operating cost') THEN amount_pence ELSE 0 END FROM finance
)
SELECT substr(event_date,1,7) AS period, sum(visits) AS attendance_visits,
 sum(guests) AS visitor_records, sum(bookings) AS registrations, sum(impressions) AS views,
 sum(receipts) AS income_pence, sum(expenses) AS cost_pence
FROM events GROUP BY substr(event_date,1,7) ORDER BY period
