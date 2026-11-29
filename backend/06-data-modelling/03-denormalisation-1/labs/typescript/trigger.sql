-- The database keeps the copies right: every insert or delete on orders changes the customer's row too,
-- in the same transaction, whichever code path did it.
CREATE FUNCTION keep_customer_totals() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    UPDATE customers SET order_count = order_count + 1, spent_kobo = spent_kobo + NEW.total_kobo
    WHERE phone = NEW.phone;
  ELSE
    UPDATE customers SET order_count = order_count - 1, spent_kobo = spent_kobo - OLD.total_kobo
    WHERE phone = OLD.phone;
  END IF;
  RETURN NULL;
END $$;
CREATE TRIGGER orders_keep_totals AFTER INSERT OR DELETE ON orders
FOR EACH ROW EXECUTE FUNCTION keep_customer_totals();
