package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.shared.Cache;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class PhotoService {

    private final MenuRepository menuRepository;
    private final PhotoStorage storage;
    private final JobsStore jobs;
    private final Cache cache;

    public PhotoService(MenuRepository menuRepository, PhotoStorage storage, JobsStore jobs,
                        Cache cache) {
        this.menuRepository = menuRepository;
        this.storage = storage;
        this.jobs = jobs;
        this.cache = cache;
    }

    @Transactional
    public Dish setPhoto(long dishId, byte[] photo) {
        if (menuRepository.findById(dishId).isEmpty()) {
            throw new DishNotFoundException(dishId);   // before we save anything
        }
        String name = storage.save(photo, realType(photo));
        Dish dish = menuRepository.setPhoto(dishId, name)
                .orElseThrow(() -> new DishNotFoundException(dishId));
        jobs.add(JobKind.SHRINK_PHOTO, name, Duration.ZERO);
        cache.changed("menu");
        return dish;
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
