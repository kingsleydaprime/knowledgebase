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
