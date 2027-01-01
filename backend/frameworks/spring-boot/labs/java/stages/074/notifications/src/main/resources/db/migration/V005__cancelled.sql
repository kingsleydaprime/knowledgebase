INSERT INTO texts (kind, channel, version, subject, body, in_use) VALUES
  ('CANCELLED', 'EMAIL', 1, 'Order {{order}} is cancelled', 'Hello {{name}}, order {{order}} is cancelled, because {{why}}. Your money is on its way back.', true),
  ('CANCELLED', 'SMS', 1, NULL, 'Hello {{name}}, order {{order}} is cancelled, because {{why}}. Your money is on its way back.', true),
  ('CANCELLED', 'WHATSAPP', 1, NULL, 'Hello {{name}}, order {{order}} is cancelled, because {{why}}. Your money is on its way back.', true);
