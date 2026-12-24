---
id: 62405d33-1750-4fae-87c2-65cfe7c82267
---

# Security 2: Limits, Uploads and the Boring Things

**Every limit you don't choose yourself is a limit an attacker gets to find.**

## Before you start
<!-- bite: 06350dd2-b036-4964-a3e8-614c1252d154 -->

You should have the headers and rate limits from [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]].

After this lesson you will be able to:

1. Limit how big a request may be, and how long we wait for it.
2. Take a photo from outside safely: ask who it is first, then check what the file really is.
3. Name the boring habits that stop most attacks.

## What a limit is
<!-- bite: 2433e25d-2c17-469a-91d0-4380113641b0 -->

A supplier comes to Mama Put with a sack. "It's rice," he says. Mama doesn't just take it. Is he a supplier she knows? Does the sack fit in her store? Then she opens it and looks, because a label costs nothing to write.

Our API has to do the same with everything that comes in. Who is sending it? How big is it? And is it really what it says it is?

This is part 2 of 2 on security. At the end, every dish can have a photo.

## Where we stopped
<!-- bite: 666a6161-7932-4d67-bea6-9cca67964a1f -->

Part 1 limited how *many* requests somebody may send. But one request can be enough, if it's big. We sent 20 logins at once to the app from part 1. In each one, the "email" was 18 MB long. This is what the log said, again and again:

```text
Handler dispatch failed: java.lang.OutOfMemoryError: Java heap space
```

Twenty requests are nothing for our rate limit. While the app was choking on them, everybody else's requests could fail too.

## Terms used in this lesson
<!-- bite: c22e7da2-7396-4e07-8676-e6d8ecc97113 -->

1. **Body**: This is the part of a request that carries the data, after the headers.
2. **Multipart**: This is the format for sending files (`multipart/form-data`). The body is cut into parts, and each file is one part.
3. **Magic bytes**: These are the first few bytes of a file, which show what kind of file it is. Every JPEG starts with `FF D8 FF`, whatever its name says.

## Step 1: a limit for the body
<!-- bite: fdb5b39a-0198-44cf-9cee-e9aa883534ac -->

Spring Boot has a setting for the size of uploaded files. For a JSON body it has none. Didn't we limit the email to 254 characters? Yes, but that check runs after the whole body has been read into memory. By then it's too late.

So we count while we read. `shared/BodyLimitFilter.java`:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

/** Reads the body once, up to a limit, and keeps it, so that everybody after us can read it again. */
@Component
@Order(6)
public class BodyLimitFilter extends OncePerRequestFilter {

    static final int MOST_BYTES = 100 * 1024;

    private final HandlerExceptionResolver errors;

    public BodyLimitFilter(@Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.errors = errors;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String type = request.getContentType();
        if (type != null && type.toLowerCase().startsWith("multipart/")) {
            chain.doFilter(request, response);   // files have their own limit
            return;
        }
        byte[] body = request.getInputStream().readNBytes(MOST_BYTES + 1);
        if (body.length > MOST_BYTES) {
            errors.resolveException(request, response, null,
                    new TooLargeException("The request body can be at most 100 KB."));
        } else {
            chain.doFilter(new SavedBodyRequest(request, body), response);
        }
    }
}
```

We ask for one byte more than we allow. If we get it, the body is too big, and we never read the rest. That works even when the sender doesn't say how long the body is.

100 KB is a lot of room. An order has about 30 bytes.

The kind of error is new. In `ErrorKind`, after `CONFLICT`:

```java
    TOO_LARGE(413),
```

and `shared/TooLargeException.java`:

```java
package com.mamaput.mamaput.shared;

public class TooLargeException extends ApiException {

    public TooLargeException(String message) {
        super(ErrorKind.TOO_LARGE, "too-large", message);
    }
}
```

## Step 1: a body you can read twice
<!-- bite: 26e8e3ac-141f-410d-9976-3dd0e4f64d77 -->

There's a catch. A body comes over the network, and it can be read only once. If our filter reads it, nothing is left for the controller. So the filter passes on a request that remembers the bytes. `shared/SavedBodyRequest.java`:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.ReadListener;
import jakarta.servlet.ServletInputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletRequestWrapper;
import java.io.BufferedReader;
import java.io.ByteArrayInputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

/** The same request, but its body can be read as often as we like. */
class SavedBodyRequest extends HttpServletRequestWrapper {

    private final byte[] body;

    SavedBodyRequest(HttpServletRequest request, byte[] body) {
        super(request);
        this.body = body;
    }

    @Override
    public ServletInputStream getInputStream() {
        ByteArrayInputStream bytes = new ByteArrayInputStream(body);
        return new ServletInputStream() {
            @Override
            public int read() {
                return bytes.read();
            }

            @Override
            public int read(byte[] target, int offset, int length) {
                return bytes.read(target, offset, length);
            }

            @Override
            public boolean isFinished() {
                return bytes.available() == 0;
            }

            @Override
            public boolean isReady() {
                return true;
            }

            @Override
            public void setReadListener(ReadListener listener) {
                throw new UnsupportedOperationException("the whole body is already here");
            }
        };
    }

    @Override
    public BufferedReader getReader() {
        return new BufferedReader(new InputStreamReader(getInputStream(), StandardCharsets.UTF_8));
    }
}
```

`HttpServletRequestWrapper` passes every question on to the real request. We only change the answer to "give me the body". Each time, there's a fresh copy to read from the start.

It looks like a lot of work for a limit. But the next lessons need the body twice too, and now they get it for free.

We sent the same 20 huge logins again. The app refused all of them in 1.7 seconds, and there was no `OutOfMemoryError`.

**What does it cost?** The app now holds each body in memory for a moment. At 100 KB that's fine. For files it wouldn't be, so the filter lets multipart requests through, and those get their own limit next.

## Step 2: limits for files and for time
<!-- bite: 575d18b8-eee9-4af2-b207-6184e8b9fc4c -->

Four settings, in `application.properties`:

```properties
spring.servlet.multipart.max-file-size=2MB
spring.servlet.multipart.max-request-size=3MB
spring.servlet.multipart.resolve-lazily=true
server.tomcat.connection-timeout=10s
```

The first two limit one file, and the whole request with everything in it.

**The third one matters more than it looks.** Without it, Spring reads the whole upload *before* our gate asks who is sending it. We tried both, with a 3 MB file and no login:

```text
resolve-lazily=false (the default)   413 too-large
resolve-lazily=true                  401 login-required
```

The 413 gives it away: a stranger made us take in the file first. With `true`, Spring waits until somebody asks for the file, and the gate has spoken by then.

**The fourth is for people who go silent.** We wait at most 10 seconds for the next bit of a request, then we give up.

But notice the word *next*. Somebody who sends one byte every few seconds never goes silent. We set the limit to 3 seconds, sent one byte a second, and the connection was still open when we stopped after 14. Our app uses virtual threads, so a waiting request costs little. Still, Tomcat accepts only 8,192 connections at once, and an attacker can try to fill them. A good reverse proxy helps here, because it collects the slow request itself and gives us the whole thing at once.

## Step 3: what an upload can lie about
<!-- bite: ca4e8b36-34c9-4cda-98f7-644cff38df0d -->

The person who uploads a file chooses everything about it. Here are the lies, and what we do about each:

| The upload says | It could be | So we |
|---|---|---|
| "I'm small" | 2 GB | count the bytes |
| "I'm `image/jpeg`" | a web page with a script | look at the first bytes |
| "My name is `../../pom.xml`" | a way out of our folder, over our own files | make up a name ourselves |
| "Mama sent me" | anybody | ask for the permission first |

And the picture below shows the order. The cheap questions come first, and we look at the file only when they're all answered.

![A photo on its way in. First question: may this person change the menu? If not, 401 or 403, and we don't read the file. Second: is it at most 2 megabytes? If not, 413. Third: do the first bytes say JPEG, PNG or WebP? If not, 400 unsupported-photo. Only then do we save it, under a name we made up.](../../../images/sb6-upload.svg)

## Step 3: check the photo
<!-- bite: 23eca6d9-3c87-43a1-aca2-d8c468d02251 -->

`menu/PhotoService.java` looks at the file:

```java
package com.mamaput.mamaput.menu;

import java.nio.charset.StandardCharsets;
import org.springframework.stereotype.Service;

@Service
public class PhotoService {

    private final MenuRepository menuRepository;
    private final PhotoStorage storage;

    public PhotoService(MenuRepository menuRepository, PhotoStorage storage) {
        this.menuRepository = menuRepository;
        this.storage = storage;
    }

    public Dish setPhoto(long dishId, byte[] photo) {
        if (menuRepository.findById(dishId).isEmpty()) {
            throw new DishNotFoundException(dishId);   // before we save anything
        }
        String name = storage.save(photo, realType(photo));
        return menuRepository.setPhoto(dishId, name)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }

    /** Looks at the first bytes. What the sender says about the file doesn't count. */
    static String realType(byte[] file) {
        // ISO_8859_1 turns every byte into exactly one character, so text can stand for bytes here.
        String start = new String(file, 0, Math.min(file.length, 12), StandardCharsets.ISO_8859_1);
        if (start.startsWith("\u00FF\u00D8\u00FF")) {
            return "jpg";
        }
        if (start.startsWith("\u0089PNG\r\n\u001A\n")) {
            return "png";
        }
        if (start.startsWith("RIFF") && start.endsWith("WEBP")) {
            return "webp";
        }
        throw new UnsupportedPhotoException();
    }
}
```

A WebP file starts with `RIFF`, then four bytes for its size, then `WEBP`. A sound file starts with `RIFF` too, so we have to look at both words.

Its refusal is `menu/UnsupportedPhotoException.java`:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class UnsupportedPhotoException extends ApiException {

    public UnsupportedPhotoException() {
        super(ErrorKind.INVALID, "unsupported-photo", "The photo must be a JPEG, PNG or WebP image.");
    }
}
```

`menu/PhotoStorage.java` puts the file on the disk:

```java
package com.mamaput.mamaput.menu;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Keeps photos in a folder on this computer's disk. */
@Component
public class PhotoStorage {

    private final Path folder;

    public PhotoStorage(@Value("${mama.put.photo-folder}") Path folder) {
        this.folder = folder;
    }

    /** Saves the photo under a new name of our own, and returns that name. */
    public String save(byte[] photo, String extension) {
        String name = UUID.randomUUID() + "." + extension;
        try {
            Files.createDirectories(folder);
            Files.write(folder.resolve(name), photo);
        } catch (IOException ex) {
            throw new UncheckedIOException(ex);
        }
        return name;
    }
}
```

The name is random, so nobody can guess it, and two photos never clash. The ending comes from what we *saw*, not from what the sender said.

Saving is a class of its own for a reason. A photo on this computer's disk is lost when the computer is replaced, and a second copy of the app can't see it. Real apps put photos into **object storage**, a service that only keeps files. When we get there, only this class changes.

## Step 3: remember it in the database
<!-- bite: 091ad70f-13a7-4bbc-9eba-07f3e9333547 -->

A new migration, `V009__dish_photos.sql`:

```sql
ALTER TABLE dishes ADD COLUMN photo text;
```

`Dish` gets one more part at the end, `String photo`. It may be `null`. Now nothing compiles any more, and that's useful: the compiler takes you to every place that makes a `Dish`. A new dish gets `null`. Every copy of a dish passes on `dish.photo()`, or in `MenuService.change`, `current.photo()`. If you wrote `null` there, changing a price would lose the photo.

`MenuRepository` gets one method:

```java
    /** The dish with its new photo, or empty if there's no such dish. */
    Optional<Dish> setPhoto(long dishId, String photo);
```

In `PgMenuRepository`, add `photo` to the end of `COLUMNS`, read it in `toDish` with `rs.getString("photo")`, and add:

```java
    @Override
    public Optional<Dish> setPhoto(long dishId, String photo) {
        List<Dish> rows = jdbc.query(
                "UPDATE dishes SET photo = :photo WHERE id = :dishId RETURNING " + COLUMNS,
                Map.of("dishId", dishId, "photo", photo),
                (rs, rowNum) -> toDish(rs));
        return rows.stream().findFirst();
    }
```

And in `InMemoryMenuRepository`:

```java
    public synchronized Optional<Dish> setPhoto(long dishId, String photo) {
        return findById(dishId).map(dish -> {
            Dish updated = new Dish(dish.id(), dish.name(), dish.priceNaira(),
                    dish.available(), dish.portionsLeft(), photo);
            replace(updated);
            return updated;
        });
    }
```

## Step 4: the route
<!-- bite: a1231d26-c2b8-4871-b0e7-cdff8a8bf0b0 -->

In `MenuV2Controller`, which gets `PhotoService` through its constructor:

```java
    @PostMapping(path = "/{dishId}/photo", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<DishV2View> setPhoto(@PathVariable long dishId,
                                          @RequestParam MultipartFile photo) throws IOException {
        return new Envelope<>(DishV2View.of(photoService.setPhoto(dishId, photo.getBytes()), true), null);
    }
```

`MenuV1Controller` gets the same with `DishV1View`. In the old `MenuController`, the return type is `Envelope<?>`, and `present(request, ..., true)` picks the view, as in its other methods.

Both views show the address of the photo, or leave the field out:

```java
        @JsonInclude(JsonInclude.Include.NON_NULL)
        String photo) {
```

```java
                dish.photo() == null ? null : "/photos/" + dish.photo());
```

Add `"photo"` to `DISH_FIELDS` in `ListMenuQuery` too, so `?fields=name,photo` works.

Uploads can go wrong in three new ways. In `ApiErrors`:

```java
    @ExceptionHandler(MaxUploadSizeExceededException.class)
    public ResponseEntity<Problem> uploadTooLarge(MaxUploadSizeExceededException ex) {
        return apiError(new TooLargeException("A photo can be at most 2 MB."));
    }

    @ExceptionHandler({MissingServletRequestPartException.class, MultipartException.class})
    public ResponseEntity<Problem> badUpload(Exception ex) {
        return problem(400, "invalid-upload", "Invalid upload",
                "Send the photo as multipart/form-data, in a field called photo.");
    }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    public ResponseEntity<Problem> wrongContentType(HttpMediaTypeNotSupportedException ex) {
        return problem(415, "unsupported-content-type", "Unsupported content type",
                "This route doesn't accept " + ex.getContentType() + ".");
    }
```

Without them, all three would be a 500, as if *we* had done something wrong.

## Step 4: show the photos
<!-- bite: 0091b3e7-13d6-4a51-945f-28c41c840a60 -->

The files lie in a folder. In `application.properties`, say which one:

```properties
mama.put.photo-folder=${PHOTO_FOLDER:uploads/photos}
```

`WebConfig` takes it through its constructor, as `@Value("${mama.put.photo-folder}") String photoFolder`, and lets everybody read from it:

```java
    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        registry.addResourceHandler("/photos/**")
                .addResourceLocations("file:" + photoFolder + "/")
                .setCacheControl(CacheControl.maxAge(Duration.ofDays(365)).cachePublic());
    }
```

Last time we said "don't keep a copy" for every answer. Photos are the first exception. Everybody may see them, and a file never changes, because a new photo gets a new name. So phones may keep them for a year.

Add `uploads/` to `.gitignore`. Mama's photos don't belong in your code.

Now give a cook's token and a picture, and then a web page that calls itself a photo:

```bash
curl -X POST http://localhost:8080/v2/menu/1/photo -H "Authorization: Bearer $STAFF_TOKEN" -F photo=@rice.png

echo '<html><script>alert(1)</script>' > fake.jpg
curl -X POST http://localhost:8080/v2/menu/1/photo -H "Authorization: Bearer $STAFF_TOKEN" -F photo=@fake.jpg
```

```text
{"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},"available":true,"portionsLeft":40,"photo":"/photos/40ea6965-55b6-48b9-afc6-4095c4714db1.png"}}

"status":400,"detail":"The photo must be a JPEG, PNG or WebP image.","code":"unsupported-photo"
```

## Step 4: the tests
<!-- bite: d38e1425-a547-49be-bd21-e580035ef523 -->

Save this as `PhotoServiceTest.java` in the `menu` test folder:

```java
package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class PhotoServiceTest {

    private static final byte[] PNG = bytes("\u0089PNG\r\n\u001A\n and the rest of the picture");

    @TempDir
    Path folder;

    private final InMemoryMenuRepository menu = new InMemoryMenuRepository();
    private PhotoService photos;

    @BeforeEach
    void setUp() {
        photos = new PhotoService(menu, new PhotoStorage(folder));
    }

    private static byte[] bytes(String text) {
        return text.getBytes(StandardCharsets.ISO_8859_1);
    }

    private long savedFiles() throws IOException {
        try (var files = Files.list(folder)) {
            return files.count();
        }
    }

    @Test
    void theFirstBytesDecideTheType() {
        assertEquals("png", PhotoService.realType(PNG));
        assertEquals("jpg", PhotoService.realType(bytes("\u00FF\u00D8\u00FF\u00E0 more")));
        assertEquals("webp", PhotoService.realType(bytes("RIFF1234WEBPVP8 ")));
        for (String fake : new String[] {"", "\u00FF\u00D8", "<html><script>", "GIF89a", "RIFF1234WAVEfmt "}) {
            assertThrows(UnsupportedPhotoException.class, () -> PhotoService.realType(bytes(fake)));
        }
    }

    @Test
    void savesThePhotoUnderOurOwnName() throws IOException {
        Dish dish = photos.setPhoto(1, PNG);
        assertTrue(dish.photo().matches("[0-9a-f-]{36}\\.png"), dish.photo());
        assertArrayEquals(PNG, Files.readAllBytes(folder.resolve(dish.photo())));
        assertEquals(dish, menu.findById(1).orElseThrow());
    }

    @Test
    void refusedPhotosLeaveNoFile() throws IOException {
        assertThrows(UnsupportedPhotoException.class, () -> photos.setPhoto(1, bytes("<html>")));
        assertThrows(DishNotFoundException.class, () -> photos.setPhoto(99, PNG));
        assertEquals(0, savedFiles());
    }
}
```

Four older tests need a change:

1. **`RouteAuditTest`**: Add `"POST /menu/{dishId}/photo"` to `CHANGES_THE_MENU`, and the same for `/v1` and `/v2`. The number becomes 36 + 3 = 39.
2. **`OpenApiContractTest`**: Also 39, and both views now have a field `"photo"`.
3. **`MenuControllerTest`**: Add a `@MockitoBean PhotoService`, and `null` at the end of its `new Dish(...)`.
4. **`OrdersServiceTest`**: Its fake repository needs `setPhoto`, and its dish a `null` too.

## What we still don't catch
<!-- bite: d3c40d5c-b624-4824-abd8-ba1aa9432ff4 -->

1. **The first bytes can be real and the rest can be anything.** A file can start like a JPEG and carry a script further on. `nosniff` from part 1 makes the browser treat it as a picture only. The strong cure is to open the picture in our code and save it again as a new one, which throws everything else away. We don't do that yet. When you do, limit the width and height too: a tiny file can unpack into a picture that fills your memory.
2. **Photos can say where they were taken.** Phones often write the place into the file. Saving the picture again removes that as well.
3. **A very big upload gets no polite answer.** For 3 MB, the sender sees our 413. At 20 MB we close the connection while they're still sending, and they only see that it broke. Let the app check the size before it sends.
4. **Old photos stay on the disk.** When Mama changes a photo, nobody deletes the old file. Somebody who still has its address can still open it.

## Step 5: the boring things that matter
<!-- bite: 029ce3bc-1c8d-44ac-b9a7-2139d2cc321d -->

Most real break-ins use no clever trick. They use something somebody forgot.

1. **HTTPS everywhere.** Tokens and passwords travel in every request. Without HTTPS, anybody on the same Wi-Fi can read them.
2. **Never log a secret.** No passwords, no tokens, no `Authorization` header. Logs get copied and shared much more than databases do. Ours prints the method, the path, the status and the time, and that's all.
3. **Keep your libraries fresh.** Most attacks use a hole that was already fixed. `./mvnw versions:display-dependency-updates` lists what has a newer version. Spring Boot chooses most of our versions, so one line in `pom.xml` updates many at once.
4. **Give each part only the power it needs.** The app's database user needs to read and write rows. It doesn't need to delete tables.

## The Java in this lesson
<!-- bite: cf00c4e7-4b05-4d9c-8354-589282a1d7a6 -->

1. **`readNBytes(n)`**: Reads at most `n` bytes, and stops earlier if the body ends.
2. **`class SavedBodyRequest extends HttpServletRequestWrapper`**: A wrapper holds another object and passes everything on. You override only what you want to change.
3. **`new ServletInputStream() { ... }`**: A class without a name, written where it's needed.
4. **`"\u00FF"`**: This is the character with the number 255. In `ISO_8859_1`, each of the 256 possible bytes is one character, so a text can hold any bytes.
5. **`MultipartFile`**: One uploaded file. `getBytes()` reads it into memory, which is fine because it's at most 2 MB.
6. **`@TempDir`**: JUnit makes an empty folder for each test and deletes it afterwards.

## Your project so far
<!-- bite: 985fe6bb-fba0-4454-94bb-5535a1504133 -->

```text
mama-put/
├── .gitignore                              ← + uploads/
├── uploads/photos/                         ← the photos (never in git)
└── src/
    ├── main/resources/
    │   ├── application.properties          ← + file sizes, waiting time, photo folder
    │   └── db/migration/V009__dish_photos.sql   ← NEW
    ├── main/java/com/mamaput/mamaput/
    │   ├── shared/
    │   │   ├── BodyLimitFilter.java        ← NEW: 100 KB, @Order(6)
    │   │   ├── SavedBodyRequest.java       ← NEW: a body you can read twice
    │   │   ├── TooLargeException.java      ← NEW, and ErrorKind has 413
    │   │   ├── ApiErrors.java              ← + three upload errors
    │   │   └── WebConfig.java              ← + /photos/**
    │   ├── menu/
    │   │   ├── PhotoService.java · PhotoStorage.java · UnsupportedPhotoException.java   ← NEW
    │   │   ├── Dish.java                   ← + photo, and every place that makes a Dish
    │   │   ├── MenuRepository.java · Pg… · InMemory…   ← + setPhoto
    │   │   ├── DishV1View.java · DishV2View.java · ListMenuQuery.java   ← + photo
    │   │   └── the three menu controllers  ← + POST /{dishId}/photo
    └── test/java/com/mamaput/mamaput/
        ├── menu/PhotoServiceTest.java      ← NEW
        └── RouteAuditTest.java · OpenApiContractTest.java · MenuControllerTest.java · OrdersServiceTest.java
```

## Common pitfalls
<!-- bite: 4bf70eeb-151c-4d78-b200-ebdfa3527b41 -->

1. **Believing a file's name or type.** The sender wrote both.
2. **Reading an upload before asking who sent it.** That's Spring's default. Set `resolve-lazily=true`.
3. **Checking a length after reading everything.** The memory is already gone.
4. **Saving uploads next to your code, or under the sender's name.** That's how your own files get overwritten.
5. **Losing the photo when something else changes.** Every copy of a dish must pass it on.

## Check your understanding
<!-- bite: dec85bd5-f511-46c5-b5cd-e3e764d961ff -->

Try each one before you open the answer.

1. <!-- q: open id="21ecc23d" -->
   Someone uploads `photo.jpg` with `Content-Type: image/jpeg`, but the file is an HTML page. What stops it, and what does `nosniff` add?

   <details><summary>Answer</summary>

   `realType` looks at the first bytes, finds no picture, and refuses with `unsupported-photo`. If a file ever got past that, `nosniff` tells the browser to believe our `Content-Type` and show it as a picture, so a script inside doesn't run.

   </details>

2. <!-- q: exact id="160b65b7" answer="2097152" accept="2,097,152" -->
   Spring counts 1 MB as 1024 × 1024 bytes. How many bytes may a photo have, at most?

   <details><summary>Answer</summary>

   2 × 1024 × 1024 = 2,097,152 bytes. We sent a photo of exactly that size, and it was accepted.

   </details>

3. <!-- q: exact id="b7567862" answer="413" -->
   Mama uploads a 3 MB photo with an admin token. What status does she get?

   <details><summary>Answer</summary>

   413. She may change the menu, but the file is over 2 MB.

   </details>

4. <!-- q: exact id="0d6be1f4" answer="403" -->
   Ada, a customer, uploads the same 3 MB photo. What status does she get, with our settings?

   <details><summary>Answer</summary>

   403. With `resolve-lazily=true`, the gate answers before Spring reads the file, so nobody ever learns how big it was.

   </details>

5. <!-- q: mcq id="2c4d38ba" -->
   Why save each photo as `<random uuid>.jpg` instead of the name the client sent?

   - [x] The client's name could overwrite files, clash, or carry a dangerous extension
   - [ ] Random names are shorter
   - [ ] Browsers can't show files with spaces
   - [ ] So the photo can't be found

   <details><summary>Answer</summary>

   A name like `../../pom.xml` points out of the folder, two people can send the same name, and an ending like `.html` changes how a browser treats the file. A name of our own has none of these problems.

   </details>

6. <!-- q: open id="6e90b2c3" -->
   We already limit the email to 254 characters. Why did an 18 MB "email" still hurt the app?

   <details><summary>Answer</summary>

   The check runs after the whole body has been read and turned into a Java object. The memory is used up before anybody counts the characters. A limit has to work while we read.

   </details>

## Practice
<!-- bite: 2a6adb3a-e401-4a25-94ad-6e12598c3e26 -->

1. Set `spring.servlet.multipart.resolve-lazily=false`, start the app, and send a 3 MB file without a token. Which status do you get? Set it back.
2. In `MenuService.change`, pass `null` instead of `current.photo()`. Upload a photo, change the price, and look at the answer. Which test should have caught this? Write it.
3. Delete the old file when a dish gets a new photo. Think about the order: what if the database fails after you've deleted it?

**Done when** you've seen the 413 turn into a 401, your new test fails with `null` and passes without it, and the folder holds one file for each dish.

## Before moving on
<!-- bite: 8184d1ca-61cc-4800-9157-d4541d801540 -->

Mama Put can stand on the busy road now. It limits how many, how big and how slow, and it looks into every sack.

But one problem isn't an attack at all. Ada taps "Place order" just as her bus drives into a tunnel. We get the order and cook it, but our answer never reaches her phone. Her app does what a good app does, and tries again. Now Ada has two orders, and nobody did anything wrong.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1: Keys and the Store]]. We make "place order" safe to repeat.

## Related
<!-- bite: 53f37aad-9e08-49a2-adde-e5f4969f2ba2 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Previous: Security 1]]
- [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]]: the idea in any framework
- [[cybersecurity/index|Cybersecurity]]: the attacks in more depth

## About this lesson
<!-- bite: ac513506-de8b-4c3c-8ca5-ec52b60e69ea -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6, with 256 MB for the app. All the tests pass, and the answers shown are from real runs. We ran the 20 huge logins with and without the limit, uploads with both settings of `resolve-lazily`, and slow and silent connections with the waiting time set to 3 seconds. **Not run:** `versions:display-dependency-updates`, and opening a photo in a browser.
- **Level:** Intermediate → Advanced. Lesson 33, part 2 of 2 on security, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a size limit for JSON bodies, limits for files and for time, safe photo uploads, serving them, and the everyday habits.
