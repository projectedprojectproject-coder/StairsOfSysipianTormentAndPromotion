# Stairs of Promotion — agent graph for n8n

**English** · [한국어](README.ko.md) · [中文](README.zh.md)

`stairs_design_loop.json` is the agent pipeline of *Stairs of Promotion* (승급의 계단) as an n8n workflow. Node names are in Korean, because that is what the project uses.

```
Start → init → Planner → Planner QA → plan review (person) ─┬ approve → Mechanics ─┬ Developer → Developer QA → retry or pass ─┐
                    ↑                                       ├ revise ↺ Planner      └ Designer → Designer QA → design review (person) ┤
                    └───────────────────────────────────────┘ stop → end              ├ approve → join → Publisher → screen QA → end
                                                                                       ├ remake ↺ Designer
                                                                                       └ stop → end
```

Two stops wait for a person: the **plan review** and the **design review**. Gameplay mechanics, character design and the storyboard are frozen, and the Planner refuses tasks that change them.

## In this folder

- `n8n_map.html`: open it in a browser. It plays the workflow step by step (it stops at both reviews for your decision) and shows the agent map, in English, Korean and Chinese. It works offline.
- `agent_map_v11.png`: the whole agent map (v11).
- `stairs_design_loop.json`: the workflow to import into n8n.

## See it in n8n

You only need n8n to look at the workflow. Nothing runs until you start it.

1. **Get n8n** (any of these):
   - With Node.js 20 or newer: `npx n8n`
   - With Docker: `docker run -it --rm -p 5678:5678 docker.n8n.io/n8nio/n8n`
   - Or an n8n Cloud account at https://n8n.io
2. **Open n8n.** For a local install that is http://localhost:5678. The first time, n8n asks you to make an owner account. It stays on your computer.
3. **Import the file.**
   - Click **Create workflow** (or **+** → Workflow).
   - Open the **⋯** menu at the top right and choose **Import from File…**, then pick `stairs_design_loop.json`.
   - Or open the file in a text editor, copy all of it, click the empty canvas and press **Ctrl+V** (**Cmd+V** on a Mac).
   - From the command line: `n8n import:workflow --input=stairs_design_loop.json`
4. **See the whole graph.** Press **Shift+1** or click **Fit view** under the canvas.
   - Top left: start, init, Planner, Planner QA and the plan review loop.
   - Middle: Mechanics, then the Developer branch (top) and the Designer branch (bottom).
   - Right: join, Publisher, screen QA, end.
5. **Look inside a node.** Double-click it to see the address it calls (`/node/<name>`), the form fields of a review, and its notes. The notes say what each step does.

## Run it (optional)

Each node calls the project's agent server, so a run needs the project repository:

1. In the repository: `python -m stairs_agents serve --port 8765 --replay replay_api` (no API key needed).
2. In n8n, turn on **Published** at the top right.
3. Start from the **시작 양식** (start form), or `POST http://localhost:5678/webhook/stairs-start` with `{"max_rounds":3,"request":"…"}`.
4. The run stops at each review. Open http://127.0.0.1:8765/plan (plan review) or http://127.0.0.1:8765/review (design review) and click **결정 양식 열기** (open the decision form).

Without the agent server, the nodes fail with "connection refused". Looking at the graph still works.

In the project repository, `python tools/n8n/export_map.py` makes this folder (the JSON is a copy of `tools/n8n/stairs_design_loop.json`).
