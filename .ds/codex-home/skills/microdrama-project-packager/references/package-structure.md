# Package Structure

## Standard Layout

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

## Batch Delivery Mirror

For batch jobs, keep a separate centralized mirror outside the project folders:

```text
推文批量成稿/
└── 题材/
    ├── （40集）项目名.txt
    └── （40集）项目名.docx
```

Treat this centralized folder as a delivery convenience layer for browsing or handing off many finished titles at once.
Do not edit it as the source of truth.

## File Purpose

### `01_核心设定.md`

- one-line selling point
- genre positioning
- protagonist and antagonist identities
- hidden gimmick
- core爽点

### `02_40集情绪大纲.md`

- 40 episode one-line beats
- clear stage escalation
- hook focus per episode

### `00_40集分集剧本卡.md`

- production bridge between outline and full manuscript
- one episode per line item
- include scene, conflict, reversal, and hook

### `（40集）项目名.txt`

- full push-article prose manuscript
- use:
  - `第X集：标题`
  - body text
  - `【下集钩子】`

### `成稿输出/（40集）项目名.txt`

- mirrored delivery manuscript
- keep it in sync with the latest approved `推文成稿`
- treat this as the shareable plain-text output

### `成稿输出/（40集）项目名.docx`

- exported delivery document
- generate from the mirrored `成稿输出` txt when the environment supports conversion
- prefer deterministic export over hand editing the docx directly

### `推文批量成稿/题材/（40集）项目名.txt`

- centralized plain-text mirror for batch delivery
- sync from the latest approved project manuscript
- useful when the user wants all finished titles in one place

### `推文批量成稿/题材/（40集）项目名.docx`

- centralized docx mirror for batch delivery
- generate from the centralized txt mirror or from the same approved source text
- keep naming identical to the project-level delivery output

### `01_视觉风格圣经.md`

- global visual direction
- color, lighting, texture, mood
- environment complexity
- subtitle and motion notes

### `02_角色形象设定.md`

- each core character's stable appearance
- age, body type, hair, face, signature clothing, accessories
- emotional expression and signature pose

### `03_第01-40集故事板提示.md`

- animation-ready prompt sheet
- one block per episode
- key frames and motion breakdown

## Naming Rules

- Keep file names deterministic.
- Keep Chinese titles in project folder names unless the user requests otherwise.
- Keep the manuscript file prefixed with `（40集）`.
- Keep `推文成稿` as the editable source and `成稿输出` as the delivery mirror.
- For batch work, keep `推文批量成稿/题材/` as the centralized mirror, not the source.
- Do not scatter related files across random folders.
