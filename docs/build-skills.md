---
title: How to build production skills
description: Build AWS Quick skills that work for the people you share them with, using the Skill Architect skill and the same release cycle software teams use.
---

# How to build production skills

A skill you build from a short description or a finished conversation often works well for you. Then you share it, and it breaks for a teammate whose account doesn't have your folder, your channel, or your connector. A skill is a software artifact. Agents follow its instructions, and it can run code and take action in other applications through connectors. It needs the same care as any software you hand to someone else. In this post, you learn what a production skill needs. You also learn how the [Skill Architect](https://github.com/Amazon-Quick/amazon-quick-official-catalog/tree/main/skills/aws-quick/skill-architect) skill in this catalog builds one with you, through the release cycle that software teams use.

## Why a skill needs testing

Take a finance skill that balances a ledger with a Python script. If the script adds the decimal fractions `0.1 + 0.2`, the result is `0.30000000000000004`, and the ledger no longer balances. The same bug can appear in any application, and testing usually finds it before release. A skill that runs whatever the agent generated, with nothing checking the result, carries that bug to everyone who installs it.

The practices below come from software engineering. You don't need to know them to build a skill, because Skill Architect applies them for you, but knowing them helps you review what it writes.

## What a production skill needs

A production skill has these qualities:

- **A precise name and description.** Quick decides which skill to load from the name and description, so they decide whether anyone who doesn't know the skill's name ever gets it.
- **Short instructions, with detail in files.** Keep `SKILL.md` under about 5,000 tokens, and move long references, examples, and scripts into folders that load only when a step needs them.
- **Scripts for fragile steps.** Use a tested script for calculations and changes to data, instead of letting the model improvise them.
- **Guardrails for side effects.** A skill that only reads is stateless. A skill that sends email, updates records, or makes payments is stateful, and it needs a confirmation or a check before each change.
- **A check and a failure path for each step**, so the agent stops and says what went wrong instead of passing bad output along.
- **Inputs instead of fixed values**, and **documented dependencies**, so the skill works in someone else's account.

Two of these qualities show clearly in an example. The following description works for you, because you ask for the skill by name, but it gives Quick little to match against anyone else's request:

```yaml
description: "Status update helper."
```

A better description says what the skill does and lists the phrases people use when they ask for it:

```yaml
description: "Prepare a weekly status update from your notes using the team template. Use when asked for a 'weekly update', 'status report', 'what I did this week', or any request to summarize the week's work."
```

{% raw %}

Values that change from person to person belong in inputs, not in the steps. When a teammate runs the first step below, Quick looks for notes in a folder that exists only on your computer and posts to your channel instead of theirs. The second step asks each person for their own values:

```markdown
1. [Agent] Read the notes in /Users/me/notes and post the update to #my-team.

1. [Agent] Read the notes in {{notes_folder}} and post the update to {{channel}}.
```

{% endraw %}

## Build with Skill Architect

Skill Architect is a skill for building other skills. It carries a written standard for AWS Quick skills in its own files, and it turns the qualities above into rules that Quick builds against. To start, install it from the catalog, as [How to install skills or plugins in Quick?](install.md) describes. Then enter `sa help` in a conversation to see its commands. `sa` is its command prefix, and every skill it builds gets a prefix and help menu of its own.

Skill Architect can start from a description of a task, a design document, or a runbook or agent prompt you already use. It can also turn a multi-step task you just finished in a conversation into a skill. It asks for your decision at each point that matters, such as the skill's name and description, so you can build in small steps and review each one.

## Follow the release cycle

Building a production skill is a cycle. You design, Quick plans and builds with Skill Architect, you review, Quick saves, audits, and evaluates, and you test and publish. Every later change goes around the cycle again, so each published version passes the same checks. Figure 1 shows who does each step.

![A ring of steps from Design to Publish, colored by whether you or Quick with Skill Architect does each one.](assets/images/skill-release-cycle.png)

*Figure 1: The release cycle of a skill, and who does each step*

- **Design.** Write down what the skill does, who it's for, the data and connectors it uses, and the requirements you test it against. A design document gives every later step something to check against.
- **Plan and build.** Enter `sa plan` with your design attached. Skill Architect checks your tools, connectors, and existing skills before it writes anything, asks you to approve the plan, the name, and the description, and then writes the skill with `sa build`.
- **Review.** Read the draft before it's saved. Check that each step does what your design says, and that every step with a side effect asks first.
- **Save and audit.** `sa save` saves the skill and audits it. The audit runs a script that checks structure, such as required fields, failure paths, listed tools, and the checksum, and then Quick reads the skill for what needs judgment. It also looks for security problems, such as hidden instructions and links the skill fetches while it runs. Run `sa audit` again after you edit a skill's files yourself.
- **Evaluate.** `sa eval` runs realistic requests with the skill and without it, each in a separate session that can't see the conversation where you built it. The scorecard shows the pass rate, the checks that got worse since the last run, and how consistent the results are across repeats. Change one thing between rounds, so you know which change made the difference.
- **Test.** Try the skill on your real data against each requirement in your design.
- **Publish.** A skill you own has a draft and a [published version](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html#skill-draft-published). Publishing replaces the live version for everyone you shared it with. Write release notes that say what changed and why, up to 500 characters, so anyone can later find which version changed a result.

When an audit or evaluation check fails, go back to Build. After you publish, the next change starts the cycle again in your draft, such as a new threshold or a fix someone asks for. People keep running the published version until you publish the next one.

## What the checks don't cover

An evaluation shows how the skill does on the requests you wrote, not on every request people will send, and the audit reports problems without promising a skill is safe. Add a test case each time someone finds a request the skill gets wrong, and keep testing in the account and with the connectors your teammates use.

## Next steps

Pick one task you explain every week, write a short design for it, and enter `sa plan`. To build a skill step by step with Skill Architect, try the workshop [Build production agent skills on AWS Quick](https://catalog.us-east-1.prod.workshops.aws/workshops/81cb0167-8214-4a0b-8e88-9af25f8e491c/en-US). For how skills, agents, and spaces work together, read [How skills and agents work in AWS Quick](https://aws.amazon.com/blogs/machine-learning/how-skills-and-agents-work-in-aws-quick/). Then watch [Encode Your Enterprise with Agents & Skills on AWS Quick](https://www.youtube.com/watch?v=m9gN2GapOps), which ends with a demo of Skill Architect. To tie a skill to an agent of its own, try the [personal agent architect module](https://catalog.us-east-1.prod.workshops.aws/workshops/a8484e57-2e30-40ee-bd98-0122f0d05acc/en-US/2000-build-your-personal-setup/2100-run-personal-agent-architect). If you find a problem with a catalog skill, [open an issue](https://github.com/Amazon-Quick/amazon-quick-official-catalog/issues).
