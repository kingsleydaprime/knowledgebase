-- 238328 is 62 * 62 * 62, the first number that has four digits in base 62.
CREATE SEQUENCE link_ids START 238328;

CREATE TABLE links (
    code        text        PRIMARY KEY,
    url         text        NOT NULL CHECK (length(url) <= 2000),
    created_by  bigint      NOT NULL REFERENCES users (id),
    created_at  timestamptz NOT NULL DEFAULT now(),
    expires_at  timestamptz,             -- a special ends by itself
    disabled_at timestamptz,             -- or the staff ends it
    clicks      bigint      NOT NULL DEFAULT 0
);
CREATE INDEX links_newest ON links (created_at DESC);
