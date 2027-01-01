-- The request in the app because of which we send this. We may send it hours later.
ALTER TABLE messages ADD COLUMN request_id text;
