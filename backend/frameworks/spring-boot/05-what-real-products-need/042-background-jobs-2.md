---
id: f5cca3d9-5f49-46dc-81b3-8959c3106fa5
---

# Background Jobs and Queues 2: Using Jobs Safely

**A job is safe when it can come late, run twice or run after the world has changed, and still do no harm.**

## Before you start
<!-- bite: 0dfc86f0-20de-402f-a0f2-47f78410b53c -->

You should have the queue and the worker from [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]].

After this lesson you will be able to:

1. Write down a job that should run in an hour.
2. Make a job for every hour, exactly one, even with five workers.
3. Do heavy work, like making photos smaller, without hurting the shop.
4. See at a glance if the queue is stuck.

## What using a job safely means
<!-- bite: c26c1d22-8f7a-47ed-ae05-fa66a0cebaf6 -->

A receipt goes out a second after the payment. In a second, not much changes. But a job that waits for an hour wakes up in a different world. The order may be cancelled. The dish may have a new photo.

So such a job carries no orders like "send this email". It carries a question: "Is it still right to do this?" It looks into the database first, and then decides.

## Where we stopped
<!-- bite: 13e63018-7ddc-4ddb-887f-10f7756c7a20 -->

The worker sends receipts and webhooks. Three things are still open:

1. Mama would like to ask her guests how the food was.
2. Photos from a phone are far too big for the menu.
3. If a webhook from Paystack gets lost and Ada never comes back, nobody asks about her payment.

## Terms used in this lesson
<!-- bite: a45b1a17-e7eb-4925-8081-d2d5695db83b -->

1. **Delayed job**: A job that nobody may take before a certain time.
2. **Planner**: A piece of code that writes down jobs because the clock says so.
3. **Backlog**: Jobs that should have run already.
4. **Decompression bomb**: A small file that becomes gigantic when you open it.

## Step 1: three new kinds
<!-- bite: 600a3aa8-89c8-46d8-90ad-810b4efc441e -->

In `JobKind`:

```java
    SEND_WEBHOOK("send-webhook", 10, 15),
    ASK_FOR_REVIEW("ask-for-review", 5, 5),
    SHRINK_PHOTO("shrink-photo", 1, 3),       // hard work for the processor, so one at a time
    CHECK_PAYMENTS("check-payments", 1, 3);
```

Look at the first number. Sending an email is mostly waiting, so five at once are fine. Making a photo smaller keeps the processor busy, and needs a lot of memory. Five at once would only get in each other's way.

## Step 2: in an hour
<!-- bite: 199721cb-f2d1-4254-ab34-6bad5d55ea70 -->

When an order is `collected`, we write down a job for later. `OrdersService` gets a `JobsStore` as its last argument, and `changeStatus` learns one more thing, right after the part about `ready`:

```java
            if ("collected".equals(status)) {
                jobs.add(JobKind.ASK_FOR_REVIEW, String.valueOf(orderId), Duration.ofHours(1));
            }
```

(`OrdersServiceTest` and `OrderOwnershipTest` need one more `null`.)

There's no timer anywhere that counts an hour. The row just has a `run_at` in the future, and no worker takes it before that. You can restart everything in between.

`orders/ReviewJob.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Mailer;
import org.springframework.stereotype.Component;

@Component
public class ReviewJob implements JobHandler {

    private final OrdersRepository orders;
    private final UsersRepository users;
    private final Mailer mailer;

    public ReviewJob(OrdersRepository orders, UsersRepository users, Mailer mailer) {
        this.orders = orders;
        this.users = users;
        this.mailer = mailer;
    }

    @Override
    public JobKind kind() {
        return JobKind.ASK_FOR_REVIEW;
    }

    @Override
    public void run(String orderId) {
        Order order = orders.findById(Long.parseLong(orderId)).orElseThrow();
        if (order.customerId() == null || !order.status().equals("collected")) {
            return;   // an hour is long: maybe the cook tapped the wrong order, and changed it back
        }
        User customer = users.findById(order.customerId()).orElseThrow();
        mailer.send(customer.email(), "How was your food?",
                "Hello " + customer.name() + ", tell Mama how order " + order.id() + " was.");
    }
}
```

If all workers are off for a night, this email comes in the morning. Late is fine here. It wouldn't be fine for "your food is ready". For a job like that, look at the time inside the handler, and do nothing if it's too late.

If this job runs twice, Ada gets two emails. We don't write down that it was sent, because it's only a friendly question. For a receipt we did. You decide each time how bad "twice" is.

## Seeing a delayed job
<!-- bite: 75cb058c-4b42-448d-96d6-173a35fcd014 -->

![An order is collected at 13:00. In the same transaction a job is written down with run_at 14:00. Until then no worker can take it, and restarting changes nothing. At 14:00 a worker takes it, checks that the order is still collected, and sends the email.](../../../images/sb7-delayed.svg)

## Step 3: photos on a diet
<!-- bite: 6abe023c-c75f-489b-85cd-9acc27c185b3 -->

A phone makes photos of 4000 by 3000 dots. The menu shows them as wide as your hand. Every guest downloads megabytes for nothing.

The upload stays quick. It saves the big photo, shows it, and writes down a job. In `PhotoService`, which gets a `JobsStore`:

```java
    @Transactional
    public Dish setPhoto(long dishId, byte[] photo) {
        if (menuRepository.findById(dishId).isEmpty()) {
            throw new DishNotFoundException(dishId);   // before we save anything
        }
        String name = storage.save(photo, realType(photo));
        Dish dish = menuRepository.setPhoto(dishId, name)
                .orElseThrow(() -> new DishNotFoundException(dishId));
        jobs.add(JobKind.SHRINK_PHOTO, name, Duration.ZERO);
        return dish;
    }
```

`@Transactional` does the same as our `Transactions` helper: the dish and the job are saved together, or neither.

`PhotoStorage` can only save so far. Add:

```java
    public byte[] read(String name) throws IOException {
        return Files.readAllBytes(folder.resolve(name));
    }
```

`menu/PhotoJob.java`:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.Optional;
import org.springframework.stereotype.Component;

@Component
public class PhotoJob implements JobHandler {

    private final PhotoStorage storage;
    private final MenuRepository menuRepository;

    public PhotoJob(PhotoStorage storage, MenuRepository menuRepository) {
        this.storage = storage;
        this.menuRepository = menuRepository;
    }

    @Override
    public JobKind kind() {
        return JobKind.SHRINK_PHOTO;
    }

    @Override
    public void run(String photo) {
        Optional<byte[]> small;
        try {
            small = PhotoShrinker.shrink(storage.read(photo));
        } catch (IOException ex) {
            throw new UncheckedIOException(ex);
        }
        if (small.isPresent()) {
            // Twice? Then the first small one is a file that nobody shows.
            menuRepository.swapPhoto(photo, storage.save(small.get(), "jpg"));
        }
    }
}
```

The worker and the app must see the same folder. On one computer they do. With several, the photos need a shared place, and that's a later lesson.

## Step 3: a newer photo wins
<!-- bite: b377772d-e985-494f-94d7-b60190dcfed1 -->

While the job works, Mama may upload a better photo. If the job then wrote "photo = the small one", her new photo would be gone. So it says which photo it means to replace. In `PgMenuRepository`:

```java
    @Override
    public void swapPhoto(String oldPhoto, String newPhoto) {
        jdbc.update("UPDATE dishes SET photo = :new WHERE photo = :old", Map.of("new", newPhoto, "old", oldPhoto));
    }
```

If no dish shows the old photo any more, nothing happens. This also makes a second run harmless. Add the method to `MenuRepository`, and the twin in memory:

```java
    public synchronized void swapPhoto(String oldPhoto, String newPhoto) {
        List.copyOf(dishes).stream().filter(dish -> oldPhoto.equals(dish.photo()))
                .forEach(dish -> setPhoto(dish.id(), newPhoto));
    }
```

`FakeMenuRepository` in `OrdersServiceTest` needs it too. It may just throw, like its other methods.

## Step 4: opening a stranger's picture
<!-- bite: 92e81103-82ab-4ca0-9a64-1e7e05795b8f -->

`menu/PhotoShrinker.java`:

```java
package com.mamaput.mamaput.menu;

import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.Iterator;
import java.util.Optional;
import javax.imageio.ImageIO;
import javax.imageio.ImageReader;
import javax.imageio.stream.ImageInputStream;

/** Makes a big photo small enough for a phone. */
final class PhotoShrinker {

    static final int LONGEST_SIDE = 1024;
    static final long MOST_PIXELS = 25_000_000;   // about 100 MB of memory, once it's unpacked

    private PhotoShrinker() {
    }

    /** The smaller photo as a JPEG. Empty if we can't read it, or if it's small already. */
    static Optional<byte[]> shrink(byte[] photo) throws IOException {
        try (ImageInputStream input = ImageIO.createImageInputStream(new ByteArrayInputStream(photo))) {
            Iterator<ImageReader> readers = ImageIO.getImageReaders(input);
            if (!readers.hasNext()) {
                return Optional.empty();   // WebP: Java can't open it by itself
            }
            ImageReader reader = readers.next();
            try {
                reader.setInput(input);
                long width = reader.getWidth(0);   // this only reads the beginning of the file
                long height = reader.getHeight(0);
                if (width * height > MOST_PIXELS || Math.max(width, height) <= LONGEST_SIDE) {
                    return Optional.empty();
                }
                return Optional.of(draw(reader.read(0), quarterTurns(photo)));
            } finally {
                reader.dispose();
            }
        }
    }

    private static byte[] draw(BufferedImage big, int turns) throws IOException {
        double scale = (double) LONGEST_SIDE / Math.max(big.getWidth(), big.getHeight());
        double width = big.getWidth() * scale;
        double height = big.getHeight() * scale;
        boolean onItsSide = turns % 2 == 1;
        BufferedImage small = new BufferedImage((int) Math.max(1, onItsSide ? height : width),
                (int) Math.max(1, onItsSide ? width : height), BufferedImage.TYPE_INT_RGB);
        Graphics2D pen = small.createGraphics();
        pen.setColor(Color.WHITE);   // see-through parts of a PNG would turn black
        pen.fillRect(0, 0, small.getWidth(), small.getHeight());
        pen.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
        AffineTransform place = AffineTransform.getTranslateInstance(small.getWidth() / 2.0, small.getHeight() / 2.0);
        place.quadrantRotate(turns);
        place.scale(scale, scale);
        place.translate(-big.getWidth() / 2.0, -big.getHeight() / 2.0);
        pen.drawImage(big, place, null);
        pen.dispose();
        ByteArrayOutputStream jpeg = new ByteArrayOutputStream();
        ImageIO.write(small, "jpg", jpeg);
        return jpeg.toByteArray();
    }

    /**
     * Phones often save a photo lying on its side, with a note inside the file: "turn me".
     * Our small copy has no such note, so we turn it ourselves. Returns how many quarter turns to the right.
     */
    static int quarterTurns(byte[] photo) {
        String start = new String(photo, 0, Math.min(photo.length, 65_536), StandardCharsets.ISO_8859_1);
        int note = start.indexOf("Exif\0\0") + 6;
        if (note < 6 || note + 8 > start.length()) {
            return 0;
        }
        ByteBuffer exif = ByteBuffer.wrap(photo, note, start.length() - note).slice();
        exif.order(start.startsWith("II", note) ? ByteOrder.LITTLE_ENDIAN : ByteOrder.BIG_ENDIAN);
        try {
            int list = exif.getInt(4);
            for (int i = 0; i < exif.getShort(list); i++) {
                int entry = list + 2 + i * 12;
                if (exif.getShort(entry) == 0x0112) {   // the number of the note about turning
                    return switch (exif.getShort(entry + 8)) {
                        case 6 -> 1;
                        case 3 -> 2;
                        case 8 -> 3;
                        default -> 0;
                    };
                }
            }
        } catch (IndexOutOfBoundsException ex) {
            return 0;   // the notes are broken, so we don't believe them
        }
        return 0;
    }
}
```

**The bomb.** Our limit from [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2]] checks how big the *file* is. But a picture of 50,000 by 50,000 white dots fits in a tiny file, and needs 10 GB when it's opened. So we first read only the size, from the beginning of the file. Too many dots, and we don't open it.

**The photo on its side.** Many phones save the photo as the sensor sees it, and add a note: "turn me a quarter". Our small copy doesn't have that note, so without `quarterTurns` the jollof would stand on its edge. This is the hardest code of the lesson. If you like, take it as it is.

**What stays big.** Java can't open WebP by itself, so those photos stay as they are. Everything in the menu still works. It's just heavier.

The note has one good side: it often also says *where* the photo was taken. The small copy doesn't carry that any more. The big original stays in the folder, though.

## Step 5: every hour, once
<!-- bite: 5c4d033d-b5b5-43c8-9449-01e5572d34ba -->

`jobs/Planner.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Clock;
import java.time.Duration;
import java.time.temporal.ChronoUnit;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Writes down the jobs that nobody asks for, because the clock does. */
@Component
@Profile("worker")
public class Planner {

    private final JobsStore store;
    private final Clock clock;

    public Planner(JobsStore store, Clock clock) {
        this.store = store;
        this.clock = clock;
    }

    /** Every minute, in every worker. The job is named after the hour, so each hour has one. */
    @Scheduled(fixedRate = 60_000)
    public void plan() {
        String hour = clock.instant().truncatedTo(ChronoUnit.HOURS).toString();   // 2026-12-24T10:00:00Z
        store.add(JobKind.CHECK_PAYMENTS, hour, Duration.ZERO);
    }
}
```

Every worker does this every minute. So at 14:00, 14:01, 14:02… they all write down "check-payments, 14:00". And because `(kind, about)` is unique, only the very first one counts.

That's the whole trick: **give the job the name of its hour**. We don't need to choose a boss among the workers. And if the one that planned it dies, any other can do the job.

## Seeing the planner
<!-- bite: 109f16a5-20c7-483a-9bc4-f9be4641d153 -->

![Three workers look at the clock every minute and all write down check-payments for 14:00. The database keeps the first and ignores the others, because kind and about are unique. One worker takes the job and asks Paystack about every payment that is still open.](../../../images/sb7-sweeper.svg)

## Step 5: asking about forgotten payments
<!-- bite: 818176ac-6b9a-416a-ac9d-87042a0f8526 -->

Which ones do we ask about? In `PaymentsRepository`:

```java
    /** Started 15 minutes to a day ago, and not paid yet. At most 100, the oldest first. */
    List<Payment> unfinished();
```

and in `PgPaymentsRepository`:

```java
    @Override
    public List<Payment> unfinished() {
        return jdbc.query("SELECT " + COLUMNS + " FROM payments WHERE status <> 'succeeded' "
                + "AND created_at BETWEEN now() - interval '1 day' AND now() - interval '15 minutes' "
                + "ORDER BY id LIMIT 100", (rs, rowNum) -> toPayment(rs));
    }
```

The twin in memory gives back all that didn't succeed.

`payments/CheckPaymentsJob.java`:

```java
package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** The safety net under Paystack's webhooks: asks about every payment that we've heard nothing of. */
@Component
public class CheckPaymentsJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(CheckPaymentsJob.class);

    private final PaymentsRepository payments;
    private final PaymentsService service;
    private final PaymentProvider provider;

    public CheckPaymentsJob(PaymentsRepository payments, PaymentsService service, PaymentProvider provider) {
        this.payments = payments;
        this.service = service;
        this.provider = provider;
    }

    @Override
    public JobKind kind() {
        return JobKind.CHECK_PAYMENTS;
    }

    @Override
    public void run(String hour) {
        int found = 0;
        int noAnswer = 0;
        for (Payment payment : payments.unfinished()) {
            try {
                if (service.settle(payment.reference(), provider.verify(payment.reference())) == Outcome.PAID) {
                    found++;
                }
            } catch (PaymentCompanyException ex) {
                if (++noAnswer == 5) {
                    throw ex;   // Paystack is down, so asking about the others is no use. Try all this again later.
                }
            }
        }
        LOG.info("checked payments: {} were paid and we didn't know", found);
    }
}
```

It counts nothing itself. It asks, and gives the answer to `settle`, the one place for that. So it doesn't matter if the webhook comes in the same second.

One payment that gets no answer doesn't stop the others. But if Paystack doesn't answer five times, it's probably down. Then the job fails, and the worker tries again later.

**The limit of 100** has a price. If more than 100 people start to pay and stop, on the same day, the newest ones wait. For Mama that's plenty.

## Step 6: watching the queue
<!-- bite: 090dba27-18b1-4f5a-bf74-1afcad760df0 -->

If nobody starts the worker, nothing looks broken. Customers order and pay, and only the emails are missing. So Mama's helpers need to see it.

`jobs/QueueCount.java`:

```java
package com.mamaput.mamaput.jobs;

/** lateSeconds: how long the oldest of them has been due. 0 if none is late. */
public record QueueCount(String kind, String status, long count, long lateSeconds) {
}
```

In `JobsStore`, add `List<QueueCount> counts();`. In `PgJobsStore`:

```java
    @Override
    public List<QueueCount> counts() {
        return jdbc.query("""
                SELECT kind, status, count(*) AS count,
                       coalesce(max(extract(epoch FROM now() - run_at)) FILTER (WHERE status = 'waiting'), 0) AS late
                FROM jobs GROUP BY kind, status ORDER BY kind, status""",
                (rs, rowNum) -> new QueueCount(rs.getString("kind"), rs.getString("status"),
                        rs.getLong("count"), Math.max(0, rs.getLong("late"))));
    }
```

The twin in memory groups its rows the same way:

```java
    @Override
    public synchronized List<QueueCount> counts() {
        Map<String, List<Row>> groups = rows.stream()
                .collect(Collectors.groupingBy(row -> row.job.kind().wire() + " " + row.status, TreeMap::new, Collectors.toList()));
        return groups.values().stream().map(group -> {
            Row first = group.get(0);
            long late = !first.status.equals("waiting") ? 0 : group.stream()
                    .mapToLong(row -> Duration.between(row.runAt, clock.instant()).toSeconds()).max().orElse(0);
            return new QueueCount(first.job.kind().wire(), first.status, group.size(), Math.max(0, late));
        }).toList();
    }
```

`Action` gets `JOBS_READ("jobs:read")`, and in `Policy` it stands with the other rights of the staff:

```java
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL, JOBS_READ -> isStaff(actor);
```

`jobs/QueuesController.java`:

```java
package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
public class QueuesController {

    private final JobsStore store;

    public QueuesController(JobsStore store) {
        this.store = store;
    }

    @Operation(summary = "How many jobs wait, run, are done or failed")
    @GetMapping("/admin/queues")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<QueueCount>> queues() {
        return new Envelope<>(store.counts(), null);
    }
}
```

Look at `lateSeconds` first, not at `count`. A thousand jobs that wait for tomorrow are fine. One job that's an hour late means that no worker is running, or that it can't keep up. And `failed` should always be 0.

## Step 7: the tests
<!-- bite: 2f003ee0-9c2f-43d4-b568-dc05dd352b9e -->

`menu/PhotoJobTest.java` paints its own pictures, and builds a small bomb:

```java
package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.zip.CRC32;
import javax.imageio.ImageIO;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class PhotoJobTest {

    private static final int RED = 0xFF0000;

    @TempDir
    Path folder;

    private final InMemoryMenuRepository menu = new InMemoryMenuRepository();
    private PhotoStorage storage;
    private PhotoJob job;

    @BeforeEach
    void setUp() {
        storage = new PhotoStorage(folder);
        job = new PhotoJob(storage, menu);
    }

    /** White, with a red half on the left. */
    private static byte[] picture(int width, int height, String type) throws IOException {
        BufferedImage image = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
        for (int x = 0; x < width; x++) {
            for (int y = 0; y < height; y++) {
                image.setRGB(x, y, x < width / 2 ? RED : 0xFFFFFF);
            }
        }
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        ImageIO.write(image, type, bytes);
        return bytes.toByteArray();
    }

    /** The same photo, with a phone's note in it: "turn me a quarter to the right". */
    private static byte[] withTurnNote(byte[] jpeg) {
        byte[] note = "Exif\0\0MM\0*\0\0\0\10\0\1\1\22\0\3\0\0\0\1\0\6\0\0\0\0\0\0".getBytes(StandardCharsets.ISO_8859_1);
        return ByteBuffer.allocate(jpeg.length + note.length + 4).put(jpeg, 0, 2)
                .putShort((short) 0xFFE1).putShort((short) (note.length + 2)).put(note)
                .put(jpeg, 2, jpeg.length - 2).array();
    }

    private BufferedImage shown() throws IOException {
        return ImageIO.read(folder.resolve(menu.findById(1).orElseThrow().photo()).toFile());
    }

    private static boolean isRed(int color) {
        return (color >> 16 & 255) > 200 && (color & 255) < 60;
    }

    @Test
    void aBigPhotoBecomesASmallOne() throws IOException {
        String big = storage.save(picture(3000, 1500, "png"), "png");
        menu.setPhoto(1, big);
        job.run(big);
        assertEquals(1024, shown().getWidth());
        assertEquals(512, shown().getHeight());
        assertTrue(isRed(shown().getRGB(100, 256)));
        assertTrue(menu.findById(1).orElseThrow().photo().endsWith(".jpg"));
    }

    @Test
    void aPhotoOnItsSideIsTurned() throws IOException {
        String big = storage.save(withTurnNote(picture(2000, 1000, "jpg")), "jpg");
        menu.setPhoto(1, big);
        job.run(big);
        assertEquals(512, shown().getWidth());
        assertEquals(1024, shown().getHeight());
        assertTrue(isRed(shown().getRGB(256, 100)));    // the left half is on top now
        assertTrue(!isRed(shown().getRGB(256, 900)));
    }

    @Test
    void aNewerPhotoStays() throws IOException {
        String first = storage.save(picture(2000, 1000, "png"), "png");
        menu.setPhoto(1, "newer.png");
        job.run(first);
        assertEquals("newer.png", menu.findById(1).orElseThrow().photo());
        assertNotEquals("newer.png", first);
    }

    @Test
    void smallStrangeAndEnormousPhotosStayAsTheyAre() throws IOException {
        assertTrue(PhotoShrinker.shrink(picture(1024, 1000, "png")).isEmpty());
        assertTrue(PhotoShrinker.shrink("RIFF1234WEBPVP8 ".getBytes(StandardCharsets.ISO_8859_1)).isEmpty());
        assertTrue(PhotoShrinker.shrink(bomb()).isEmpty());
    }

    /** A tiny PNG that says: "I'm 50,000 pixels wide and 50,000 high." Unpacked, that's 10 GB. */
    private static byte[] bomb() {
        ByteBuffer header = ByteBuffer.allocate(17).put("IHDR".getBytes(StandardCharsets.US_ASCII))
                .putInt(50_000).putInt(50_000).put(new byte[] {8, 6, 0, 0, 0});
        CRC32 check = new CRC32();
        check.update(header.array());
        return ByteBuffer.allocate(45).put(new byte[] {(byte) 0x89, 'P', 'N', 'G', '\r', '\n', 0x1A, '\n'})
                .putInt(13).put(header.array()).putInt((int) check.getValue())
                .putInt(0).put("IDAT".getBytes(StandardCharsets.US_ASCII)).putInt(0x35AF061E).array();
    }
}
```

`jobs/LaterJobsTest.java` lets two hours pass in no time:

```java
package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.util.List;
import org.junit.jupiter.api.Test;

class LaterJobsTest {

    private final FakeClock clock = new FakeClock();   // it starts at 12:00
    private final InMemoryJobsStore store = new InMemoryJobsStore(clock);

    @Test
    void aJobForLaterWaitsForItsTime() {
        store.add(JobKind.ASK_FOR_REVIEW, "42", Duration.ofHours(1));
        clock.forward(Duration.ofMinutes(59));
        assertTrue(store.claim(JobKind.ASK_FOR_REVIEW, 1).isEmpty());
        clock.forward(Duration.ofMinutes(1));
        assertEquals("42", store.claim(JobKind.ASK_FOR_REVIEW, 1).get(0).about());
    }

    @Test
    void threePlannersMakeOneJobAnHour() {
        List<Planner> planners = List.of(new Planner(store, clock), new Planner(store, clock), new Planner(store, clock));
        for (int minute = 0; minute < 120; minute++) {
            planners.forEach(Planner::plan);
            clock.forward(Duration.ofMinutes(1));
        }
        assertEquals(List.of("2026-01-01T12:00:00Z", "2026-01-01T13:00:00Z"),
                store.claim(JobKind.CHECK_PAYMENTS, 100).stream().map(Job::about).toList());
    }

    @Test
    void theCountsSayHowLateWeAre() {
        store.add(JobKind.SEND_RECEIPT, "1", Duration.ZERO);
        store.add(JobKind.SEND_RECEIPT, "2", Duration.ofHours(9));
        clock.forward(Duration.ofMinutes(5));
        assertEquals(List.of(new QueueCount("send-receipt", "waiting", 2, 300)), store.counts());
    }
}
```

`payments/CheckPaymentsJobTest.java`:

```java
package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.Test;

class CheckPaymentsJobTest {

    private static final SeenPayment PAID = new SeenPayment("success", 100_000, "NGN");

    private final InMemoryPaymentsRepository payments = new InMemoryPaymentsRepository();
    private final PaymentsService service = mock(PaymentsService.class);
    private final PaymentProvider provider = mock(PaymentProvider.class);
    private final CheckPaymentsJob job = new CheckPaymentsJob(payments, service, provider);

    private void startPayments(int count) {
        for (int i = 1; i <= count; i++) {
            payments.create(i, "mp-" + i, 100_000);
        }
    }

    @Test
    void oneSilentAnswerDoesNotStopTheOthers() {
        startPayments(3);
        when(provider.verify(anyString())).thenReturn(PAID);
        when(provider.verify("mp-2")).thenThrow(new PaymentCompanyException());
        job.run("this hour");
        verify(service).settle("mp-1", PAID);
        verify(service).settle("mp-3", PAID);
        verify(service, times(2)).settle(any(), any());
    }

    @Test
    void stopsAskingWhenPaystackIsDown() {
        startPayments(100);
        when(provider.verify(anyString())).thenThrow(new PaymentCompanyException());
        assertThrows(PaymentCompanyException.class, () -> job.run("this hour"));
        verify(provider, times(5)).verify(anyString());
        verify(service, never()).settle(any(), any());
        assertEquals(100, payments.unfinished().size());
    }
}
```

In `PhotoServiceTest`, the service needs a store now. Give it this, and check that the job was written down:

```java
    private final InMemoryJobsStore jobs = new InMemoryJobsStore(Clock.systemUTC());
```

```java
        assertEquals(dish.photo(), jobs.claim(JobKind.SHRINK_PHOTO, 1).get(0).about());
```

One new route makes 43, in `RouteAuditTest` (under `Action.JOBS_READ`) and `OpenApiContractTest`. And in `PermissionsTableTest`:

```text
            GET    /admin/queues               | 401    | 403      | in    | in
```

## Trying it
<!-- bite: 57493efa-44e2-4e12-bb52-1275025fce64 -->

We uploaded a photo of 4000 by 3000 dots, and paid for an order with the fake on `silent`. We set the payment's time back by 20 minutes. We also made seven payments that Paystack has never heard of. No worker was running, so `GET /admin/queues` said:

```json
{"data":[{"kind":"shrink-photo","status":"waiting","count":1,"lateSeconds":1}]}
```

Then we started the worker:

| Job | What came of it |
|---|---|
| `shrink-photo` | 1,385,973 bytes became 86,746, and 4000 × 3000 became 1024 × 768 |
| `check-payments` | `checked payments: 1 were paid and we didn't know` |
| `send-receipt` | came right after, because `settle` wrote it down |
| `ask-for-review` | after `collected`, it waited with 3600 seconds to go |

We didn't sit there for an hour. We set `run_at` to now, and the email came: `Hello Ada, tell Mama how order 1 was.`

Ada herself gets 403 for `/admin/queues`.

## The Java in this lesson
<!-- bite: b154bc84-8123-4b96-b21c-4e62bd79ac85 -->

1. **`ImageIO`** and **`BufferedImage`**: Java's own tools for pictures. A `BufferedImage` holds every dot in memory.
2. **`Graphics2D`**: A pen that draws into a picture. We use it to draw the big one into the small one.
3. **`Optional<byte[]>`**: "Maybe a smaller photo." Empty means: leave it as it is.
4. **`ByteBuffer`**: Reads numbers out of raw bytes.
5. **`truncatedTo(ChronoUnit.HOURS)`**: Cuts off the minutes and seconds.
6. **`@Scheduled(fixedRate = 60_000)`**: Every minute, and the first time right after the start.

## Your project so far
<!-- bite: d14e0a3e-7a10-4c29-8614-4308c6bc6dd6 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── jobs/
│   │   ├── Planner.java                      ← NEW
│   │   ├── QueuesController.java · QueueCount.java   ← NEW
│   │   └── JobKind.java · JobsStore.java · Pg… · InMemory…
│   ├── menu/PhotoJob.java · PhotoShrinker.java       ← NEW
│   ├── orders/ReviewJob.java                 ← NEW
│   ├── payments/CheckPaymentsJob.java        ← NEW
│   └── auth/Action.java · Policy.java        ← + jobs:read
└── test/java/com/mamaput/mamaput/
    ├── jobs/LaterJobsTest.java               ← NEW
    ├── menu/PhotoJobTest.java                ← NEW
    └── payments/CheckPaymentsJobTest.java    ← NEW
```

## Common pitfalls
<!-- bite: 69e29b8e-311a-4b8e-9146-ad709cadd55b -->

1. **`Thread.sleep` for an hour.** A restart, and the hour is gone, and so is the email.
2. **Doing what was right an hour ago.** Look again before you act.
3. **Overwriting what's newer.** Say which old value you mean to replace.
4. **Checking only the size of the file.** What counts is how big it gets when it's opened.
5. **A timer in every worker that does the work itself.** With three workers, everything happens three times. Let the timers write jobs, with the hour as the name.
6. **A queue that nobody looks at.** It can be stuck for weeks.

## Check your understanding
<!-- bite: 9e1642c9-15a3-43fc-9058-b5a1ba5e17d7 -->

Try each one before you open the answer.

1. <!-- q: open id="bf1f8131" -->
   A question about the food should go out an hour after the order was collected. All workers are off during that hour. What happens?

   <details><summary>Answer</summary>

   The row waits in the database. As soon as a worker is back, it sees that `run_at` has passed, and sends the email. It's late, but not lost.

   </details>

2. <!-- q: mcq id="486e9b2f" -->
   The hourly check finds that a payment succeeded. In the same second, Paystack's webhook arrives after all. How many receipts does Ada get?

   - [x] One. Both go through `settle`, and only the first one changes the payment
   - [ ] Two, one from each
   - [ ] None, because they block each other
   - [ ] That depends on which was faster

   <details><summary>Answer</summary>

   Only the one that changes the row to `succeeded` writes the receipt job down. The other one stops.

   </details>

3. <!-- q: open id="9e03785b" -->
   The worker makes Monday's photo of the jollof smaller. Meanwhile Mama uploads a new one. Why isn't hers overwritten?

   <details><summary>Answer</summary>

   The `UPDATE` only touches a dish that still shows Monday's big photo. The dish shows the new one by now, so nothing changes. The new photo has a job of its own.

   </details>

4. <!-- q: mcq id="da1dbe95" -->
   `/admin/queues` shows 300 jobs `send-receipt`, `waiting`, with `lateSeconds` 5400. What's the most likely reason?

   - [x] No worker is running
   - [ ] The receipts are planned for tomorrow
   - [ ] Everything is fine, 300 is a normal number
   - [ ] The customers have no email address

   <details><summary>Answer</summary>

   Receipts are due at once, and the oldest has waited for an hour and a half. Jobs that fail would wait too, but they'd have tries and errors, so look into the worker's log next.

   </details>

5. <!-- q: open id="af510176" -->
   Why do we read the width and height of a photo before we open it, although we already limit the size of the file?

   <details><summary>Answer</summary>

   A small file can hold a gigantic picture. Opened, it needs 4 bytes for every dot, and that can be more memory than the worker has.

   </details>

6. <!-- q: exact id="eb6808ea" answer="1" accept="one" -->
   Five workers run the planner every minute. How many jobs `check-payments` are there for the hour of 14:00?

   <details><summary>Answer</summary>

   1. They all use the same name for it, and the database keeps only the first.

   </details>

## Practice
<!-- bite: 3728292a-bc2c-44c2-82fd-d3adb6fbdc37 -->

1. Upload a photo from your phone, held upright. Is it upright in the menu after the job? How much smaller is the file?
2. After the job, the big photo stays in the folder, and nobody shows it. Write a job that deletes it a day later. Why not right away?
3. Pay with the fake on `silent`, set the payment's `created_at` back by 20 minutes in the database, and delete this hour's `check-payments` job. Watch what the planner does.

**Done when** your own photo gets small and stays upright, a lost webhook is found without anybody asking, and `/admin/queues` shows it when you stop the worker.

## Before moving on
<!-- bite: 8aba9caf-3717-48fd-8e85-d1a47a5cf411 -->

Jobs can wait for an hour, or come back every hour. If the workers sleep through an hour, that's fine for the payments: the next check covers a whole day.

But Mama also wants a summary of each day in the morning. If the workers are off on Tuesday, then Wednesday's summary doesn't replace Tuesday's.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. A timetable that knows which days it missed.

## Related
<!-- bite: 588a8be3-56ef-4fdb-a733-84569daf14e0 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Previous: Background Jobs 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]]: `settle`, which the hourly check uses
- [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2]]: the limits for uploads

## About this lesson
<!-- bite: b51f148e-d100-47a4-aa93-c1d17190d1b3 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass, and the app and the worker ran as two programs for the table under "Trying it". The turned photo and the bomb were made by the test, so no photo from a real phone was tried. No real email was sent, and the real Paystack was never called. We broke it on purpose five times (a newer photo is overwritten, the bomb is opened, the turn is ignored, one silent answer stops the check, a job for each minute), and the tests noticed each one.
- **Level:** Advanced. Lesson 42, part 2 of 3 on background jobs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers delayed jobs, one job per hour with many workers, heavy work with pictures, and a page that shows a stuck queue.
