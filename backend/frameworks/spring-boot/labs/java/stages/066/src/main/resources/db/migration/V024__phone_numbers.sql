-- Like +2348031234567. NULL if we don't know it. Two people may share one phone.
ALTER TABLE users ADD COLUMN phone text CHECK (phone ~ '^\+[1-9][0-9]{7,14}$');
