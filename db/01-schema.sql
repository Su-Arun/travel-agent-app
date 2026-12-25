-- Inventory tables only; users, chats, memory and documents arrive in build stages 3 and 4.
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS cube;
CREATE EXTENSION IF NOT EXISTS earthdistance;  -- distances in metres

CREATE TABLE IF NOT EXISTS cities (
  id text PRIMARY KEY, name text NOT NULL, aliases text[] NOT NULL DEFAULT '{}',
  region text NOT NULL DEFAULT '', country text NOT NULL,
  latitude double precision NOT NULL, longitude double precision NOT NULL,
  time_zone text NOT NULL, UNIQUE (name, region, country));
CREATE TABLE IF NOT EXISTS hotels (
  id text PRIMARY KEY, city_id text NOT NULL REFERENCES cities, name text NOT NULL,
  latitude double precision NOT NULL CHECK (latitude BETWEEN -90 AND 90),
  longitude double precision NOT NULL CHECK (longitude BETWEEN -180 AND 180),
  description text NOT NULL DEFAULT '', amenities text[] NOT NULL DEFAULT '{}', website text);
CREATE INDEX IF NOT EXISTS hotels_city ON hotels (city_id);
CREATE TABLE IF NOT EXISTS room_types (
  id text PRIMARY KEY, hotel_id text NOT NULL REFERENCES hotels, name text NOT NULL,
  bedrooms smallint NOT NULL CHECK (bedrooms BETWEEN 0 AND 10),  -- 0 = studio
  is_lockoff boolean NOT NULL DEFAULT false,                     -- false = single unit
  capacity int NOT NULL CHECK (capacity BETWEEN 1 AND 20), currency char(3) NOT NULL);
CREATE INDEX IF NOT EXISTS room_types_hotel ON room_types (hotel_id, bedrooms);
CREATE TABLE IF NOT EXISTS room_nights (
  room_type_id text REFERENCES room_types, night date NOT NULL,
  is_available boolean NOT NULL,
  price_minor int NOT NULL CHECK (price_minor > 0),  -- per night
  updated_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (room_type_id, night));
