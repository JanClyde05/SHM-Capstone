
import java.io.FileInputStream;
import java.util.Iterator;
import java.util.List;
import org.kabeja.dxf.DXFDocument;
import org.kabeja.dxf.DXFEntity;
import org.kabeja.dxf.DXFLayer;
import org.kabeja.dxf.DXFLine;
import org.kabeja.parser.Parser;
import org.kabeja.parser.ParserBuilder;

public class CheckDxf {
    public static void main(String[] arguments) throws Exception {
        // The same calls, in the same order, as the maker's program makes (examples.jie_xi_dxf.jie_xi).
        Parser parser = ParserBuilder.createDefaultParser();
        parser.parse(new FileInputStream(arguments[0]), "UTF-8");
        DXFDocument document = parser.getDocument();
        int lines = 0;
        int others = 0;
        double minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9, length = 0;
        Iterator layers = document.getDXFLayerIterator();
        while (layers.hasNext()) {
            DXFLayer layer = (DXFLayer) layers.next();
            Iterator types = layer.getDXFEntityTypeIterator();
            while (types.hasNext()) {
                String type = (String) types.next();
                List entities = layer.getDXFEntities(type);
                for (int index = 0; index < entities.size(); index++) {
                    DXFEntity entity = (DXFEntity) entities.get(index);
                    if (entity.getType() == "LINE") {
                        DXFLine line = (DXFLine) entity;
                        double x1 = line.getStartPoint().getX(), y1 = line.getStartPoint().getY();
                        double x2 = line.getEndPoint().getX(), y2 = line.getEndPoint().getY();
                        minX = Math.min(minX, Math.min(x1, x2));
                        maxX = Math.max(maxX, Math.max(x1, x2));
                        minY = Math.min(minY, Math.min(y1, y2));
                        maxY = Math.max(maxY, Math.max(y1, y2));
                        length += Math.hypot(x2 - x1, y2 - y1);
                        lines++;
                    } else {
                        others++;
                    }
                }
            }
            System.out.println("layer '" + layer.getName() + "'");
        }
        System.out.printf("LINE entities: %d, others: %d%n", lines, others);
        System.out.printf("extent: x %.2f..%.2f, y %.2f..%.2f, total length %.1f mm%n", minX, maxX, minY, maxY, length);
        System.out.printf("in laser steps of 0.05 mm: %.0f x %.0f%n", (maxX - minX) / 0.05, (maxY - minY) / 0.05);
    }
}
