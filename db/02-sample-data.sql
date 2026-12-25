-- Made-up sample data for local and dev. Dates are relative to the day it is loaded.
INSERT INTO cities (id, name, aliases, region, country, latitude, longitude, time_zone) VALUES
 ('orl','Orlando','{}','Florida','US',28.538,-81.379,'America/New_York'),
 ('kis','Kissimmee','{}','Florida','US',28.292,-81.408,'America/New_York'),
 ('lbv','Lake Buena Vista','{}','Florida','US',28.374,-81.519,'America/New_York'),
 ('cle','Clermont','{}','Florida','US',28.549,-81.773,'America/New_York')
ON CONFLICT DO NOTHING;
INSERT INTO hotels (id, city_id, name, latitude, longitude, website) VALUES
 ('h1','orl','Citrus Grove Resort',28.430,-81.470,'https://example.com/citrus'),
 ('h2','kis','Heron Lake Villas',28.390,-81.470,'https://example.com/heron'),
 ('h3','lbv','Palmetto Suites',28.380,-81.505,'https://example.com/palmetto'),
 ('h4','cle','Hilltop Lodge',28.549,-81.773,'https://example.com/hilltop') ON CONFLICT DO NOTHING;
INSERT INTO room_types (id, hotel_id, name, bedrooms, is_lockoff, capacity, currency) VALUES
 ('r1','h1','2 bedroom',2,false,6,'USD'),
 ('r2','h1','2 bedroom lock-off',2,true,8,'USD'),
 ('r3','h1','Studio',0,false,2,'USD'),
 ('r4','h2','2 bedroom',2,false,6,'USD'),
 ('r5','h3','2 bedroom',2,false,6,'USD'),
 ('r6','h4','2 bedroom',2,false,6,'USD') ON CONFLICT DO NOTHING;
-- Orlando's 2-bedroom single unit is taken on days 30 to 33, to try the 5-mile path.
INSERT INTO room_nights (room_type_id, night, is_available, price_minor)
SELECT r.id, current_date + d, NOT (r.id = 'r1' AND d BETWEEN 30 AND 33),
       CASE r.id WHEN 'r1' THEN 18000 WHEN 'r2' THEN 21000 WHEN 'r3' THEN 9000
                 WHEN 'r4' THEN 15000 WHEN 'r5' THEN 19500 ELSE 12000 END
FROM room_types r, generate_series(1, 730) d
ON CONFLICT DO NOTHING;
