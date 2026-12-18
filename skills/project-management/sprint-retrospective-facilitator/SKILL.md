---
name: sprint-retrospective-facilitator
display_name: Sprint Retrospective Facilitator
author: AWS
description: "Facilitate a blameless sprint retrospective by recommending a format, writing a timed facilitation plan, clustering raw notes or a Slack or Teams thread into anonymized themes, checking last retro's action items, and agreeing on 1 to 3 owned SMART actions, creating tracker items only after approval. Use when asked to 'run a retro', 'plan our retrospective', 'pick a retro format', 'summarize retro notes', 'follow up on retro action items', or 'srf help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the optional connectors; verify which are available and note reduced capability for any that are missing."
icon: assets/refresh-ccw.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: team
    description: "Team name, used in the title of the facilitation plan and summary"
    type: string
    required: true
  - name: retro_format
    description: "Retrospective format to use, or auto to let the skill recommend one (default: auto)"
    type: choice
    options: [auto, start-stop-continue, 4ls, sailboat, mad-sad-glad]
    required: false
    default: auto
  - name: project
    description: "Optional Jira project key or Asana project name where previous retro action items live and new ones should be created"
    type: string
    required: false
  - name: notes_file
    description: "Optional file with raw retro notes, sticky-note export, or survey responses (TXT, CSV, XLSX, DOCX, or PDF)"
    type: path
    required: false
  - name: duration_minutes
    description: "Length of the retro meeting in minutes (default: 60)"
    type: number
    required: false
    default: 60
tools: [file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab]
checksum: "sha256:d46763301fa3bba7ab80aad08985cc8face32f2f86b7e1fe704adf030f4739d7"
id: "8bea20e9-021f-448c-9a65-0e99e85ca19e"
---

## Overview

Helps a scrum lead or team lead run a retrospective that ends in change, not just conversation. It recommends a format that fits the sprint, writes a timed facilitation plan with prompts, and turns raw notes (from a file, pasted text, or a Slack or Teams thread) into clustered, anonymized themes. It checks whether last retro's action items were done, then helps the team agree on 1 to 3 specific, owned improvement actions. It is blameless by design and creates tracker items only after the user approves them.

## Workflow

<Goal>
Deliver a retro the team can act on: a facilitation plan suited to the sprint, clustered themes with anonymized evidence, a status check of previous action items, and 1 to 3 SMART improvement actions, each with a single owner and a due date.
</Goal>

<Definitions>

<Definition - Retro Formats>
- start-stop-continue: what to start, stop, and keep doing. Good default for new teams.
- 4ls: Liked, Learned, Lacked, Longed for. Good after a learning-heavy sprint.
- sailboat: wind (helps), anchors (slows), rocks (risks ahead), island (goal). Good when the team needs to look ahead.
- mad-sad-glad: emotional check-in. Good after a stressful or tense sprint.
</Definition - Retro Formats>

<Definition - SMART Action>
Specific (one concrete change), Measurable (how the team will know it worked), Assigned (one owner who volunteered or the team agreed on), Realistic (fits in one sprint), Time-bound (due date or the next retro).
</Definition - SMART Action>

<Definition - Theme>
A cluster of 2 or more notes that describe the same underlying cause or effect. Each theme has a neutral name, a note count, the format category, and up to 3 anonymized example quotes. A single note stays unclustered, and notes with different causes stay in different themes even if they touch the same area.
</Definition - Theme>

</Definitions>

<Rules>
1. Never create, edit, or close tracker items and never post to Slack or Teams without explicit user approval of the exact content and destination.
2. Never fabricate notes, quotes, or action item status. If data is missing, ask for it or label the value as an assumption.
3. Stay blameless and focus on the system of work (process, tools, handoffs, environment): never attribute a problem to a named person, and rewrite blaming language into a description of the process or system.
4. Anonymize every quote: remove names, handles, and identifying details before showing or saving it.
5. Recommend no more than 3 improvement actions anywhere, in chat replies as well as files, and each must meet <Definition - SMART Action>. Don't add alternatives or extra options; if another idea is worth keeping, mention it as a note on one of the 3.
6. Never assign an action owner yourself. Owners come from the user or the team.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Slack and Teams threads include reactions, bot messages, and side chatter. Keep only substantive human messages, and drop duplicates that were quoted or re-shared.
- Previous retro actions are often labeled inconsistently (retro, retrospective, kaizen, improvement). Search several labels or ask the user which one the team uses.
- Status names differ per Jira workflow (Done, Closed, Resolved) and Asana task completion is only complete or incomplete. Map statuses before reporting.
- Asana has no native sprints. Ask which section, tag, or milestone marks retro actions.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the srf command menu."
tools=[]
triggers=["srf help", "srf", "User asks what the retrospective facilitator can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `srf help`, `srf plan`, and `srf synthesize`, each with a one-line description.
   If fails: Re-render from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Plan Retro
description="Recommend a retro format and produce a timed facilitation plan with prompts."
tools=[file_read, run_python, file_write, open_in_session_tab]
triggers=["srf plan", "plan our retrospective", "run a retro", "pick a retro format", "retro ideas"]
>

1. [Agent] Read the `## Pre-requisites` in assets/README.md and verify which optional dependencies are connected: a Jira or Asana connector, and a Slack or Teams connector. None is required for planning; record what is available for the action check.
   Validate: The available connectors are recorded.
   If fails: Continue without connectors and tell the user previous action items must be pasted or provided as a CSV or XLSX export.

2. [Ask user] Ask how the sprint went in one or two sentences (smooth, stressful, learning-heavy, goal missed), confirm {{retro_format}} and {{duration_minutes}}, and ask where to save the plan file.
   Validate: The user gives a sprint mood or accepts the defaults.
   If fails: Use start-stop-continue and a 60-minute plan, and label it as an assumption. If no save location is given, save to the session's working folder and tell the user the path.

3. [Think] If {{retro_format}} is auto, pick a format from <Definition - Retro Formats> that fits the sprint mood. Plan the time split: set the stage, gather data, generate insights, decide actions, close.
   Validate: One format is chosen with a one-line reason, and the five time blocks add up to {{duration_minutes}}.
   If fails: Use start-stop-continue and split the time evenly across the five blocks.

4. [Agent] Write the plan following <Resource key="facilitation-plan-template"> to an HTML file in the location from step 2 and open it with open_in_session_tab.
   Validate: The plan has a timed agenda, prompts per category, and a working agreement reminder.
   If fails: Present the plan as Markdown in chat.

</Workflow - Plan Retro>

<Workflow - Synthesize Retro
description="Cluster retro notes into themes, check previous action items, and agree on SMART actions."
tools=[file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab]
triggers=["srf synthesize", "summarize retro notes", "cluster retro feedback", "what came out of the retro", "follow up on retro action items"]
>

1. [Agent] Read the `## Pre-requisites` in assets/README.md and verify which optional dependencies are connected: a Jira or Asana connector, and a Slack or Teams connector. Read {{notes_file}} if provided, or ask for pasted notes or a Slack or Teams thread link. When reading a thread, keep requesting pages and replies until the whole thread is read.
   Validate: At least one source of notes is read.
   If fails: Stop. Tell the user this workflow needs retro notes as a file, pasted text, or a Slack or Teams thread (see the connector setup link in assets/README.md), and ask for one.

2. [Agent] If a tracker is connected, read open and recently closed items labeled or sectioned as retro or improvement actions from the last two retros, with status and last update date, paging through results until all are read. Use {{project}} if it is set; otherwise search the connected tracker for those labels or sections, and ask the user which project to use if more than one matches.
   Validate: Each previous action has a mapped status (done, in progress, not started).
   If fails: Ask the user to paste previous actions or confirm the label, and mark the check as skipped.

3. [Agent] Clean the notes, anonymize them per Rule 4, and cluster them into themes per <Definition - Theme> with run_python or reasoning. Rewrite blaming notes per Rule 3.
   Validate: Every note is in one theme or listed as unclustered, and no names remain.
   If fails: Present the raw anonymized notes grouped by format category and ask the user to help group them.

4. [Think] Rank themes by note count and impact on the sprint goal. If a theme matches a previous action that is still open, call it a recurring theme and link the two. Draft up to 3 candidate actions per <Definition - SMART Action> that address the top themes and any unfinished previous action that still matters.
   Validate: There are 1 to 3 candidate actions, each tied to a named theme or previous action, with no owner filled in (Rule 6).
   If fails: Offer one candidate action for the top theme and ask the team to propose the rest.

5. [Ask user] Present the themes, the previous action status, and the candidate actions. Ask the team to choose up to 3, name an owner and due date for each, say whether to create tracker items or post the summary, and say where to save the summary file.
   Validate: Each chosen action has an owner and a due date from the user.
   If fails: Keep the actions as drafts without owners and stop after writing the summary. If no save location is given, save to the session's working folder and tell the user the path.

6. [Agent] Write the summary following <Resource key="retro-summary-template"> to an HTML file in the location from step 5 and open it with open_in_session_tab.
   Validate: The summary has themes, previous action status, and the agreed actions.
   If fails: Present the summary as Markdown in chat.

7. [Decide] Did the user approve tracker items or a chat post?
   - Tracker items approved and a tracker is connected: continue to step 8.
   - Tracker items wanted but no tracker is connected: tell the user no items were created, give the agreed actions as a list or CSV (title, owner, due date) to create by hand or after connecting Jira or Asana under Customize > Connectors, then go to step 9 if a chat post was approved, or stop.
   - Only a chat post approved: skip to step 9.
   - Neither: stop. The summary stays as a file.
   Validate: Exactly one branch is chosen from the user's reply in step 5.
   If fails: Treat the reply as declined and stop, telling the user the summary stays a file.

8. [Agent] Create only the approved action items in {{project}} with the agreed title, owner, due date, and retro label.
   Validate: Each approved item exists and no other item changed.
   If fails: Report which items were created and give the user the rest to create by hand.

9. [Agent] If a chat post was approved, post the approved summary text to the approved Slack or Teams destination.
   Validate: The post succeeded, or no post was approved.
   If fails: Give the user the text to paste themselves.

</Workflow - Synthesize Retro>

</Instructions>

<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="facilitation-plan-template">assets/facilitation-plan-template.md</Resource>
<Resource key="retro-summary-template">assets/retro-summary-template.md</Resource>
</Resources>
