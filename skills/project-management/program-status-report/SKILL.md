---
name: program-status-report
display_name: Program Status Report
author: AWS
description: "Build a weekly program status roll-up across Jira or Asana workstreams with criteria-based RAG, milestone slip against baseline, highlights, lowlights, risks, asks, next week's plan, and changes since last week, posting to chat only after approval. Use when asked to 'write the weekly status report', 'TPM roll-up', 'RAG status across workstreams', 'milestone slip report', 'what changed since last week's status', or 'psr help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the required and optional connectors; verify each is available and stop if a required one is missing."
icon: assets/file-chart-column.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: program
    description: "Program name, used in the report title"
    type: string
    required: true
  - name: workstreams
    description: "Workstreams to include, each as a Jira project key or epic key, or an Asana project name, separated by commas"
    type: string
    required: true
  - name: baseline_file
    description: "Optional file with milestones and baseline dates per workstream (CSV, XLSX, or DOCX) when baselines are not in the tracker"
    type: path
    required: false
  - name: previous_report
    description: "Optional last week's status report (HTML, DOCX, PDF, or Markdown) to carry forward and compare against"
    type: path
    required: false
  - name: export_file
    description: "Optional CSV or XLSX export of workstream items to use when no tracker connector is available"
    type: path
    required: false
tools: [file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab, get_current_time]
checksum: "sha256:31384bd543fa7a1f1d85471275b3b38d91c94afefd76409de9a082ef994bc95a"
id: "52f4657f-2a77-43e6-a692-bb060ec75234"
---

## Overview

Helps a technical program manager produce a consistent weekly status report across several workstreams in under an hour. It reads each workstream from Jira or Asana, compares milestone forecasts with baseline dates, and assigns Red, Amber, or Green from explicit criteria instead of gut feel. It adds highlights, lowlights, top risks and issues, asks and decisions needed, and next week's plan. When last week's report is provided, it carries forward open items and shows what changed. The report is a draft until the user approves it, and it posts to chat only on approval.

## Workflow

<Goal>
Produce a one-page weekly program status report: an overall RAG and one per workstream, each with its triggering criterion; a milestone table with baseline, forecast, and slip in days; highlights; lowlights; top risks and issues; asks and decisions with owners and dates; next week's plan; and a delta column against last week.
</Goal>

<Definitions>

<Definition - RAG Criteria>
- Green: every milestone forecast is on or before baseline (slip 0 days), no open issue rated high, and no ask overdue.
- Amber: any milestone slip of 1 to 10 working days, or a high risk without a mitigation owner, or a dependency late but with a recovery plan.
- Red: any milestone slip over 10 working days, a launch or external date at risk, or a blocking issue with no recovery plan.
The worst workstream sets the overall RAG unless the user states a different rule. These are default thresholds; the user may override them at the start.
</Definition - RAG Criteria>

<Definition - Milestone Slip>
Slip in days = forecast date minus baseline date, in working days. Forecast comes from the tracker due date or target date, or from the user. A milestone without a baseline is reported as no baseline, not as on track.
</Definition - Milestone Slip>

<Definition - Delta>
Change versus the previous report: RAG moved (for example Green to Amber), slip changed by N days, risk new or closed, ask resolved or still open.
</Definition - Delta>

</Definitions>

<Rules>
1. Never post to Slack or Teams and never change the tracker without explicit user approval of the exact content and destination.
2. Never fabricate dates, statuses, or progress. Label any value that comes from an assumption or from the user rather than the tracker.
3. Derive every RAG from <Definition - RAG Criteria> and show the criterion that set it. Never assign a RAG because it feels right, and never soften a Red without the user changing the criteria or the data.
4. Report slip in days against the baseline; never silently move a baseline. Re-baselining is shown as a change with the user's reason.
5. Every ask or decision needs an owner role and a needed-by date.
6. Write for busy executives: short, factual, and decision oriented, and state bad news directly.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Jira milestone dates can live in different fields depending on setup (due date, a target end date field, or a fix version release date). Confirm which field holds the milestone date.
- Status names differ per Jira workflow. Use status category (to-do, in progress, done), not status names, when computing progress.
- Subtasks and child issues can double count progress. Count one level only.
- Asana milestones are tasks marked as milestones, and projects can carry their own status update with a color. Treat the project status color as an input, not the RAG.
- Last week's report may use different workstream names. Match by key or ask the user before computing deltas.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the psr command menu."
tools=[]
triggers=["psr help", "psr", "User asks what the program status report can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `psr help` and `psr report`, each with a one-line description.
   If fails: Re-render from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Weekly Program Status
description="Roll up several workstreams into a weekly status report with criteria-based RAG, milestone slip, and deltas."
tools=[file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab, get_current_time]
triggers=["psr report", "write the weekly status report", "program status", "TPM roll-up", "weekly program update", "RAG status across workstreams", "milestone slip report"]
>

1. [Agent] Read the `## Pre-requisites` in assets/README.md and verify each dependency: whether a Jira or Asana connector is connected, and whether a Slack or Teams connector is connected. If neither tracker is connected and {{export_file}} is provided, read the file instead. Get the current date with get_current_time.
   Validate: A tracker connector is connected, or an export file was read. A missing Slack or Teams connector is noted as reduced capability (no chat post).
   If fails: Stop. Tell the user this skill needs the Jira or Asana connector (see the connector setup link in assets/README.md) or a CSV/XLSX export per workstream, and ask for one.

2. [Agent] For each workstream in {{workstreams}}, read milestones (epics, versions, or Asana milestones) with baseline and forecast dates, items completed in the last 7 days, items due in the next 7 days, open blockers, and items labeled risk or issue. If the tracker returns results in pages, keep requesting pages until every matching item is read. Read {{baseline_file}} if provided. Finish one workstream before starting the next, and keep a running list of which workstreams are done so a resumed run can skip them.
   Validate: Every workstream returns data, and each milestone has a forecast date.
   If fails: List the workstreams or milestones with no data and ask the user for the key, a baseline file, or the dates. Mark any still missing as no data.

3. [Agent] If {{previous_report}} is provided, read it and extract prior RAG, milestone dates, risks, and asks per workstream.
   Validate: Prior values are matched to current workstreams, or no previous report was provided.
   If fails: Ask the user to map unmatched workstreams, or skip deltas and say so.

4. [Ask user] Confirm the RAG thresholds in <Definition - RAG Criteria> or take overrides, ask for context the tracker cannot show (highlights, lowlights, asks, decisions needed, and next week's plan), and ask where to save the report file.
   Validate: Thresholds are confirmed, and the user gave context or said none.
   If fails: Use the default thresholds and draft highlights and plans from tracker data only, labeled as drafted. If no save location is given, save to the session's working folder and tell the user the path.

5. [Agent] With run_python, compute slip per <Definition - Milestone Slip>, RAG per workstream and overall per <Definition - RAG Criteria>, and deltas per <Definition - Delta>. Save the calculation table (milestone, baseline, forecast, working days of slip, rule that set the RAG) as a CSV next to the report, and include the same table in the report's milestone section.
   Validate: Every workstream has a RAG and a named triggering criterion.
   If fails: Show the inputs that blocked the calculation and ask the user for them.

6. [Think] Pick the top 3 to 5 risks and issues across workstreams by impact on milestones. Check that every ask has an owner role and date per Rule 5, and that wording is factual.
   Validate: 3 to 5 risks or issues are chosen (or all of them if fewer exist), and every ask has an owner role and a needed-by date.
   If fails: List the asks missing an owner role or date as open questions in the report.

7. [Agent] Write the report following <Resource key="program-status-template"> to an HTML file in the location from step 4 and open it with open_in_session_tab. Show a 5-line summary in chat.
   Validate: The report has every template section and shows the thresholds used.
   If fails: Present the report as Markdown in chat.

8. [Ask user] Ask the user to review the draft and whether to post the summary to Slack or Teams, showing the exact text and asking for the destination.
   Validate: The user approves with a destination, edits, or declines.
   If fails: Stop. The report stays as a draft file.

9. [Decide] Did the user approve a chat post?
   - Yes: continue to step 10.
   - No: stop.
   Validate: Exactly one branch is chosen from the user's reply in step 8.
   If fails: Treat the reply as declined and stop.

10. [Agent] Post the approved summary text and attach or link the report in the approved Slack or Teams destination.
    Validate: The post succeeded.
    If fails: Give the user the text and file to share themselves.

</Workflow - Weekly Program Status>

</Instructions>

<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="program-status-template">assets/program-status-template.md</Resource>
</Resources>
