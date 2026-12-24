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

    public byte[] read(String name) throws IOException {
        return Files.readAllBytes(folder.resolve(name));
    }
}
