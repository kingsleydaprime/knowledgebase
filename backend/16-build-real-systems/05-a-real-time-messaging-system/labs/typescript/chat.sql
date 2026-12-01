-- One row per conversation, such as order 512's chat between Ada and her rider. last_seq is the number given
-- to its latest message; locking this row is what puts the chat's messages in one order.
CREATE TABLE chats (
  id       int PRIMARY KEY,
  last_seq int NOT NULL DEFAULT 0
);

CREATE TABLE messages (
  chat      int NOT NULL REFERENCES chats (id),
  seq       int NOT NULL,
  sender    text NOT NULL,
  client_id text NOT NULL,                    -- the phone's own id for the message, so a resend isn't stored twice
  body      text NOT NULL CHECK (length(body) BETWEEN 1 AND 1000),   -- NOTIFY payloads must stay under 8,000 bytes
  sent_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (chat, seq),
  UNIQUE (chat, sender, client_id)
);
