CREATE TABLE velib_raw (
  id           NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  source       VARCHAR2(100) NOT NULL,
  endpoint     VARCHAR2(500) NOT NULL,
  external_id  VARCHAR2(200) NOT NULL,
  ingested_at  TIMESTAMP WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
  run_id       VARCHAR2(100) NOT NULL,
  payload      JSON NOT NULL,
  payload_hash VARCHAR2(64) NOT NULL,
  CONSTRAINT uq_velib_raw UNIQUE (source, external_id, payload_hash)
);

COMMENT ON COLUMN velib_raw.id           IS 'Identifiant technique de la ligne';
COMMENT ON COLUMN velib_raw.source       IS 'Nom de l''API';
COMMENT ON COLUMN velib_raw.endpoint     IS 'URL appelee, sans cle ni secret';
COMMENT ON COLUMN velib_raw.external_id  IS 'Identifiant de la station dans l''API';
COMMENT ON COLUMN velib_raw.ingested_at  IS 'Date d''arrivee chez nous, remplie par la base';
COMMENT ON COLUMN velib_raw.run_id       IS 'Identifiant de l''execution du script';
COMMENT ON COLUMN velib_raw.payload      IS 'Objet tel que renvoye par l''API';
COMMENT ON COLUMN velib_raw.payload_hash IS 'SHA-256 du payload pour detecter les doublons';

