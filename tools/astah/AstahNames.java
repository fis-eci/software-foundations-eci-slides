import com.change_vision.jude.api.inf.AstahAPI;
import com.change_vision.jude.api.inf.editor.BasicDiagramEditor;
import com.change_vision.jude.api.inf.editor.TransactionManager;
import com.change_vision.jude.api.inf.model.IClassDiagram;
import com.change_vision.jude.api.inf.model.IDiagram;
import com.change_vision.jude.api.inf.model.IInteractionOperand;
import com.change_vision.jude.api.inf.model.IMessage;
import com.change_vision.jude.api.inf.model.INamedElement;
import com.change_vision.jude.api.inf.model.ISequenceDiagram;
import com.change_vision.jude.api.inf.model.IUseCaseDiagram;
import com.change_vision.jude.api.inf.presentation.ILinkPresentation;
import com.change_vision.jude.api.inf.presentation.INodePresentation;
import com.change_vision.jude.api.inf.presentation.IPresentation;
import com.change_vision.jude.api.inf.project.ProjectAccessor;

import java.awt.geom.Point2D;
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Exports and renames the texts of an Astah project without opening the GUI (Astah API, standalone mode).
 *
 *   dump  project.asta names.tsv           id, kind and text of every named element, note, message argument,
 *                                          message return variable and guard
 *   apply project.asta map.tsv out.asta    copies the project and applies "id TAB new text" to it
 *
 * Rich-text notes (the red L,P,A notes of the sequence diagrams) cannot be relabelled, and no API can move a
 * note inside a sequence diagram. apply therefore deletes each one and creates a plain note with the translated
 * text at the same position, with the same fill colour and anchored to the same element (message 1 when the
 * original hangs from a message). If any of those steps is refused it prints a "PENDING" line (diagram, anchor
 * lifeline, position, colour, text) so that an agent can recreate the note inside Astah through the Astah
 * Copilot MCP server (see .claude/skills/sync-diagrams).
 *
 * tools/astah/astah_notation.py builds the map with diagrams/notation.py, so the slides, the wiki and the
 * .asta files share one dictionary.
 */
public class AstahNames {

    static String clean(String s) {
        return s == null ? "" : s.replace("\\", "\\\\").replace("\t", "\\t").replace("\r", "").replace("\n", "\\n");
    }

    static String unclean(String s) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\\' && i + 1 < s.length()) {
                char n = s.charAt(++i);
                b.append(n == 'n' ? '\n' : n == 't' ? '\t' : n);
            } else {
                b.append(c);
            }
        }
        return b.toString();
    }

    static List<IMessage> messages(ProjectAccessor pa) throws Exception {
        List<IMessage> out = new ArrayList<>();
        for (INamedElement e : pa.findElements(IMessage.class)) out.add((IMessage) e);
        return out;
    }

    static List<IInteractionOperand> operands(ProjectAccessor pa) throws Exception {
        List<IInteractionOperand> out = new ArrayList<>();
        for (INamedElement e : pa.findElements(IInteractionOperand.class)) out.add((IInteractionOperand) e);
        return out;
    }

    static void dump(ProjectAccessor pa, Path file) throws Exception {
        try (BufferedWriter w = Files.newBufferedWriter(file, StandardCharsets.UTF_8)) {
            for (INamedElement e : pa.findElements(INamedElement.class)) {
                w.write(e.getId() + "\t" + e.getClass().getSimpleName() + "\t" + clean(e.getName()) + "\n");
            }
            for (IMessage m : messages(pa)) {
                w.write(m.getId() + "#arg\tArgument\t" + clean(m.getArgument()) + "\n");
                w.write(m.getId() + "#var\tReturnVariable\t" + clean(m.getReturnValueVariable()) + "\n");
                w.write(m.getId() + "#ret\tReturnValue\t" + clean(m.getReturnValue()) + "\n");
                w.write(m.getId() + "#guard\tGuard\t" + clean(m.getGuard()) + "\n");
            }
            for (IInteractionOperand o : operands(pa)) {
                w.write(o.getId() + "#guard\tGuard\t" + clean(o.getGuard()) + "\n");
            }
            for (INamedElement e : pa.findElements(IDiagram.class)) {
                for (IPresentation p : ((IDiagram) e).getPresentations()) {
                    if ("Note".equals(p.getType())) w.write(p.getID() + "\tNote\t" + clean(p.getLabel()) + "\n");
                }
            }
        }
    }

    /** Recreates a rich-text note as a plain one; returns null on success or a PENDING line for the agent. */
    static String recreateNote(ProjectAccessor pa, IDiagram d, INodePresentation old, String text) throws Exception {
        BasicDiagramEditor ed;
        if (d instanceof ISequenceDiagram) ed = pa.getDiagramEditorFactory().getSequenceDiagramEditor();
        else if (d instanceof IClassDiagram) ed = pa.getDiagramEditorFactory().getClassDiagramEditor();
        else if (d instanceof IUseCaseDiagram) ed = pa.getDiagramEditorFactory().getUseCaseDiagramEditor();
        else throw new IllegalStateException("unsupported diagram " + d.getClass().getSimpleName());
        ed.setDiagram(d);
        List<IPresentation> anchors = new ArrayList<>();
        for (IPresentation q : d.getPresentations()) {
            if (q instanceof ILinkPresentation && "NoteAnchor".equals(q.getType())) {
                ILinkPresentation l = (ILinkPresentation) q;
                if (l.getSource() == old && l.getTarget() != null) anchors.add(l.getTarget());
                else if (l.getTarget() == old && l.getSource() != null) anchors.add(l.getSource());
            }
        }
        ILinkPresentation first = null;
        if (anchors.isEmpty() && d instanceof ISequenceDiagram) {
            // anchored to a message (the API does not return link ends): the L,P,A note hangs from message 1
            double top = Double.MAX_VALUE;
            for (IPresentation q : d.getPresentations()) {
                if (q instanceof ILinkPresentation && "Message".equals(q.getType())) {
                    double y = ((ILinkPresentation) q).getPoints()[0].getY();
                    if (y < top) { top = y; first = (ILinkPresentation) q; }
                }
            }
            if (first != null) anchors.add(first);
        }
        Object fill = old.getProperties().get("fill.color");
        Point2D at = old.getLocation();
        ed.deletePresentation(old);
        try {
            INodePresentation note = ed.createNote(text, new Point2D.Double(at.getX(), at.getY()));
            if (fill != null) note.setProperty("fill.color", String.valueOf(fill));
            for (IPresentation t : anchors) ed.createNoteAnchor(note, t);
            return null;
        } catch (Exception ex) {
            String lifeline = "";
            if (first != null && first.getTarget() != null) {
                INodePresentation act = first.getTarget();
                lifeline = act.getParent() != null ? act.getParent().getID() : act.getID();
            } else if (!anchors.isEmpty()) {
                lifeline = anchors.get(0).getID();
            }
            return "PENDING	" + d.getId() + "	" + clean(d.getName()) + "	" + lifeline + "	" + at.getX() + "	"
                    + at.getY() + "	" + (fill == null ? "" : fill) + "	" + clean(text);
        }
    }

    static void apply(ProjectAccessor pa, Map<String, String> map) throws Exception {
        int named = 0, texts = 0, notes = 0, recreated = 0;
        List<String> pending = new ArrayList<>();
        TransactionManager.beginTransaction();
        try {
            for (INamedElement e : pa.findElements(INamedElement.class)) {
                String v = map.get(e.getId());
                if (v != null && !v.equals(e.getName())) { e.setName(v); named++; }
            }
            for (IMessage m : messages(pa)) {
                String v;
                if ((v = map.get(m.getId() + "#arg")) != null && !v.equals(m.getArgument())) { m.setArgument(v); texts++; }
                if ((v = map.get(m.getId() + "#var")) != null && !v.equals(m.getReturnValueVariable())) { m.setReturnValueVariable(v); texts++; }
                if ((v = map.get(m.getId() + "#ret")) != null && !v.equals(m.getReturnValue())) { m.setReturnValue(v); texts++; }
                if ((v = map.get(m.getId() + "#guard")) != null && !v.equals(m.getGuard())) { m.setGuard(v); texts++; }
            }
            for (IInteractionOperand o : operands(pa)) {
                String v = map.get(o.getId() + "#guard");
                if (v != null && !v.equals(o.getGuard())) { o.setGuard(v); texts++; }
            }
            for (INamedElement e : pa.findElements(IDiagram.class)) {
                for (IPresentation p : ((IDiagram) e).getPresentations().clone()) {
                    String v = map.get(p.getID());
                    if (v == null || !"Note".equals(p.getType()) || v.equals(p.getLabel())) continue;
                    try {
                        p.setLabel(v);
                        notes++;
                    } catch (Exception ex) {
                        String left = recreateNote(pa, (IDiagram) e, (INodePresentation) p, v);
                        if (left == null) recreated++; else pending.add(left);
                    }
                }
            }
            TransactionManager.endTransaction();
        } catch (Exception ex) {
            TransactionManager.abortTransaction();
            throw ex;
        }
        for (String p : pending) System.out.println(p);
        System.out.println("renamed " + named + " elements, " + texts + " message/guard texts and " + notes
                + " notes; " + recreated + " rich-text notes recreated, " + pending.size() + " pending for the agent");
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 3) {
            System.err.println("usage: dump <project.asta> <names.tsv> | apply <project.asta> <map.tsv> <out.asta>");
            System.exit(2);
        }
        ProjectAccessor pa = AstahAPI.getAstahAPI().getProjectAccessor();
        if (args[0].equals("dump")) {
            pa.open(args[1], true, false, true);
            dump(pa, Paths.get(args[2]));
            pa.close();
        } else if (args[0].equals("apply")) {
            Path out = Paths.get(args[3]);
            Files.copy(Paths.get(args[1]), out, StandardCopyOption.REPLACE_EXISTING);
            Map<String, String> map = new HashMap<>();
            try (BufferedReader r = Files.newBufferedReader(Paths.get(args[2]), StandardCharsets.UTF_8)) {
                String line;
                while ((line = r.readLine()) != null) {
                    int t = line.indexOf('\t');
                    if (t > 0) map.put(line.substring(0, t), unclean(line.substring(t + 1)));
                }
            }
            pa.open(out.toString(), true, false, true);
            apply(pa, map);
            pa.save();
            pa.close();
            Path bak = Paths.get(out + ".bak");
            Files.deleteIfExists(bak);
        }
    }
}
