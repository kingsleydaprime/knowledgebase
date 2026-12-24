package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.jobs.InMemoryJobsStore;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Cache;
import com.mamaput.mamaput.shared.NoCache;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class PhotoServiceTest {

    private static final byte[] PNG = bytes("\u0089PNG\r\n\u001A\n and the rest of the picture");

    @TempDir
    Path folder;

    private final InMemoryMenuRepository menu = new InMemoryMenuRepository();
    private final InMemoryJobsStore jobs = new InMemoryJobsStore(Clock.systemUTC());
    private final List<String> changed = new ArrayList<>();
    private final Cache cache = new NoCache() {
        @Override
        public void changed(String group) {
            changed.add(group);
        }
    };
    private PhotoService photos;

    @BeforeEach
    void setUp() {
        photos = new PhotoService(menu, new PhotoStorage(folder), jobs, cache);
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
        assertEquals(List.of("menu"), changed);
        assertEquals(dish.photo(), jobs.claim(JobKind.SHRINK_PHOTO, 1).get(0).about());
    }

    @Test
    void refusedPhotosLeaveNoFile() throws IOException {
        assertThrows(UnsupportedPhotoException.class, () -> photos.setPhoto(1, bytes("<html>")));
        assertThrows(DishNotFoundException.class, () -> photos.setPhoto(99, PNG));
        assertEquals(0, savedFiles());
    }
}
