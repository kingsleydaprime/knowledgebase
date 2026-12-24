package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.Cache;
import com.mamaput.mamaput.shared.NoCache;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.CRC32;
import javax.imageio.ImageIO;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class PhotoJobTest {

    private static final int RED = 0xFF0000;

    @TempDir
    Path folder;

    private final List<String> changed = new ArrayList<>();
    private final Cache cache = new NoCache() {
        @Override
        public void changed(String group) {
            changed.add(group);
        }
    };
    private final InMemoryMenuRepository menu = new InMemoryMenuRepository();
    private PhotoStorage storage;
    private PhotoJob job;

    @BeforeEach
    void setUp() {
        storage = new PhotoStorage(folder);
        job = new PhotoJob(storage, menu, cache);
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
        assertEquals(List.of("menu"), changed);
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
