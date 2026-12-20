import com.stirante.watchface.miband.parser.Watchface;
import com.stirante.watchface.miband.parser.WatchfaceResource;
import java.awt.image.BufferedImage;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;

public class RelireMiBand4 {
    public static void main(String[] args) throws Exception {
        Watchface face = new Watchface();
        try (InputStream input = Files.newInputStream(Path.of(args[0]))) {
            face.read(input);
        }
        if (face.getResources().size() != 21) {
            throw new IllegalStateException("Le cadran doit contenir 21 images");
        }
        Path dossier = Files.createDirectories(Path.of(args[1]));
        int index = 0;
        for (WatchfaceResource image : face.getResources()) {
            ImageIO.write((BufferedImage) image.getImage(), "png",
                    dossier.resolve(String.format("%04d.png", index++)).toFile());
        }
    }
}
