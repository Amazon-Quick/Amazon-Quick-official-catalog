---
title: What are skills?
description: How a skill teaches an AWS Quick agent to do a task, how Quick loads it, and what a skill needs to run, such as system tools, your data, and connectors.
---

# What are skills?

You probably explain some tasks to an AI agent the same way every time, such as how to format a report or which steps to follow before a customer call. A skill captures that explanation once. In AWS Quick, a [skill](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html) is a reusable set of instructions that teaches an agent how to do a specific task, and Quick applies it whenever that task comes up. In this post, you learn what's inside a skill, how Quick decides when to load it, and what a skill needs from your account to run.

## What's inside a skill

A skill is a folder with a Markdown file named `SKILL.md` at its root. The file starts with frontmatter, the settings between two `---` lines. The frontmatter holds the skill's name and description, plus settings such as the inputs it asks for and the tools it uses. Below the frontmatter are the instructions: the goal, the rules, and the step-by-step workflows Quick follows when the skill is active. The folder can also hold scripts, reference files, assets, and test cases that the instructions use. Figure 1 shows each part in Markdown to DOCX, a catalog skill that converts Markdown files to Word documents, next to the order in which Quick loads them.

![The markdown-to-docx folder, with SKILL.md and its optional folders, beside the stages in which Quick loads it.](assets/images/skill-anatomy.png)

*Figure 1: The Markdown to DOCX skill from the catalog, and how Quick loads it*

The following frontmatter is from Markdown to DOCX, shortened to its first input:

```yaml
---
name: markdown-to-docx
display_name: Markdown to DOCX
description: "Convert markdown documents to professionally formatted Word (.docx) files. ..."
tools: [run_python, file_read, file_write, open_in_session_tab]
inputs:
  - name: source_path
    description: Path to the markdown file to convert
    type: path
---
```

Catalog skills follow the open [Agent Skills specification](https://agentskills.io/specification). The specification caps a name at 64 characters and a description at 1,024, and it recommends keeping the instructions under 5,000 tokens.

## How Quick loads a skill

Quick doesn't load every skill you've installed into every conversation. It [loads skills in two stages](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html#how-quick-loads-skills). First, it reads only each skill's name and description, so it knows when a skill is relevant. When your request matches a description, or you name the skill, Quick reads the full instructions and follows them. It opens the skill's other files only when a step needs them. Loading a skill in stages like this is called progressive disclosure.

Progressive disclosure leaves room in the agent's context window for your work. The context window is the amount of text a model can read and write in one request, measured in tokens, which are words or parts of words. Say you've installed 20 skills, each with about 2,000 words of instructions and 5,000 more in scripts and reference files. Loading all of them in full would put about 140,000 words into every conversation before you typed a question. With progressive disclosure, Quick starts with 20 names and descriptions of about 100 words each. Figure 2 shows how one answer uses the window.

![A grid of squares for a 200,000-token context window, with one answer using 36,400 tokens and the rest left open.](assets/images/context-window.png)

*Figure 2: Everything the agent reads and writes for one answer shares one context window*

In that example, the system instructions, the descriptions of 20 skills, one matched `SKILL.md`, the conversation, the tool results, and the answer together use 18% of the window.

This is also why the description matters so much. Someone who doesn't know a skill's name gets it only when the description matches the words they use. A good description says what the skill does and lists the phrases people ask with.

## System skills and the skills you add

Much of what Quick does by default comes from [system skills](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html#builtin-skills), which come with AWS Quick and carry a **System** badge. They create documents, presentations, and spreadsheets, browse the web, run code, and transcribe audio, among other tasks. You can turn a system skill on or off, but you can't edit, share, or delete it.

The skills you add come from three places. You can create your own from chat, a file, or a folder. You can add a skill someone in your organization shared with you. Or you can install one from this catalog, as [How to install skills or plugins in Quick?](install.md) describes. To change a catalog skill for your own work, duplicate it in Quick, and the copy is yours to edit.

## What a skill needs to run

A skill points to the tools it needs rather than containing them, and Quick makes those tools available when the skill activates. A skill can depend on any of the following:

- **System tools** are built into AWS Quick, such as code execution and web search. They're available by default, though you or an administrator can turn one off. See [System tools](https://docs.aws.amazon.com/quick/latest/userguide/system-tools-desktop.html).
- **Your data in Quick**, such as a [space](https://docs.aws.amazon.com/quick/latest/userguide/working-with-spaces.html), a [knowledge base](https://docs.aws.amazon.com/quick/latest/userguide/knowledge-base-integrations.html), or a Quick Sight [dataset](https://docs.aws.amazon.com/quick/latest/userguide/working-with-datasets.html) or [dashboard](https://docs.aws.amazon.com/quick/latest/userguide/working-with-dashboards.html). A skill that reports on a dataset needs you to have access to that dataset.
- **Connectors** link Quick to other applications, so a skill can read data and take action there.

Connectors come in different kinds, and where you set one up depends on its kind:

- **Built-in cloud connectors**, such as Microsoft Outlook, Slack, Jira, QuickBooks, and Salesforce, work on every device where you use Quick. See [Integration-specific guides](https://docs.aws.amazon.com/quick/latest/userguide/integration-guides.html).
- **Remote MCP servers and APIs** reach a partner's service or one your team deploys, after someone sets them up as a cloud connector. See [MCP integration](https://docs.aws.amazon.com/quick/latest/userguide/mcp-integration.html) and [OpenAPI integration](https://docs.aws.amazon.com/quick/latest/userguide/openapi-integration.html).
- **Local connectors**, such as an MCP server that runs on your own computer, are available only while that computer is on and connected. See [Local connectors](https://docs.aws.amazon.com/quick/latest/userguide/local-connectors.html).

A skill doesn't bring its connectors with it. If you install a skill that drafts email in Outlook and you haven't connected Outlook, the steps that need it can't run. The skill's catalog page lists the connectors it works with. When several skills share a connector, a [plugin](plugins.md) installs them together and asks you to connect it once.

## Built for AWS Quick

Catalog skills follow the Agent Skills specification, so other agents that read the format can open them. They're written for AWS Quick, though. A skill's frontmatter lists the AWS Quick tools it uses, such as `run_python` or `file_read`, and another agent might not have those tools.

## Next steps

Now that you know what a skill is and what it needs, [search the catalog](skill-catalog.md) for one that fits your work, and [install it](install.md). To see how skills, agents, and your data fit together, read [How skills and agents work in AWS Quick](https://aws.amazon.com/blogs/machine-learning/how-skills-and-agents-work-in-aws-quick/). To build a skill your team can rely on, read [How to build production skills](build-skills.md).
