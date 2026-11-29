-- Tonight's cooks. The rule: at least one cook stays on shift while the kitchen is open.
CREATE TABLE cooks (name text PRIMARY KEY, on_shift boolean NOT NULL);
INSERT INTO cooks VALUES ('Ada', true), ('Bayo', true), ('Chika', false);
