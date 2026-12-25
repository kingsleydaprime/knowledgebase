-- Who this person is at the login server. Empty for everybody who never connected an assistant.
ALTER TABLE users ADD COLUMN login_subject text UNIQUE;
