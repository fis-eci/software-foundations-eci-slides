---
name: sync-diagrams
description: Propagate a change of a UML diagram or of the English notation dictionary to the slides, the wiki and the reference .asta projects, including the Astah notes that only the Astah GUI can edit. Use after editing diagrams/specs.py or diagrams/i18n/notation-en.json, or when asked to recreate the pending notes of an -EN.asta project.
---

# Sync diagrams (slides · wiki · Astah)

Every diagram of Units 5 and 7 has one source, `diagrams/specs.py`, and one notation dictionary,
`diagrams/i18n/notation-en.json` (Spanish → English identifiers; prose stays in Spanish). Three copies
derive from them:

| Copy | How it is updated |
|---|---|
| Slides (`diagrams/out`, `diagrams/out/en`, decks) | `python tools/sync.py` (runs `specs.py` and the build) |
| Wiki (`software-foundations-eci`) | Nothing to copy: pages load `{{ site.diagrams_url }}/en/<name>.svg` from the slides site and `_includes/eci-notation.html` translates code with the same dictionary. `sync.py` checks that every referenced diagram exists. |
| Astah (`assets/astah/<name>-EN.asta` in the wiki) | `sync.py` regenerates the English copy when the Spanish project or the dictionary changed (Astah API, standalone). Rich-text notes, which cannot be relabelled, are recreated at the same position, colour and anchor; only the ones Astah refuses are left **pending**. |

## 1. Run the sync

```bash
python tools/sync.py
```

- If you changed a diagram in `specs.py`, also make the same change in the Spanish `.asta` project
  (`assets/astah/<name>.asta`) — in Astah, or with the MCP tools below — before running the sync.
- A new Spanish identifier must get its English name in `notation-en.json` (`identifiers` for a whole
  token, `words` for parts of camelCase/snake_case names, `phrases` for whole labels and notes).
  `python tools/astah/astah_notation.py report <file-EN.asta>` lists names that still look Spanish.

## 2. Recreate pending notes, if any (agent + Astah Copilot MCP)

Normally the sync recreates every note itself (`… rich-text notes recreated, 0 pending`). When it prints `rich-text notes must be recreated … <file>.pending.json`, Astah must be open with its
MCP server (Astah Copilot plugin, `http://127.0.0.1:3099/mcp`, server name `astah`). Each entry of the
JSON has `diagramId`, `anchorTo` (lifeline presentation id), `color` and `text`. For the `-EN.asta` file:

1. `openProject(filePath)` with the absolute path of the `-EN.asta` file.
2. For each entry:
   - `openDiagram({id: diagramId, type: "SEQUENCE"})`
   - `createNoteForPresentation(presentationModelId: anchorTo[0], contents: text)` — keep the line breaks.
   - `getPresentationModelsInCurrentDiagram()` and take the presentation of type `Note` whose label is
     `text` (the create call returns the lifeline, not the note).
   - `setPresentationColor(modelId: <note id>, rgbColor: color)`.
3. `saveProject()` then `closeProject()`.

Astah does not allow any API to move an existing note inside a sequence diagram, and a note created this way
appears right above its lifeline and can cover the lifeline heads: export the diagram
(`astah-command -image -t png -f <file-EN.asta> -o <dir>`) and check it. Never edit the Spanish `.asta` with this step.

## 3. Verify and commit

- Export the `-EN.asta` with `astah-command -image` and look at the sequence diagrams.
- Slides QA: open `N-slide.html#static-qa` (English) and `#static-qa-nt-es` (Spanish) for the changed
  slides; the hidden `#qa-report` must be `[]`.
- Commit the slides repository (`diagrams/out`, the decks, the dictionary, `tools/astah/stamp.json`) and the
  wiki repository (`assets/astah/*-EN.asta`). Push the slides first so the wiki loads the new SVG files.
