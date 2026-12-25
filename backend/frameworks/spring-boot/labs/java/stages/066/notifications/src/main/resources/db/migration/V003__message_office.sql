-- The words. A change is a new version. Old ones stay as they are.
CREATE TABLE texts (
  kind    text NOT NULL,
  channel text NOT NULL CHECK (channel IN ('EMAIL', 'SMS', 'WHATSAPP')),
  version integer NOT NULL,
  subject text,
  body    text NOT NULL,
  in_use  boolean NOT NULL DEFAULT false,
  PRIMARY KEY (kind, channel, version),
  CHECK ((channel = 'EMAIL') = (subject IS NOT NULL))
);
CREATE UNIQUE INDEX texts_one_in_use ON texts (kind, channel) WHERE in_use;

INSERT INTO texts (kind, channel, version, subject, body, in_use) VALUES
  ('RECEIPT', 'EMAIL', 1, 'Your receipt for order {{order}}', 'Thank you, {{name}}! We got {{total}}.', true),
  ('READY', 'EMAIL', 1, 'Order {{order}} is ready', 'Hello {{name}}, your food is ready. Come while it is hot!', true),
  ('READY', 'SMS', 1, NULL, 'Hello {{name}}, order {{order}} is ready. Come while it is hot!', true),
  ('READY', 'WHATSAPP', 1, NULL, 'Hello {{name}}, order {{order}} is ready. Come while it is hot!', true),
  ('REVIEW', 'EMAIL', 1, 'How was your food?', 'Hello {{name}}, tell Mama how order {{order}} was.', true),
  ('SPECIAL', 'SMS', 1, NULL, 'Today at Mama Put: {{dish}} for {{price}}!', true),
  ('SPECIAL', 'WHATSAPP', 1, NULL, 'Today at Mama Put: {{dish}} for {{price}}!', true);

-- What a customer wants. No row means: the usual way, and no adverts.
CREATE TABLE preferences (
  customer_id bigint PRIMARY KEY,
  channels    text[] NOT NULL,
  adverts     boolean NOT NULL
);

-- What we want to tell somebody. "about" is the order or the special, so nobody hears the same thing twice.
CREATE TABLE messages (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  customer_id bigint NOT NULL,
  kind        text NOT NULL,
  about       text NOT NULL,
  blanks      jsonb NOT NULL,
  status      text NOT NULL DEFAULT 'waiting'
              CHECK (status IN ('waiting', 'sent', 'delivered', 'failed', 'refused', 'stopped')),
  send_after  timestamptz NOT NULL,
  tries       integer NOT NULL DEFAULT 0,
  why         text,
  UNIQUE (customer_id, kind, about)
);
CREATE INDEX messages_due ON messages (send_after) WHERE status = 'waiting';

-- Each time we gave a message to a company. A message goes out once on each channel, at most.
CREATE TABLE deliveries (
  message_id   uuid NOT NULL REFERENCES messages (id) ON DELETE CASCADE,
  channel      text NOT NULL,
  text_version integer NOT NULL,
  company_id   text NOT NULL,
  status       text NOT NULL DEFAULT 'sent' CHECK (status IN ('sent', 'delivered', 'failed')),
  sent_at      timestamptz NOT NULL,
  PRIMARY KEY (message_id, channel),
  UNIQUE (channel, company_id)
);

-- The questions that still wait, and the ones we have asked, so that nobody is asked twice.
INSERT INTO messages (customer_id, kind, about, blanks, status, send_after)
SELECT customer_id, 'REVIEW', order_id::text, jsonb_build_object('order', order_id::text),
       CASE WHEN asked_at IS NULL THEN 'waiting' ELSE 'sent' END, ask_at
FROM reviews;
