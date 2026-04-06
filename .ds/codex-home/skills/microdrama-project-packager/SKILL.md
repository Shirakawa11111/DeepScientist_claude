---
name: microdrama-project-packager
description: Create and expand Chinese microdrama project packages for serialized 40-episode short dramas, especially female-oriented revenge, romance, suspense, brainhole, and folk-horror stories. Use when Codex needs to batch-produce or continue a full package with core setting, 40-episode emotional outline, episode beat cards, push-article manuscript, and animation-ready visual style, character design, or storyboard prompts.
---

# Microdrama Project Packager

## Overview

Build every project as a reusable production package, not as a single manuscript dump.
Default to four production layers plus one delivery layer:
`设定 / 剧本 / 推文成稿 / 动画 / 成稿输出`.

## Workflow

1. Determine the delivery scope.
2. Scaffold the project package.
3. Write the story spine.
4. Write the script layer.
5. Write the push-article manuscript.
6. Write the animation layer.
7. Export the delivery manuscript.
8. Validate file completeness and consistency.

## Determine Scope

Infer the requested granularity before writing:

- If the user asks for a new project, create the full package.
- If the user asks for more episodes, continue the existing package instead of creating a new one.
- If the user asks for batch work, keep every title in its own folder and keep naming deterministic.
- If the user only asks for push text, still keep or create the upstream `设定` and `剧本` layers so the project remains reusable.
- If the user also needs video generation, always add the `动画` layer.
- If the user asks for a complete project package, also mirror the final manuscript into `成稿输出`.

## Scaffold Package

Create this directory structure for each project:

```text
项目名/
├── 设定/
│   ├── 01_核心设定.md
│   └── 02_40集情绪大纲.md
├── 剧本/
│   └── 00_40集分集剧本卡.md
├── 推文成稿/
│   └── （40集）项目名.txt
├── 动画/
│   ├── 01_视觉风格圣经.md
│   ├── 02_角色形象设定.md
│   └── 03_第01-40集故事板提示.md
└── 成稿输出/
    ├── （40集）项目名.txt
    └── （40集）项目名.docx
```

Use `scripts/init_project_package.py` when you want deterministic scaffolding.
Read [package-structure.md](references/package-structure.md) for file purposes and naming.

## Write Story Spine

Write the `设定` layer first.

- In `01_核心设定.md`, lock title, genre, one-line hook, protagonist identities, core gimmick, and major爽点.
- In `02_40集情绪大纲.md`, map all 40 episodes with one-sentence episode beats.
- Keep the outline outcome-oriented and hook-oriented.

Read [story-writing-rules.md](references/story-writing-rules.md) before writing if the request is a new story.

## Write Script Layer

Use `剧本/00_40集分集剧本卡.md` as the production bridge between outline and final manuscript.

For each episode, write:

- main scene
- trigger
- conflict
- reversal
- episode hook

Do not leave this layer as vague placeholders.
Make every episode card expandable into a full scene draft.

## Write Push-Article Manuscript

Write the final long-form serialized manuscript into `推文成稿/（40集）项目名.txt`.

Default manuscript rules:

- Use one continuous prose episode block per episode.
- Use `第X集：标题` plus body text plus `【下集钩子】`.
- Keep each episode visually dense and event-heavy.
- Prefer strong externalized action over abstract introspection.
- End every episode at the sharpest visual or emotional interruption point.

If the user already provided stricter length, genre, or platform rules, follow those.

## Export Delivery Layer

Treat `推文成稿` as the editable source manuscript and `成稿输出` as the delivery layer.

- After finishing or updating `推文成稿/（40集）项目名.txt`, mirror the current approved content into `成稿输出/（40集）项目名.txt`.
- When the environment supports it, also export `成稿输出/（40集）项目名.docx`.
- Use `scripts/sync_delivery_output.py` to keep the delivery layer in sync instead of manually duplicating files.
- For batch work, also mirror each final manuscript into the centralized delivery directory `推文批量成稿/题材/` as `txt + docx`.

## Write Animation Layer

Treat animation as a first-class output, not a postscript.

Always write:

- `01_视觉风格圣经.md`
- `02_角色形象设定.md`
- `03_第01-40集故事板提示.md`

Use [animation-adaptation-rules.md](references/animation-adaptation-rules.md) to convert prose into storyboard-ready material.

Each episode storyboard prompt should include:

- visual style
- scene
- characters
- appearance cues
- 3 to 6 key frames
- actions
- emotion keywords
- environment and lighting
- subtitle or dialogue suggestions
- closing hook image

## Batch Mode

When the user requests multiple titles:

- Create one folder per title.
- Keep genre folders when useful, but never merge multiple stories into one project folder.
- Reuse the same internal file naming across all projects.
- Keep tone variation between titles so they do not read like clones.
- After each project manuscript is finalized, run the delivery sync so the project-level `成稿输出` and centralized `推文批量成稿/题材/` stay consistent.

## Validation

Before finishing, verify:

- every project has all five layers
- every `设定` has both files
- every `剧本` file covers all 40 episodes
- every `推文成稿` file is complete and named consistently
- every `动画` folder has all three files
- every `成稿输出` folder has the mirrored `.txt`, and `.docx` when export is available
- for batch deliveries, the centralized `推文批量成稿/题材/` mirror also has `.txt` and `.docx`
- core character names, relationship labels, and twist logic match across all layers

## Resources

- `scripts/init_project_package.py`
  Use to create the standard package directory and starter files.
- `scripts/sync_delivery_output.py`
  Use to mirror `推文成稿` into `成稿输出`, and in batch mode also mirror into the centralized `推文批量成稿/题材/` directory with `.docx`.
- [references/package-structure.md](references/package-structure.md)
  Read for exact file purposes and naming.
- [references/story-writing-rules.md](references/story-writing-rules.md)
  Read for story-shaping and push-manuscript constraints.
- [references/animation-adaptation-rules.md](references/animation-adaptation-rules.md)
  Read for storyboard and video-generation compatibility.
