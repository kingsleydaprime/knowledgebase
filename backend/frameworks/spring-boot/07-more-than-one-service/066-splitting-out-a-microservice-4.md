---
id: be192e07-e7f6-4157-ad4e-7dd6fbc7ea57
---

# Splitting Out a Microservice 4: A Notification Platform

**A notification platform is one program that sends all messages to customers, whoever wants to say something.**

## Before you start
<!-- bite: 98b52ebb-363c-596b-91a6-1649134d7697 -->

You should have the program `notifications` from [[backend/frameworks/spring-boot/07-more-than-one-service/065-splitting-out-a-microservice-3|Splitting Out a Microservice 3]], and you should know signatures from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Change the words of a message without a new release, and go back if they were bad.
2. Send each message the way the customer likes it, and not at night.
3. Find out if a message arrived, and try another way if it didn't.

## What a notification platform is
<!-- bite: 4dd81872-fc5e-573f-8b82-435da6f52db7 -->

Our program sends two emails, and their words are in the Java code. Now Funke starts to work for Mama, and she has wishes:

1. "I want to change the words myself."
2. "Bayo never reads his emails. Send him a WhatsApp."
3. "Nobody wants to hear 'How was your food?' at midnight."
4. "Can we tell people about today's Suya? But don't annoy them!"
5. "Bayo says that he got nothing. Is that true?"

We could put an `if` for each wish into the code that sends the receipt. And then again into the code for the question. And for the next message.

So we do it once, for all messages. The rest of Mama Put only says what happened. This program decides who hears it, how, when, and in which words. That's a **notification platform**.

## Think of it like this
<!-- bite: 4dd5cb8a-a59b-591f-8b2f-77ca5143b34d -->

Remember the boys who carry Mama's notes? Now they get a small office.

On the wall hang cards with the words: "Hello ____, order ____ is ready." Funke writes them. In a book, they see that Bayo likes WhatsApp. After nine in the evening, they only go out if somebody's food is waiting. And in a second book, they write down each note: who, when, which way, and did it arrive?

Bayo's WhatsApp is off? Then the boy doesn't go home. He sends an SMS.

**Where the picture stops working.** A boy sees Bayo take the note. Our program doesn't. It gives the message to a company, and only that company can tell us later what happened.

## Terms used in this lesson
<!-- bite: 63b32499-c00c-5402-b449-55b3be6cd98e -->

1. **Template**: A text with blanks, like `Hello {{name}}`. Our table for them is called `texts`.
2. **Channel**: A way to reach somebody: email, SMS or WhatsApp.
3. **Quiet hours**: The night, when we only send what somebody is waiting for.
4. **Delivery receipt**: The company's answer, some time later: "it arrived", or "it didn't".
5. **Fallback**: The next way, if the first one didn't work.

## Step 1: the whole way of a message
<!-- bite: 01e5527e-36a6-58b9-8487-86bd61cab842 -->

![The way of a message. An event comes, and we write down what we want to tell. The sender takes it and asks four questions. Is it night? Has this person had enough adverts? Which channel do they like? Which words are in use? Then it gives the message to a company.](../../../images/sb11-way-of-a-message.svg)

The biggest change is in the middle. Until now, we heard an event and sent an email at once. From now on, we hear it, and **write down what we want to tell**. Somebody else sends it.

Why? Because now a message can wait: for the morning, for the app, for a second try. A row in a table can wait as long as you like.

## Step 2: a phone number
<!-- bite: a4a0a81b-60cf-5294-8514-809499eff349 -->

We can't send an SMS, because nobody ever told us their number! So we begin in the app.

`src/main/resources/db/migration/V024__phone_numbers.sql`:

```sql
-- Like +2348031234567. NULL if we don't know it. Two people may share one phone.
ALTER TABLE users ADD COLUMN phone text CHECK (phone ~ '^\+[1-9][0-9]{7,14}$');
```

`auth/ChangeMe.java` is what the customer sends:

```java
package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

/** A number as people write it in Nigeria, or with the country in front. An empty text takes the number away. */
@JsonIgnoreProperties(ignoreUnknown = true)
public record ChangeMe(
        @NotNull @Pattern(regexp = "|0[789][01][0-9]{8}|\\+[1-9][0-9]{7,14}",
                message = "must look like 08031234567 or +2348031234567") String phone) {

    /** The one way in which we save it: 08031234567 becomes +2348031234567. */
    String international() {
        return phone.startsWith("0") ? "+234" + phone.substring(1) : phone;
    }
}
```

Bayo types `08031234567`, as everybody in Nigeria does. But the phone company wants the country, too: `+2348031234567`. So we turn it into that form once, when it comes in. The `CHECK` in the table makes sure that no other form gets in.

In `AuthController`:

```java
    @PatchMapping("/me")
    @RequiresLogin
    public Envelope<MeView> changeMe(AuthUser currentUser, @Valid @RequestBody ChangeMe input) {
        User user = users.updatePhone(currentUser.id(), input.international())
                .orElseThrow(InvalidTokenException::new);
        return new Envelope<>(viewOf(user), null);
    }
```

It's `PATCH` and not `PUT`, because our CORS rules don't let a browser send `PUT`.

`User` and `MeView` get a last field, `String phone`. `UsersRepository` gets `updatePhone(long id, String phone)`, and in PostgreSQL that's one line: `UPDATE users SET phone = nullif(:phone, '') WHERE id = :id`. An empty text becomes `NULL`.

**We believe the number.** Somebody can type a wrong one, and then a stranger gets their messages. A real shop first sends a code to the new number. That's in the practice.

## Step 2: notifications hears of it
<!-- bite: a20e3e36-aad2-55d3-91b1-a7778a06cb10 -->

One more line in `contracts/customers.proto`, inside `ContactMessage`:

```proto
  string phone = 3;   // like +2348031234567, or empty if we don't know it
```

In `CustomersGrpc`, the answer gets `.setPhone(user.phone() == null ? "" : user.phone())`, because gRPC can't send a `null`. In notifications, `Contact` becomes `Contact(String name, String email, String phone)`, and `Customers` passes `found.getPhone()` on.

A new field with a new number breaks nobody. An old notifications program just doesn't look at it. So you may start the new app today and the new notifications tomorrow.

## Step 3: the tables
<!-- bite: 01f4a9ef-ef56-5b9a-a5ed-da45aa6e7a28 -->

`notifications/src/main/resources/db/migration/V003__message_office.sql` has four tables. First, the words:

```sql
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
```

**Nobody changes a version.** Funke writes version 2, and then says "use 2". If people complain, she says "use 1". And a year later, we still know what Bayo read. The unique index makes sure that only one version is in use.

Then what a customer wants:

```sql
-- What a customer wants. No row means: the usual way, and no adverts.
CREATE TABLE preferences (
  customer_id bigint PRIMARY KEY,
  channels    text[] NOT NULL,
  adverts     boolean NOT NULL
);
```

## Step 3: messages and deliveries
<!-- bite: 489c7b18-cbe8-5526-9e80-ec8ed7bd0a30 -->

And now the heart of it:

```sql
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
```

A **message** is what we want to tell: "Bayo, order 42 is ready." A **delivery** is one try on one channel. If WhatsApp fails and the SMS works, that's one message with two deliveries.

Look at the two keys:

1. `UNIQUE (customer_id, kind, about)`: Bayo hears once that order 42 is ready. The event may come twice, or the cook may tap "ready" twice. That was a problem in the practice of the last lesson, and now it's gone.
2. `PRIMARY KEY (message_id, channel)`: a message goes out once on each channel, at most.

There's no phone number and no address in here. We ask for them when we send, and forget them again.

## Step 3: the first words
<!-- bite: f4d147df-251c-5e27-98c8-9d05d8d17dbd -->

In the same file, the first version of each text:

```sql
INSERT INTO texts (kind, channel, version, subject, body, in_use) VALUES
  ('RECEIPT', 'EMAIL', 1, 'Your receipt for order {{order}}', 'Thank you, {{name}}! We got {{total}}.', true),
  ('READY', 'EMAIL', 1, 'Order {{order}} is ready', 'Hello {{name}}, your food is ready. Come while it is hot!', true),
  ('READY', 'SMS', 1, NULL, 'Hello {{name}}, order {{order}} is ready. Come while it is hot!', true),
  ('READY', 'WHATSAPP', 1, NULL, 'Hello {{name}}, order {{order}} is ready. Come while it is hot!', true),
  ('REVIEW', 'EMAIL', 1, 'How was your food?', 'Hello {{name}}, tell Mama how order {{order}} was.', true),
  ('SPECIAL', 'SMS', 1, NULL, 'Today at Mama Put: {{dish}} for {{price}}!', true),
  ('SPECIAL', 'WHATSAPP', 1, NULL, 'Today at Mama Put: {{dish}} for {{price}}!', true);
```

And the questions that wait in the old table move over:

```sql
-- The questions that still wait, and the ones we have asked, so that nobody is asked twice.
INSERT INTO messages (customer_id, kind, about, blanks, status, send_after)
SELECT customer_id, 'REVIEW', order_id::text, jsonb_build_object('order', order_id::text),
       CASE WHEN asked_at IS NULL THEN 'waiting' ELSE 'sent' END, ask_at
FROM reviews;
```

The ones we've already asked move, too. If we left them behind, a second tap on "collected" would ask those people again.

`reviews` and `sent_messages` stay for now. Nobody writes to them any more. Drop them in the next release.

## Step 4: which messages we have
<!-- bite: 5ac54a81-0a4b-592e-b262-81bf700bc7cf -->

`messages/Kind.java`:

```java
package com.mamaput.notifications.messages;

import java.util.Arrays;
import java.util.Map;

/** All messages that we have. The words are in the database, but how a message behaves is decided here. */
public enum Kind {
    RECEIPT(Manner.AT_ONCE, Map.of("name", "Bayo", "order", "42", "total", "₦3,000")),
    READY(Manner.AT_ONCE, Map.of("name", "Bayo", "order", "42")),
    REVIEW(Manner.POLITE, Map.of("name", "Bayo", "order", "42")),
    SPECIAL(Manner.ADVERT, Map.of("name", "Bayo", "dish", "Suya", "price", "₦2,000"));

    /** AT_ONCE: the customer waits for it. POLITE: not at night. ADVERT: not at night, not often, and only if they want it. */
    enum Manner { AT_ONCE, POLITE, ADVERT }

    final Manner manner;
    final Map<String, String> example;   // the blanks that a text of this kind may have

    Kind(Manner manner, Map<String, String> example) {
        this.manner = manner;
        this.example = example;
    }

    static String[] namesOf(Manner manner) {
        return Arrays.stream(values()).filter(kind -> kind.manner == manner).map(Kind::name).toArray(String[]::new);
    }
}
```

Why is this in the code, and not in the table? Funke decides the words. But "may this wake people up?" is a rule of the shop, and a wrong click there would hurt. Also, each kind needs code that fills its blanks.

A receipt goes out at night, too. Bayo has just paid, so he's awake, and he wants to know if it worked.

## Step 4: fill the blanks
<!-- bite: cba7c4e2-e970-5153-98f7-2598ac086719 -->

`messages/Words.java`:

```java
package com.mamaput.notifications.messages;

import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** One version of a text. Only emails have a subject. */
public record Words(int version, String subject, String body) {

    private static final Pattern BLANK = Pattern.compile("\\{\\{(.*?)}}");

    /** Puts the values into the blanks. A blank without a value is an error, not an empty space. */
    public Words fill(Map<String, String> values) {
        return new Words(version, subject == null ? null : fill(subject, values), fill(body, values));
    }

    private static String fill(String text, Map<String, String> values) {
        return BLANK.matcher(text).replaceAll(found -> {
            String value = values.get(found.group(1).trim());
            if (value == null) {
                throw new IllegalArgumentException("nothing to put into " + found.group());
            }
            return Matcher.quoteReplacement(value);   // or a $ in the value would mean something
        });
    }
}
```

1. **Only blanks.** No `if`, no loops, no code. Funke needs nothing else, and nobody can break in through a text.
2. **A blank without a value is an error.** "Hello , order  is ready" looks bad. We'd rather send it a bit later.
3. **`quoteReplacement`** is easy to forget. For `replaceAll`, a `$1` in the new text means "group 1". A dish called `$1 Suya` would give us a strange message.

## Step 4: save a text and use it
<!-- bite: 2a5f956c-6733-55b0-93a2-ef0c87ca5157 -->

`messages/Texts.java`:

```java
package com.mamaput.notifications.messages;

import java.util.Optional;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

/** The words of all messages. Nobody changes a version. You write the next one. */
@Repository
public class Texts {

    private final JdbcTemplate jdbc;

    public Texts(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public Optional<Words> inUse(Kind kind, Channel channel) {
        return jdbc.query("SELECT version, subject, body FROM texts WHERE kind = ? AND channel = ? AND in_use",
                (rs, rowNum) -> new Words(rs.getInt("version"), rs.getString("subject"), rs.getString("body")),
                kind.name(), channel.name()).stream().findFirst();
    }

    /** Saves the next version and returns its number. Nobody gets it yet. */
    public int save(Kind kind, Channel channel, String subject, String body) {
        if (body == null || body.isBlank() || (channel == Channel.EMAIL) != (subject != null)) {
            throw new IllegalArgumentException("a text needs a body, and only an email needs a subject");
        }
        new Words(0, subject, body).fill(kind.example);   // a wrong blank is found now, and not at noon
        return jdbc.queryForObject("""
                INSERT INTO texts (kind, channel, version, subject, body)
                SELECT ?, ?, coalesce(max(version), 0) + 1, ?, ? FROM texts WHERE kind = ? AND channel = ?
                RETURNING version""", Integer.class, kind.name(), channel.name(), subject, body,
                kind.name(), channel.name());
    }

    /** From now on, everybody gets this version. It's also the way back to an old one. */
    @Transactional
    public void use(Kind kind, Channel channel, int version) {
        jdbc.update("UPDATE texts SET in_use = false WHERE kind = ? AND channel = ? AND in_use",
                kind.name(), channel.name());
        if (jdbc.update("UPDATE texts SET in_use = true WHERE kind = ? AND channel = ? AND version = ?",
                kind.name(), channel.name(), version) == 0) {
            throw new IllegalArgumentException("there's no version " + version);   // and the old one stays in use
        }
    }
}
```

`save` fills the new text with an example first. If Funke writes `{{nmae}}`, she hears it now. Without that, the first customer at noon finds the mistake.

`use` needs two steps, and so it needs `@Transactional`. If there's no version 9, the exception rolls back the first step, too, and the old version stays in use.

You may want to do it in one step: `SET in_use = (version = 2)`. Sometimes that works, and sometimes it breaks! PostgreSQL checks a unique index after each row, not at the end. If it switches on version 2 before it switches off version 1, there are two for a moment.

## Step 5: channels and companies
<!-- bite: 79ebeca1-f2ba-5b4b-94fa-45e8bed351f4 -->

`messages/Channel.java`:

```java
package com.mamaput.notifications.messages;

/** A way to reach a person. */
public enum Channel {
    EMAIL, SMS, WHATSAPP;

    /** Empty if we can't reach this person here. */
    String addressOf(Contact contact) {
        return this == EMAIL ? contact.email() : contact.phone();
    }
}
```

`messages/Company.java`:

```java
package com.mamaput.notifications.messages;

/** Somebody who carries our messages: a mail company, a phone company, WhatsApp. */
public interface Company {

    Channel channel();

    /**
     * Gives them one message, and returns their number for it. An exception means: they didn't take it.
     * ourId is the same if we try again, so a good company notices and doesn't send it twice.
     */
    String send(String to, Words words, String ourId);
}
```

For each channel there's one `Company`. On your computer, `ConsoleCompanies` plays all three:

```java
package com.mamaput.notifications.messages;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;

/** For your own computer: these companies only print what they get. With the profile "live", you need real ones. */
@Configuration
@Profile("!live")
public class ConsoleCompanies {

    record ConsoleCompany(Channel channel) implements Company {

        @Override
        public String send(String to, Words words, String ourId) {
            System.out.println(channel + " to " + to + " | "
                    + (words.subject() == null ? "" : words.subject() + " | ") + words.body());
            return "console-" + ourId;
        }
    }

    @Bean
    Company email() {
        return new ConsoleCompany(Channel.EMAIL);
    }

    @Bean
    Company sms() {
        return new ConsoleCompany(Channel.SMS);
    }

    @Bean
    Company whatsapp() {
        return new ConsoleCompany(Channel.WHATSAPP);
    }
}
```

A real one makes an HTTP call. It needs a time limit, as with Paystack, or one slow company holds up everybody.

`Mailer` and `ConsoleMailer` go away in notifications. An email is just one more channel now.

## Step 5: what the customer likes
<!-- bite: fecf04ee-40bc-5caf-be3f-97aaf4ac5ad9 -->

`messages/Preferences.java`:

```java
package com.mamaput.notifications.messages;

import java.util.Arrays;
import java.util.List;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

/** Which way each customer likes best. */
@Repository
public class Preferences {

    /** channels: the best one first. */
    public record Preference(List<Channel> channels, boolean adverts) { }

    private static final Preference USUAL = new Preference(List.of(Channel.SMS, Channel.EMAIL), false);

    private final JdbcTemplate jdbc;

    public Preferences(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public Preference of(long customerId) {
        return jdbc.query("SELECT channels, adverts FROM preferences WHERE customer_id = ?", (rs, rowNum) ->
                new Preference(Arrays.stream((String[]) rs.getArray("channels").getArray()).map(Channel::valueOf).toList(),
                        rs.getBoolean("adverts")), customerId).stream().findFirst().orElse(USUAL);
    }

    public void save(long customerId, Preference wish) {
        jdbc.update("""
                INSERT INTO preferences (customer_id, channels, adverts) VALUES (?, ?, ?)
                ON CONFLICT (customer_id) DO UPDATE SET channels = excluded.channels, adverts = excluded.adverts""",
                customerId, wish.channels().stream().map(Channel::name).toArray(String[]::new), wish.adverts());
    }
}
```

The list has an order. `[WHATSAPP, SMS]` means: WhatsApp first, and SMS if that doesn't work. Email never.

If somebody has told us nothing, we try SMS and then email. And adverts are **off** until somebody switches them on.

## Step 6: write down what we want to say
<!-- bite: 5ab29331-893d-5893-99ea-53b4eff48657 -->

`messages/Messages.java`:

```java
package com.mamaput.notifications.messages;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import tools.jackson.databind.json.JsonMapper;

/** What we want to tell our customers. Here we only write it down. The Sender does the rest. */
@Repository
public class Messages {

    private final JdbcTemplate jdbc;
    private final JsonMapper json;
    private final Clock clock;

    public Messages(JdbcTemplate jdbc, JsonMapper json, Clock clock) {
        this.jdbc = jdbc;
        this.json = json;
        this.clock = clock;
    }

    /** Once for each customer, kind and thing. Only a message that was stopped may start again. */
    public void tell(long customerId, Kind kind, String about, Map<String, String> blanks, Duration wait) {
        jdbc.update("""
                INSERT INTO messages (customer_id, kind, about, blanks, send_after) VALUES (?, ?, ?, ?::jsonb, ?)
                ON CONFLICT (customer_id, kind, about) DO UPDATE SET status = 'waiting', send_after = excluded.send_after
                WHERE messages.status = 'stopped'""", customerId, kind.name(), about, json.writeValueAsString(blanks),
                Timestamp.from(clock.instant().plus(wait)));
    }

    /** It isn't true any more. If it went out already, we can't get it back. */
    public void stop(long customerId, Kind kind, String about) {
        jdbc.update("UPDATE messages SET status = 'stopped' "
                + "WHERE customer_id = ? AND kind = ? AND about = ? AND status = 'waiting'", customerId, kind.name(), about);
    }

    /** One message for each customer who wants adverts. The Sender looks at the limits. */
    public int tellAllWhoWantAdverts(Kind kind, String about, Map<String, String> blanks) {
        return jdbc.update("""
                INSERT INTO messages (customer_id, kind, about, blanks, send_after)
                SELECT customer_id, ?, ?, ?::jsonb, ? FROM preferences WHERE adverts
                ON CONFLICT DO NOTHING""", kind.name(), about, json.writeValueAsString(blanks),
                Timestamp.from(clock.instant()));
    }
}
```

`OrderMessages` gets much shorter. It doesn't need the app or a mail company any more:

```java
    /** An exception means: not done, give it to me again later. An event that we don't know is simply done. */
    public void hear(Event event) {
        if (event.is("order.paid", 1)) {
            OrderPaid order = reader.dataOf(event, OrderPaid.class);
            if (order.customerId() != null) {   // null is an old order, from before there were accounts
                messages.tell(order.customerId(), Kind.RECEIPT, "" + order.orderId(), Map.of("order", "" + order.orderId(),
                        "total", "₦" + "%,d".formatted(order.totalNaira())), Duration.ZERO);
            }
        } else if (event.is("order.ready", 1)) {
            OrderNews order = reader.dataOf(event, OrderNews.class);
            change(order, Kind.REVIEW, Kind.READY, Duration.ZERO);   // maybe the cook tapped the wrong order before
        } else if (event.is("order.collected", 1)) {
            OrderNews order = reader.dataOf(event, OrderNews.class);
            change(order, Kind.READY, Kind.REVIEW, Duration.ofHours(1));
        }
    }

    private void change(OrderNews order, Kind notTrueAnyMore, Kind now, Duration wait) {
        if (order.customerId() != null) {
            String about = "" + order.orderId();
            messages.stop(order.customerId(), notTrueAnyMore, about);
            messages.tell(order.customerId(), now, about, Map.of("order", about), wait);
        }
    }
```

See what `change` does. When the food is ready, we stop the question "How was your food?". Maybe the cook had tapped the wrong order. And when Bayo has his food, we stop "your food is ready", if it's still waiting.

A stopped message can start again. A sent one can't. That's the `WHERE messages.status = 'stopped'` in `tell`.

The classes `Reviews` and the old `Sender` aren't needed any more. "In an hour" is just a message that may go out in an hour.

## Step 7: quiet hours
<!-- bite: f2f98b2d-2e89-5625-91a0-a2301ab9a6ed -->

`messages/QuietHours.java`:

```java
package com.mamaput.notifications.messages;

import java.time.Instant;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** At night, phones stay silent. Night is night in Lagos, wherever our computer stands. */
@Component
public class QuietHours {

    static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");

    private final LocalTime from;
    private final LocalTime until;

    public QuietHours(@Value("${notifications.quiet-from}") LocalTime from,
                      @Value("${notifications.quiet-until}") LocalTime until) {
        this.from = from;
        this.until = until;
    }

    /** The next moment when we may disturb people. If that's now, it returns now. */
    public Instant over(Instant now) {
        ZonedDateTime here = now.atZone(LAGOS);
        LocalTime time = here.toLocalTime();
        boolean evening = !time.isBefore(from);
        boolean morning = time.isBefore(until);
        boolean quiet = from.isAfter(until) ? evening || morning : evening && morning;
        if (!quiet) {
            return now;
        }
        ZonedDateTime end = here.with(until);
        return (morning ? end : end.plusDays(1)).toInstant();
    }
}
```

From 21:00 to 07:00, and midnight is in the middle. So "quiet" means after 21:00 **or** before 07:00. Some examples:

1. It's 22:30: wait until 07:00 tomorrow.
2. It's 06:59: wait one minute.
3. It's 07:00: go.

**Always say which country's night.** A computer in a data centre often has London time or UTC. There, 21:00 is 22:00 in Lagos, and people get messages an hour too late in the evening.

## Step 7: not too many adverts
<!-- bite: 75554880-5bc0-589b-b224-b1b7e7c50848 -->

One advert a day, and three in seven days:

![The adverts that Bayo gets. Monday 7, Wednesday 9 and Thursday 10 December: sent. Friday 11: refused, because there were three in seven days. Tuesday 15: sent, because Monday 7 is more than seven days ago.](../../../images/sb11-bayos-week.svg)

`messages/AdvertLimit.java`:

```java
package com.mamaput.notifications.messages;

import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

/** One advert a day, and three in seven days. More than that, and people block our number. */
@Component
public class AdvertLimit {

    private final JdbcTemplate jdbc;

    public AdvertLimit(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** Only inside a transaction: until it ends, nobody else counts for this customer. */
    public boolean reached(long customerId, Instant now) {
        jdbc.query("SELECT pg_advisory_xact_lock(?)", rs -> { }, customerId);
        Instant midnight = now.atZone(QuietHours.LAGOS).toLocalDate().atStartOfDay(QuietHours.LAGOS).toInstant();
        return jdbc.queryForObject("""
                SELECT count(*) FILTER (WHERE sent_at >= ?) >= 1 OR count(*) >= 3
                FROM deliveries JOIN messages ON messages.id = message_id
                WHERE customer_id = ? AND kind = ANY (?) AND sent_at > ?""", Boolean.class,
                Timestamp.from(midnight), customerId, Kind.namesOf(Kind.Manner.ADVERT), Timestamp.from(now.minus(Duration.ofDays(7))));
    }
}
```

Two copies of our program may each hold an advert for Bayo. Both count, both see zero, and both send. `pg_advisory_xact_lock` stops that: it's a lock with a number, and we take Bayo's number. The second copy waits until the first one has finished, and then counts one.

## Step 8: take the next message
<!-- bite: 76918a7a-e68f-51f7-9c1a-adc8202e746f -->

Now we put it all together in the new `messages/Sender.java`. It begins with everything it needs:

```java
package com.mamaput.notifications.messages;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.json.JsonMapper;

/** Takes the messages whose time has come, one after the other. Other copies of this program take other ones. */
@Component
public class Sender {

    record Due(UUID id, long customerId, Kind kind, Map<String, String> blanks, int tries) { }

    private static final Logger LOG = LoggerFactory.getLogger(Sender.class);

    private final JdbcTemplate jdbc;
    private final TransactionTemplate transaction;
    private final JsonMapper json;
    private final Clock clock;
    private final Customers customers;
    private final Preferences preferences;
    private final Texts texts;
    private final QuietHours quietHours;
    private final AdvertLimit advertLimit;
    private final Map<Channel, Company> companies = new HashMap<>();
    private final Duration retryPause;
    private final int mostTries;

    public Sender(JdbcTemplate jdbc, TransactionTemplate transaction, JsonMapper json, Clock clock, Customers customers,
                  Preferences preferences, Texts texts, QuietHours quietHours, AdvertLimit advertLimit,
                  List<Company> companies, @Value("${notifications.retry-pause}") Duration retryPause,
                  @Value("${notifications.most-tries}") int mostTries) {
        this.jdbc = jdbc;
        this.transaction = transaction;
        this.json = json;
        this.clock = clock;
        this.customers = customers;
        this.preferences = preferences;
        this.texts = texts;
        this.quietHours = quietHours;
        this.advertLimit = advertLimit;
        companies.forEach(company -> this.companies.put(company.channel(), company));
        this.retryPause = retryPause;
        this.mostTries = mostTries;
    }
```

`List<Company>`: Spring puts in every company it finds, and we keep them by channel. Now the loop:

```java
    @Scheduled(fixedDelayString = "${notifications.send-pause}", initialDelayString = "${notifications.send-pause}")
    public void sendAll() {
        while (transaction.execute(status -> sendNext())) { }
    }

    /** False if there's nothing to do. */
    private boolean sendNext() {
        Instant now = clock.instant();
        Optional<Due> next = jdbc.query("""
                SELECT id, customer_id, kind, blanks, tries FROM messages
                WHERE status = 'waiting' AND send_after <= ? ORDER BY send_after LIMIT 1
                FOR UPDATE SKIP LOCKED""", (rs, rowNum) -> new Due(rs.getObject("id", UUID.class),
                rs.getLong("customer_id"), Kind.valueOf(rs.getString("kind")),
                json.readValue(rs.getString("blanks"), new TypeReference<Map<String, String>>() { }),
                rs.getInt("tries")), Timestamp.from(now)).stream().findFirst();
        next.ifPresent(message -> {
            try {
                send(message, now);
            } catch (DataAccessException ex) {
                throw ex;   // our own database is in trouble, so we can't write anything down
            } catch (RuntimeException ex) {
                tryLater(message, now, ex);
            }
        });
        return next.isPresent();
    }
```

1. **`FOR UPDATE SKIP LOCKED`** gives this message to us alone. Another copy skips it and takes the next one. You know that from [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]].
2. **One transaction for each message.** If we die in the middle, the lock is gone, and another copy takes the message.
3. **One message in trouble doesn't stop the others.** It gets a later time, and the next one is first in line.

`TransactionTemplate` is a transaction without `@Transactional`. We need it because `sendAll` calls a method of its own class, and there the annotation does nothing.

## Step 8: the four questions
<!-- bite: 98a8a07c-9e9c-5338-a9d9-f7072f4f6a74 -->

```java
    private void send(Due message, Instant now) {
        Kind kind = message.kind();
        if (kind.manner != Kind.Manner.AT_ONCE && quietHours.over(now).isAfter(now)) {
            wait(message, quietHours.over(now), "quiet-hours");
            return;
        }
        var wish = preferences.of(message.customerId());
        if (kind.manner == Kind.Manner.ADVERT) {
            if (!wish.adverts()) {
                end(message, "refused", "adverts-off");
                return;
            }
            if (advertLimit.reached(message.customerId(), now)) {
                end(message, "refused", "advert-limit");
                return;
            }
        }
        Optional<Contact> contact = customers.find(message.customerId());
        if (contact.isEmpty()) {
            end(message, "refused", "no-such-customer");
            return;
        }
        List<String> tried = jdbc.queryForList("SELECT channel FROM deliveries WHERE message_id = ?", String.class, message.id());
        for (Channel channel : wish.channels()) {
            String address = channel.addressOf(contact.get());
            Optional<Words> words = texts.inUse(kind, channel);
            if (companies.containsKey(channel) && !tried.contains(channel.name())
                    && !address.isEmpty() && words.isPresent()) {
                Map<String, String> values = new HashMap<>(message.blanks());
                values.put("name", contact.get().name());
                String companyId = companies.get(channel)
                        .send(address, words.get().fill(values), message.id() + "-" + channel);
                jdbc.update("INSERT INTO deliveries (message_id, channel, text_version, company_id, sent_at) VALUES (?, ?, ?, ?, ?)",
                        message.id(), channel.name(), words.get().version(), companyId, Timestamp.from(now));
                end(message, "sent", null);
                return;
            }
        }
        end(message, tried.isEmpty() ? "refused" : "failed", "no-channel-left");
    }
```

1. **Is it night?** Then the message gets the time 07:00, and waits.
2. **May we send this advert?** We ask now, and not when we wrote it down. If Bayo switches adverts off at midnight, he gets none at seven.
3. **Which channel?** The first one on his list that has words, an address and a company, and that we haven't tried yet. For a receipt, there are only words for an email. So it's an email, even if SMS comes first.
4. **Which words?** The version that's in use at this moment.

And if the answer is no, we write down why. "I got no Suya on Friday!" "Yes, you'd had three that week."

## Step 8: if it doesn't work
<!-- bite: 678e99d8-d633-54d3-9b5e-c7e73cea04ac -->

```java
    private void end(Due message, String status, String why) {
        jdbc.update("UPDATE messages SET status = ?, why = ? WHERE id = ?", status, why, message.id());
    }

    private void wait(Due message, Instant until, String why) {
        jdbc.update("UPDATE messages SET send_after = ?, why = ? WHERE id = ?", Timestamp.from(until), why, message.id());
    }

    private void tryLater(Due message, Instant now, RuntimeException ex) {
        LOG.warn("message {} isn't out, try {}: {}", message.id(), message.tries() + 1, ex.toString());
        jdbc.update("UPDATE messages SET tries = tries + 1 WHERE id = ?", message.id());
        if (message.tries() + 1 >= mostTries) {
            end(message, "failed", "given-up");
        } else {
            wait(message, now.plus(retryPause), ex.getClass().getSimpleName());
        }
    }
```

The app is away, or the company, or a text has a mistake: we try again in a minute, for a day. That's the same rule as in the last lesson.

There's the old small gap, too. We die after the company took the message, and before our commit. Then it goes out again. But this time, we send `ourId` with it. It's the same at the second try, so a good company sees that and doesn't send it twice.

These lines go into `application.properties`, in place of `review-pause`:

```properties
notifications.send-pause=${SEND_PAUSE:500ms}
notifications.retry-pause=${RETRY_PAUSE:1m}
notifications.quiet-from=${QUIET_FROM:21:00}
notifications.quiet-until=${QUIET_UNTIL:07:00}
notifications.receipts-secret=${RECEIPTS_SECRET}
```

And `NotificationsApplication` gets a `@Bean` that returns `Clock.systemUTC()`, so that the tests can set the time.

## Step 9: did it arrive?
<!-- bite: 259ad9d6-ae50-52a3-99d0-6bedb4a2ca51 -->

"The company took it" doesn't mean "Bayo has it". His phone may be off, or the number may be wrong. The company finds out later, and calls us:

![The status of a message. It waits, then it is sent, and then the company says that it was delivered. If the company says that it failed, a message that the customer waits for goes back to waiting, for another channel. A message can also be refused or stopped while it waits.](../../../images/sb11-status-of-a-message.svg)

`messages/DeliveryReceipts.java`:

```java
package com.mamaput.notifications.messages;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/** The companies tell us later whether a message arrived. */
@Component
public class DeliveryReceipts {

    private static final Duration STILL_USEFUL = Duration.ofMinutes(30);

    private final JdbcTemplate jdbc;
    private final Clock clock;

    public DeliveryReceipts(JdbcTemplate jdbc, Clock clock) {
        this.jdbc = jdbc;
        this.clock = clock;
    }

    /** False if we don't know this message. The first answer counts, and later ones change nothing. */
    @Transactional
    public boolean hear(Channel channel, String companyId, boolean arrived) {
        List<UUID> first = jdbc.queryForList("""
                UPDATE deliveries SET status = ? WHERE channel = ? AND company_id = ? AND status = 'sent'
                RETURNING message_id""", UUID.class, arrived ? "delivered" : "failed", channel.name(), companyId);
        if (first.isEmpty()) {
            return jdbc.queryForObject("SELECT count(*) FROM deliveries WHERE channel = ? AND company_id = ?",
                    Integer.class, channel.name(), companyId) == 1;
        }
        UUID message = first.getFirst();
        if (arrived) {
            jdbc.update("UPDATE messages SET status = 'delivered' WHERE id = ?", message);
        } else if (jdbc.update("""
                UPDATE messages SET status = 'waiting', why = 'another-channel', send_after = ?
                WHERE id = ? AND kind = ANY (?) AND send_after > ?""", Timestamp.from(clock.instant()), message,
                Kind.namesOf(Kind.Manner.AT_ONCE), Timestamp.from(clock.instant().minus(STILL_USEFUL))) == 0) {
            jdbc.update("UPDATE messages SET status = 'failed', why = 'not-delivered' WHERE id = ?", message);
        }
        return true;
    }
}
```

1. **The first answer counts.** `AND status = 'sent'` finds the row only once. If "failed" comes twice, there's still only one SMS.
2. **Only for messages that somebody waits for.** An advert that didn't arrive is no disaster.
3. **Only in the first 30 minutes.** "Your food is ready" helps nobody three hours later.

We don't send the SMS here. We only put the message back to `waiting`. The sender sees that WhatsApp was tried, and takes the next channel.

## Step 9: the door for the companies
<!-- bite: 24acc800-7668-55f5-85b8-5456e719ad4f -->

`office/ReceiptsController.java`:

```java
package com.mamaput.notifications.office;

import com.mamaput.notifications.messages.Channel;
import com.mamaput.notifications.messages.DeliveryReceipts;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.json.JsonMapper;

/** The companies call us here. Without the right signature, anybody could say that a message arrived. */
@RestController
public class ReceiptsController {

    record Receipt(String id, String status) { }

    private final DeliveryReceipts receipts;
    private final JsonMapper json;
    private final SecretKeySpec secret;

    public ReceiptsController(DeliveryReceipts receipts, JsonMapper json,
                              @Value("${notifications.receipts-secret}") String secret) {
        this.receipts = receipts;
        this.json = json;
        this.secret = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
    }

    @PostMapping("/receipts/{channel}")
    public ResponseEntity<Void> hear(@PathVariable Channel channel, @RequestBody byte[] body,
                                     @RequestHeader("X-Signature") String signature) {
        if (!MessageDigest.isEqual(sign(body).getBytes(StandardCharsets.UTF_8), signature.getBytes(StandardCharsets.UTF_8))) {
            return ResponseEntity.status(401).build();
        }
        Receipt receipt = json.readValue(body, Receipt.class);
        boolean known = switch (String.valueOf(receipt.status())) {
            case "delivered" -> receipts.hear(channel, receipt.id(), true);
            case "failed" -> receipts.hear(channel, receipt.id(), false);
            default -> true;   // "on its way" and other news that we don't need
        };
        // Unknown? Maybe they were faster than our own transaction. After a 404, they try again.
        return ResponseEntity.status(known ? 200 : 404).build();
    }

    private String sign(byte[] body) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(secret);
            return HexFormat.of().formatHex(mac.doFinal(body));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);   // every Java has it
        }
    }
}
```

`sign` is our HMAC from the payments lesson. Without it, anybody could tell us that Bayo got his message.

**Why 404 for a message that we don't know?** With Paystack, we said 200 to things that aren't for us. Here, it may be for us, and we're just too slow! The company can be faster than our own commit. After a 404 it calls again a little later, and then the row is there.

Every real company has its own form and its own signature. So in real life, you write a small translator for each.

## Step 10: a desk for Funke
<!-- bite: 1b3c08fe-577e-52c8-8d92-6f758bd3912d -->

`office/OfficeController.java` mostly calls what we have already:

1. `POST /texts/READY/SMS` saves a new version, and `POST /texts/READY/SMS/2/use` uses it.
2. `PUT /customers/7/preferences` saves what Bayo likes.
3. `POST /specials` with `{"id": "2026-12-25-suya", "dish": "Suya", "priceNaira": 2000}` tells everybody who wants adverts. The same id twice is one special.
4. `GET /messages?customerId=7` shows all his messages and why some didn't go out.

```java
package com.mamaput.notifications.office;

import com.mamaput.notifications.messages.Channel;
import com.mamaput.notifications.messages.Kind;
import com.mamaput.notifications.messages.Messages;
import com.mamaput.notifications.messages.Preferences;
import com.mamaput.notifications.messages.Preferences.Preference;
import com.mamaput.notifications.messages.Texts;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** For Mama's helpers. There's no login yet, so nobody outside this computer may reach it. */
@RestController
public class OfficeController {

    record NewText(String subject, String body) { }

    record Special(String id, String dish, int priceNaira) { }

    private final Texts texts;
    private final Preferences preferences;
    private final Messages messages;
    private final JdbcTemplate jdbc;

    public OfficeController(Texts texts, Preferences preferences, Messages messages, JdbcTemplate jdbc) {
        this.texts = texts;
        this.preferences = preferences;
        this.messages = messages;
        this.jdbc = jdbc;
    }

    @PostMapping("/texts/{kind}/{channel}")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Integer> write(@PathVariable Kind kind, @PathVariable Channel channel, @RequestBody NewText text) {
        return Map.of("version", texts.save(kind, channel, text.subject(), text.body()));
    }

    @PostMapping("/texts/{kind}/{channel}/{version}/use")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void use(@PathVariable Kind kind, @PathVariable Channel channel, @PathVariable int version) {
        texts.use(kind, channel, version);
    }

    @PutMapping("/customers/{id}/preferences")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void prefer(@PathVariable long id, @RequestBody Preference wish) {
        if (wish.channels() == null || wish.channels().contains(null)) {
            throw new IllegalArgumentException("say which channels, or [] for none");
        }
        preferences.save(id, wish);
    }

    /** The id is our own, like "2026-12-25-suya". The same one twice is one special. */
    @PostMapping("/specials")
    public Map<String, Integer> special(@RequestBody Special special) {
        if (special.id() == null || special.dish() == null) {
            throw new IllegalArgumentException("a special needs an id and a dish");
        }
        return Map.of("customers", messages.tellAllWhoWantAdverts(Kind.SPECIAL, special.id(),
                Map.of("dish", special.dish(), "price", "₦" + "%,d".formatted(special.priceNaira()))));
    }

    /** "Why didn't I get anything?" */
    @GetMapping("/messages")
    public List<Map<String, Object>> of(@RequestParam long customerId) {
        return jdbc.queryForList("""
                SELECT kind, about, messages.status, why, send_after, channel, text_version, deliveries.status AS delivery,
                       company_id
                FROM messages LEFT JOIN deliveries ON message_id = messages.id
                WHERE customer_id = ? ORDER BY send_after DESC, sent_at DESC LIMIT 100""", customerId);
    }

    @ExceptionHandler
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String, String> notPossible(IllegalArgumentException ex) {
        return Map.of("error", String.valueOf(ex.getMessage()));
    }
}
```

**There's no login here!** It's safe only because the program listens at `127.0.0.1`, so nobody from outside can reach it. The companies can't, either. Both get their way in with [[backend/frameworks/spring-boot/07-more-than-one-service/072-api-gateway|API Gateway]].

## Step 10: the evening of the move
<!-- bite: 90b98c59-facd-5b87-8569-5a032afe0df7 -->

The new program must not start while the old one runs. The old one would ask from `reviews`, the new one from `messages`, and people get two questions. So:

1. Start the new app. The old notifications program doesn't mind.
2. Look at `redis-cli -p 6381 xpending orders notifications`. Wait until nothing is pending.
3. Stop all copies of the old notifications program.
4. Start the new ones. What came in between waits in the stream.

Why step 2? A pending event may have sent its receipt already. The old program knows that from `sent_messages`, but the new one doesn't look there.

## Step 11: the tests
<!-- bite: d35cf4a5-6b12-5ebb-ba30-65cea8fd8452 -->

Night, Monday, "a week later": a test can't wait for that. So our tests have their own clock, and three companies that only write down what they get. `messages/Office.java` in the tests has both. Then a whole week is easy to read:

```java
    private int special(String day) {
        inLagos(day);
        messages.tellAllWhoWantAdverts(Kind.SPECIAL, day, Map.of("dish", "Suya", "price", "₦2,000"));
        return sendNow().size();
    }
```

```java
    @Test
    void bayosWeek() {
        prefer(true, Channel.SMS);
        assertEquals(1, special("2026-12-07T12:00"));   // Monday
        assertEquals(0, special("2026-12-07T18:00"));   // one a day
        assertEquals("refused advert-limit", state(Kind.SPECIAL));
        assertEquals(1, special("2026-12-09T12:00"));
        assertEquals(1, special("2026-12-10T08:00"));   // less than 24 hours later, but a new day
        assertEquals(0, special("2026-12-11T12:00"));   // three in seven days
        assertEquals(1, special("2026-12-15T12:00"));   // Monday is too long ago to count
    }
```

And this is Bayo with his phone off:

```java
    @Test
    void notArrivedSoAnotherWay() {
        prefer(false, Channel.WHATSAPP, Channel.SMS);
        sendReady();
        receipts.hear(Channel.WHATSAPP, idOf(Channel.WHATSAPP), false);
        assertEquals("SMS", channelOf(sendNow()));
        receipts.hear(Channel.WHATSAPP, idOf(Channel.WHATSAPP), false);   // they say it twice
        assertEquals("nothing", channelOf(sendNow()));
        assertEquals(2, rows("deliveries"));
        receipts.hear(Channel.SMS, idOf(Channel.SMS), false);
        assertEquals("nothing", channelOf(sendNow()));
        assertEquals("failed no-channel-left", state(Kind.READY));
    }
```

`notifications.receipts-secret` has no default, so `src/test/resources/config/application.properties` needs `notifications.receipts-secret=only-for-the-tests`. In the same file, `review-pause=1h` becomes `send-pause=1h`.

The other tests are in the project: two copies at once, four adverts at the same moment, a mistake in a text, and all the times around 21:00 and 07:00.

## Trying it: Funke changes the words
<!-- bite: b5551932-0753-594e-941c-0d0fa4b04273 -->

Start everything as in the last lesson, but notifications needs a secret now:

```bash
cd notifications && RECEIPTS_SECRET=only-on-my-computer ../mvnw spring-boot:run
```

Give Bayo a phone, with his token, and let him choose WhatsApp:

```bash
curl -X PATCH localhost:8080/auth/me -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"phone": "08031234567"}'
curl -X PUT localhost:8082/customers/1/preferences \
  -H "Content-Type: application/json" -d '{"channels": ["WHATSAPP", "SMS"], "adverts": true}'
```

Then Funke writes her own words, and uses them:

```bash
curl -X POST localhost:8082/texts/READY/WHATSAPP \
  -H "Content-Type: application/json" -d '{"body": "Oya {{name}}, order {{order}} is hot!"}'
curl -X POST localhost:8082/texts/READY/WHATSAPP/2/use
```

Pay for an order, and let the cook say "ready". This is what notifications printed:

```text
WHATSAPP to +2348031234567 | Oya Bayo, order 9 is hot!
```

We didn't restart anything.

## Trying it: the phone is off
<!-- bite: bfdbfb7c-240d-5e42-aa3f-dff6a394018c -->

Now we play WhatsApp, and say that the message didn't arrive. Take the `company_id` from `GET /messages?customerId=1`:

```bash
BODY='{"id": "console-…-WHATSAPP", "status": "failed"}'
SIGN=$(printf '%s' "$BODY" | openssl dgst -sha256 -hmac only-on-my-computer | awk '{print $NF}')
curl -i -X POST localhost:8082/receipts/WHATSAPP -H "Content-Type: application/json" \
  -H "X-Signature: $SIGN" -d "$BODY"
```

Half a second later at the most, the SMS is out, with the words for an SMS:

```text
SMS to +2348031234567 | Hello Bayo, order 9 is ready. Come while it is hot!
```

`GET /messages?customerId=1` shows both deliveries: `WHATSAPP`, version 2, `failed`, and `SMS`, version 1, `sent`.

Then we let two copies send 2,000 receipts. It took 8 seconds, and they shared them almost equally. We did it again, and killed one copy in the middle with `kill -9`. In the last lesson, ten receipts were stuck for a minute after that. This time, nothing was stuck: when a program dies, PostgreSQL lets go of its row at once. All 2,000 went out, and none twice in our run.

Last, we stopped the app and paid for three orders. In the last lesson, the messages stayed in the stream. Now they wait in the table:

```text
message 1cac790c-6351-46f3-98fb-3642ceb96034 isn't out, try 1: io.grpc.StatusRuntimeException: UNAVAILABLE: io exception
```

Less than a minute after the app was back, all three were out.

## Your project so far
<!-- bite: a5e2c0ff-51fc-5373-9560-f17ca6c249d4 -->

```text
mama-put/
├── contracts/customers.proto                     ← phone
├── src/main/
│   ├── java/com/mamaput/mamaput/auth/            ← ChangeMe is NEW; User, MeView and the repositories know a phone
│   └── resources/db/migration/V024__phone_numbers.sql   ← NEW
└── notifications/src/main/
    ├── java/com/mamaput/notifications/
    │   ├── messages/
    │   │   ├── Kind, Words, Texts                ← NEW: the words
    │   │   ├── Channel, Company, ConsoleCompanies, Preferences   ← NEW: the ways
    │   │   ├── QuietHours, AdvertLimit           ← NEW: the manners
    │   │   ├── Messages, Sender, DeliveryReceipts   ← NEW: write down, send, did it arrive?
    │   │   └── Mailer, ConsoleMailer, Reviews    ← gone
    │   └── office/                               ← NEW: OfficeController, ReceiptsController
    └── resources/db/migration/V003__message_office.sql   ← NEW
```

## Common pitfalls
<!-- bite: 797f582d-1038-5fc6-a372-f5bf2a704e1b -->

1. **Changing a text in place.** Then you can't go back, and nobody knows what Bayo read.
2. **Night by the computer's clock.** The computer may be in another country.
3. **"Sent" taken for "arrived".** Only the company knows, and only later.
4. **A second channel for everything.** Then one advert comes as WhatsApp, SMS and email.
5. **Saying no without writing down why.** "Why did I get nothing?" has no answer then.
6. **Asking for the wish too early.** People switch adverts off at night, and get one in the morning.

## Check your understanding
<!-- bite: 186d0b2d-d74a-5b5d-b836-5210e0c0fed1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3ba4a5d8" -->
   It's 23:15 in Lagos on Tuesday, and an hour ago Bayo took his food. When does "How was your food?" go out?

   - [ ] At once
   - [ ] At 07:00 on Tuesday
   - [x] At 07:00 on Wednesday
   - [ ] Never

   <details><summary>Answer</summary>

   It isn't something he waits for, so it waits until the night is over.

   </details>

2. <!-- q: mcq id="01d2f8c8" -->
   At the same time, Ada's order is ready. When does she hear it?

   - [x] At once
   - [ ] At 07:00
   - [ ] At 21:00 the next day
   - [ ] Never

   <details><summary>Answer</summary>

   She's waiting for her food. `AT_ONCE` messages don't look at the clock.

   </details>

3. <!-- q: open id="1e547fae" -->
   Funke's new words were a bad idea. How does she go back, and what happens to the bad version?

   <details><summary>Answer</summary>

   She says "use" for the old version. The bad one stays in the table, but it isn't in use any more.

   </details>

4. <!-- q: open id="958638ce" -->
   Bayo's list is `[SMS, EMAIL]`, and he has a phone. Why does his receipt come as an email?

   <details><summary>Answer</summary>

   There's no text for a receipt as an SMS. So the sender goes on to the next channel on his list.

   </details>

## Check your understanding: repeats and new things
<!-- bite: f1bd8a25-2336-529d-9605-4cbca58256a3 -->

Four more.

5. <!-- q: mcq id="00197e3a" -->
   WhatsApp says "failed" twice for the same message. How many SMS does Bayo get?

   - [ ] None
   - [x] One
   - [ ] Two
   - [ ] One for each channel

   <details><summary>Answer</summary>

   The first answer changes the delivery from `sent` to `failed`. The second one doesn't find a `sent` row any more.

   </details>

6. <!-- q: exact id="58767b19" answer="10" -->
   Ada got adverts on Thursday 3, Saturday 5 and Sunday 6 December, always at noon. She wants more. On which day of December can the next one go out at noon, at the earliest? Write only the number.

   <details><summary>Answer</summary>

   At noon on Thursday 10, the advert of Thursday 3 is exactly seven days old, and doesn't count any more. Two are left, and none is from that day.

   </details>

7. <!-- q: mcq id="e81a28c3" -->
   A company tells us about a message that we can't find. Why do we answer 404, and not 200?

   - [ ] It's more polite
   - [ ] So that the company deletes the message
   - [ ] Because the signature was wrong
   - [x] So that it calls again, when our row may be there

   <details><summary>Answer</summary>

   Its answer can be faster than our commit. If we say 200, it never calls again, and we never hear that the message failed.

   </details>

8. <!-- q: open id="1fba99ee" -->
   Bayo's order is ready, but the app is away, so we can't ask for his number. What happens to the message, and to all the others?

   <details><summary>Answer</summary>

   It stays `waiting` and gets a time one minute later. The others go past it, but they need the app, too. When the app is back, they all go out.

   </details>

## Practice
<!-- bite: 49f06a0b-eb47-5781-9aea-69a97f1d2046 -->

1. In `Sender`, take away `SKIP LOCKED`. Which test fails, and why?
2. Write a version of the SMS for `RECEIPT`. What do people get who have a phone and never told us what they like? Careful: with a `₦` in it, an SMS has only 70 letters, not 160.
3. Before we believe a phone number, send a code to it. The number counts only when the customer types the code in. Where do you keep the code, and for how long?
4. Some companies never answer. Give a `READY` message another channel if we've heard nothing for ten minutes. What's bad about that?
5. `messages` grows for ever. What may you delete after a month, and what do the limits and the keys still need?

**Done when** new words go out without a restart, a question at night waits until 07:00, the fourth advert in a week is refused with `advert-limit`, and a failed WhatsApp brings exactly one SMS.

## Before moving on
<!-- bite: 3aaed80c-0761-58e6-9b95-d7b320c5c1aa -->

Mama Put has an office for messages now. Funke owns the words, the customers own their channels, and the night is quiet. And for each message, we can say what became of it.

This all hangs on one stream in Redis. We counted the tries ourselves, we took over stuck messages ourselves, and we built a place for broken ones ourselves. There are programs that do nothing but this.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/067-message-brokers-1|Message Brokers 1]]. What RabbitMQ does for you.

## Related
<!-- bite: d6cf82be-8cb6-5b7a-b6fe-1220443a0f21 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/065-splitting-out-a-microservice-3|Previous: Splitting Out a Microservice 3]]
- [[backend/16-build-real-systems/03-a-notification-platform/index|A Notification Platform]]: the same thing without a framework
- [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]]: signatures
- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]: `SKIP LOCKED`

## About this lesson
<!-- bite: 2486d202-24b5-4c13-bea9-2f37fd4ff60b -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey. All tests and the checks against the running programs pass. We broke 39 rules on purpose. One slipped through at first: with the night of UTC, no test failed, because the tests took their time zone from our own code. Now each broken rule is noticed. We moved real rows over from the old program, killed a copy in the middle of its work, and stopped the app while receipts were waiting. Not tried: real companies for email, SMS and WhatsApp, and their real delivery receipts.
- **Level:** Advanced. Lesson 66, part 4 of 4 on splitting out a microservice, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers texts with versions, channels for each customer, quiet hours, limits for adverts, delivery receipts, and another channel if one fails.
