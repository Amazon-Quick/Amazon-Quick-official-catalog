---
name: sprint-health-report
display_name: Sprint Health Report
author: AWS
description: "Report on the health of an active or just-closed Jira or Asana sprint with a burndown or burnup chart, committed vs done, carryover, scope change, blocker aging, stuck items, and a goal-at-risk call, team-level only and posting to chat only after approval. Use when asked to 'check sprint health', 'how is the sprint going', 'are we on track this sprint', 'is the sprint goal at risk', 'what is stuck in the sprint', or 'shr help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the required and optional connectors; verify each is available and stop if a required one is missing."
icon: assets/activity.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: project
    description: "Jira project key or board name, or Asana project name, that holds the sprint"
    type: string
    required: true
  - name: sprint
    description: "Sprint name or ID, or the Asana section, tag, or milestone used as the sprint (default: the active sprint, or the most recently closed one)"
    type: string
    required: false
  - name: chart_type
    description: "Progress chart to draw (default: burndown)"
    type: choice
    options: [burndown, burnup]
    required: false
    default: burndown
  - name: stuck_days
    description: "Working days (weekends excluded) an item can stay in one in-progress status before it is flagged as stuck (default: 3)"
    type: number
    required: false
    default: 3
  - name: sprint_file
    description: "Optional CSV or XLSX sprint export with status history to use when no tracker connector is available"
    type: path
    required: false
tools: [file_read, run_python, file_write, open_in_session_tab, get_current_time]
checksum: "sha256:f5e52af61f4f52918e15fb43f4b184b41437d976b0b227aa3d408679797e342d"
id: "01d232c6-69e1-4449-a7fc-e1880063c763"
---

## Overview

Gives a scrum lead or engineering manager an honest, data-backed view of a sprint in a few minutes. It reads the sprint from Jira or Asana, rebuilds the daily remaining work from status history, draws a burndown or burnup chart, and compares what was committed with what is done. It shows carryover, scope added or removed after the sprint started, open blockers with their age, and items stuck in one status too long, then states whether the sprint goal is at risk and why. All metrics are team-level. Nothing is posted to chat without approval.

## Workflow

<Goal>
Produce an HTML sprint health report and a short chat summary that surface problems early enough for the team to adjust: progress chart, committed vs done, carryover, scope change, blocker aging, stuck items, and a clear yes or no on whether the sprint goal is at risk, with the reason. Every number traces to tracker data or a labeled assumption.
</Goal>

<Definitions>

<Definition - Committed Scope>
Items (and their estimates) in the sprint at the moment it started. Items added later are scope added. Items removed before the end are scope removed. Report both in items and in the estimate unit.
</Definition - Committed Scope>

<Definition - Carryover>
For a closed sprint: committed or added items not done at sprint end. For an active sprint: items not done that cannot reach done by the end at the current daily completion rate.
</Definition - Carryover>

<Definition - Stuck Item>
An item in an in-progress status (not to-do, not done) whose last status change is {{stuck_days}} or more working days ago (weekends excluded). A blocker is an item flagged, labeled blocked, or with an open blocking link; its age is working days since it became blocked.
</Definition - Stuck Item>

<Definition - Goal At Risk>
Yes when any of these hold: remaining work exceeds the ideal line by more than 20 percent with less than half the sprint left; an item needed for the sprint goal is blocked or stuck; net scope added exceeds 15 percent of committed scope. Otherwise No. Always state which condition triggered the answer.
</Definition - Goal At Risk>

</Definitions>

<Rules>
1. Never change the tracker and never post to Slack or Teams without explicit user approval of the exact content and destination.
2. Never fabricate data points. If status history or estimates are missing, say so, use item counts, or label values as assumptions.
3. Report team-level metrics only. Never rank, compare, or single out individuals, and do not show per-person throughput.
4. Derive the goal-at-risk answer only from <Definition - Goal At Risk>, never from impression.
5. State the estimate unit used (story points, hours, or item count), the unit for blocker and stuck ages, and the data cutoff. The cutoff is today (from get_current_time) or the date the user gives, never the date of the latest tracker event; show the last tracker update separately if it is older.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Jira estimate fields vary by board (the story points field name can differ across instances, or time tracking is used). Use the field the board's estimation setting uses.
- Status names differ per Jira workflow. Map each status to to-do, in progress, or done by its status category, not by its name.
- Subtasks can double count the parent's estimate. Count estimates at one level only.
- Asana has no native sprints and no status field with a change history. Confirm which section, tag, or milestone marks the sprint, and use section moves and completion events from the task activity when available.
- Items reopened after done break burndown lines. Treat a reopen as remaining work again from the reopen date.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the shr command menu."
tools=[]
triggers=["shr help", "shr", "User asks what the sprint health report can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `shr help` and `shr report`, each with a one-line description.
   If fails: Re-render from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Sprint Health
description="Analyze an active or just-closed sprint and produce a health report with a goal-at-risk call."
tools=[file_read, run_python, file_write, open_in_session_tab, get_current_time]
triggers=["shr report", "check sprint health", "how is the sprint going", "sprint burndown", "are we on track this sprint", "is the sprint goal at risk", "what is stuck in the sprint"]
>

1. [Agent] Read the `## Pre-requisites` in assets/README.md and verify each dependency: whether a Jira or Asana connector is connected, and whether a Slack or Teams connector is connected. If neither tracker is connected and {{sprint_file}} is provided, read the file instead. Get the current time with get_current_time.
   Validate: A tracker connector is connected, or a sprint export was read. A missing Slack or Teams connector is noted as reduced capability (no chat post).
   If fails: Stop. Tell the user this skill needs the Jira or Asana connector, which they can add under Customize > Connectors (see also the connector setup link in assets/README.md), or a CSV/XLSX sprint export with status history, and ask for one.

2. [Agent] Read {{sprint}} in {{project}} (or the active or most recent sprint): start and end dates, sprint goal, and every item ever in the sprint with type, estimate, status, status change history, added and removed dates, blocked flag or links, and parent. If the tracker returns items or history in pages, keep requesting pages until every item and its full history are read.
   Validate: Sprint dates and at least one item are returned.
   If fails: Ask the user to confirm the project, board, or sprint name, then retry once. Stop if it still fails.

3. [Agent] With run_python, compute committed scope, scope added and removed per <Definition - Committed Scope>, done vs not done, carryover per <Definition - Carryover>, daily remaining or completed work, and stuck items and blocker ages per <Definition - Stuck Item>. Draw the {{chart_type}} chart with an ideal line, and place the data cutoff marker at the cutoff date from Rule 5, the same date its label shows. Any scope line on the chart steps up or down on the dates items were added or removed, so it ends at the current scope from <Definition - Committed Scope>.
   Validate: Each metric is a number with its unit, and the chart image or SVG was created.
   If fails: Report the metrics that were computed, list what is missing, and skip the chart.

4. [Think] Evaluate <Definition - Goal At Risk> against the computed values and the sprint goal. Note the triggering condition and the one or two actions most likely to recover the goal (unblock, swarm, descope).
   Validate: The answer is Yes or No, and it names the condition from <Definition - Goal At Risk> that set it (or that none held).
   If fails: Report the goal-at-risk answer as undetermined, list the missing values, and continue.

5. [Agent] Write the report following <Resource key="sprint-health-template"> to an HTML file with the chart embedded and open it with open_in_session_tab. Save it where the user asked; if they did not say, save to the session's working folder and tell them the path. Show a summary of 5 lines or fewer in chat, counting every line including any title or header.
   Validate: The report has every template section and no per-person metrics, and the summary is 5 lines or fewer counted line by line, title included. If it's longer, combine or shorten lines until it fits while keeping the required facts.
   If fails: Present the report as Markdown in chat.

6. [Ask user] Ask whether to post the summary to Slack or Teams, showing the exact text and asking for the destination. The text shown is the step 5 summary, still 5 lines or fewer, title included.
   Validate: The user approves with a destination, edits, or declines.
   If fails: Stop. The report stays as a file.

7. [Decide] Did the user approve a chat post?
   - Yes: continue to step 8.
   - No: stop.
   Validate: Exactly one branch is chosen from the user's reply in step 6.
   If fails: Treat the reply as declined and stop.

8. [Agent] Post the approved summary text, exactly as approved with no added header or footer, to the approved Slack or Teams destination. If the wording must change, show the new text and get approval again first.
   Validate: The post succeeded.
   If fails: Give the user the text to paste themselves.

</Workflow - Sprint Health>

</Instructions>

<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="sprint-health-template">assets/sprint-health-template.md</Resource>
</Resources>
