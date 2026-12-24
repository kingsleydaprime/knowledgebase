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
