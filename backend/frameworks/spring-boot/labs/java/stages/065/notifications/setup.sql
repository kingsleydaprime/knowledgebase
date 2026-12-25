-- Once, as the user postgres. It gives notifications its own database, and shuts the door between the two.
CREATE ROLE notifications LOGIN PASSWORD 'only-on-your-computer';
CREATE DATABASE mama_put_notifications OWNER notifications;
CREATE DATABASE mama_put_notifications_test OWNER notifications;
REVOKE CONNECT ON DATABASE mama_put FROM PUBLIC;
REVOKE CONNECT ON DATABASE mama_put_notifications FROM PUBLIC;
