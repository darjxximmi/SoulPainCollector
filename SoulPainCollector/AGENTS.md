# SoulPainCollector — project rules

These rules apply to every chat in this project.

## Guides

Every guide, tutorial or doc I write for this project follows the rules below.

### 1. Blueprint graph images

- Any section that builds or changes a Blueprint has at least one image of that graph.
- One image per graph, or per logical block of nodes. A long graph gets more than one image, split by columns.
- Draw the graph in Unreal's node style with `Tools/bp_render.py`. The image shows the target graph, so it works for a Blueprint that does not exist yet.
- Match the editor: red header for events, blue for function calls, green for pure nodes, grey for flow nodes (Branch, Switch), teal for variable get, blue for variable set. Pin colours: white exec, dark red bool, teal int, green float, gold vector, blue object, purple class, magenta string, grey wildcard.
- Put a caption under each image. The caption names the asset, the graph or event, and what the image shows.
- If an image cannot be made, write that clearly in the guide next to that section. Do not skip it silently.

### 2. Variable tables

Before the steps that add variables, give a table with these columns:

| Name | Type | Default value |
| --- | --- | --- |

- `Type` is the exact Unreal type, for example `Boolean`, `Integer`, `Float`, `Name`, `Vector`, `Actor Object Reference`, `class reference (Character)`.
- `Default value` is the value the steps use, including the unit where it matters.
- Add a short `Notes` line under the table for anything that is not obvious, such as "Instance Editable" or "Expose on Spawn".

### 3. Function tables

For each function, give a table with these columns:

| Function | Inputs | Outputs | Pure | Purpose |
| --- | --- | --- | --- | --- |

- `Inputs` and `Outputs` list the pins as `Name: Type`, separated by commas. Write `none` when there are none.
- Also say whether the function is local or in a Blueprint Function Library, and which Blueprint it belongs to.

### 4. Event dispatcher tables

For each event dispatcher, give a table with these columns:

| Dispatcher | Inputs | Called in | Bound in |
| --- | --- | --- | --- |

- `Called in` and `Bound in` name the Blueprint and the event or function that calls and binds it.
- Say if a binding is made in the level (for example in a Level Blueprint) instead of in a Blueprint class.

### 5. Other Blueprint pieces

Tables are also needed for these, when a guide adds them:

| Piece | Columns |
| --- | --- |
| Custom events and overridden events | Event, Trigger, Purpose |
| Components | Component, Class, Parent, Key properties |
| Interfaces | Interface, Functions, Who implements it |
| Macros | Macro, Inputs, Outputs, Purpose |

### 6. Order inside a Blueprint section

1. Short sentence on what the section builds.
2. Variable table.
3. Function, dispatcher and component tables.
4. Numbered steps.
5. Graph image or images, with captions.

### 7. How to make the graph images

`Tools/bp_render.py` draws a graph from a text spec: nodes with a title, a kind and pins, plus wires. It writes a PNG that looks like the Unreal graph editor.

```
python Tools/bp_render.py <out dir> [graph id ...]
```

- A spec is a dict with `id`, `caption`, `nodes` and `wires`. A node is `dict(nid, title, kind, col, ins, outs, subtitle)`. A pin is `(name, type)`. A wire is `(from id, from pin, to id, to pin)`.
- `kind` picks the header colour: `event`, `func`, `pure`, `get`, `set`, `flow`, `timeline`, `macro`, `cast`, `delegate`.
- `col` is the column. Nodes in one column stack top to bottom, so the layout reads left to right like an auto-arranged graph.
- `subtitle` prints small grey text at the bottom of the node, for a value or a target, for example `Glow` or `2.2, looping`.
- A graph with more than 4 columns is split into parts, so each image stays about 950 px wide and the text stays readable in the doc. The caption gets "(part N of M)".
- A wire that leaves a part ends in a short dashed stub with a `to part N` tag. The next part shows the same wire with a `from part N` tag. No pin is left looking empty at a split.
- Add the PNG with `artifact_media {action:"import_image", path: ...}` and keep the caption under it. A doc takes at most 10 image imports per run, so plan the images for a guide in batches of 10.
- Write the PNGs to the system temp folder, not into the project.

Screenshots of the real editor are still useful as a check, and `Tools/bp_graph_shot.py` does that, but the guide images are the drawings.

### 8. Language

- Short sentences, active voice, simple words. Say what a term means the first time.
- Name assets by their full path, for example `/Game/Prototype/Blueprints/BP_Hero`.
