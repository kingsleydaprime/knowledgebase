ALTER TABLE dishes ADD COLUMN description text
  CHECK (length(description) <= 300);
