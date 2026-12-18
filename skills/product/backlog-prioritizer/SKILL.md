---
name: backlog-prioritizer
display_name: Backlog Prioritizer
author: AWS
description: "Score and rank a product backlog from Jira, Asana, a CSV export, or a pasted list using RICE, WSJF, or MoSCoW, with a sensitivity check on uncertain inputs and a Now/Next/Later roadmap view, writing rank or priority back to the tracker only after approval. Use when asked to 'prioritize the backlog', 'RICE score these items', 'run WSJF', 'MoSCoW this list', 'build a now next later roadmap', or 'bp help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the connectors; a tracker connector is required unless the user provides a backlog file or pasted list, and chat is optional."
icon: assets/list-ordered.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: project
    description: "Jira project key, board, or filter, or Asana project name, that holds the backlog (not needed for a backlog file or pasted list)"
    type: string
    required: false
  - name: framework
    description: "Prioritization framework to apply (default: rice)"
    type: choice
    options: [rice, wsjf, moscow]
    required: false
    default: rice
  - name: max_items
    description: "Maximum number of backlog items to score (default: 30)"
    type: number
    required: false
    default: 30
  - name: backlog_file
    description: "Optional CSV or XLSX backlog export to use when no tracker connector is available"
    type: path
    required: false
tools: [file_read, run_python, file_write, open_in_session_tab]
checksum: "sha256:dbe59391e7db041c1997cd5ccffb61e07a4c42723b63a6f5b40282e4716b4403"
id: "fedc2908-7f73-4213-9721-14e5be7e2c70"
---

## Overview

Turns an unranked or loosely ranked backlog into a transparent, defensible priority order. The user picks RICE, WSJF, or MoSCoW; the skill collects the inputs each item needs, asks the user for anything missing (it may propose estimates, but labels them "proposed" until the user confirms), computes scores with Python, and shows how sensitive the ranking is to uncertain inputs. The output is a ranked table, a sensitivity note, and a Now/Next/Later roadmap view in HTML. The tracker is changed only after the user approves the exact rank, priority, or custom field updates.

## Workflow


<Goal>
Produce a ranked backlog for {{project}} using {{framework}} where every score traces to a user-confirmed input, a sensitivity note naming the items whose rank is unstable, and a Now/Next/Later view the user can share. Apply approved changes to the tracker only when asked.
</Goal>

<Definitions>

<Definition - RICE>
Score = (Reach x Impact x Confidence) / Effort. Reach: number of users or events affected per period (state the period). Impact scale: 3 massive, 2 high, 1 medium, 0.5 low, 0.25 minimal. Confidence scale: 100%, 80%, 50%. Effort: person-months (or the team's chosen unit, applied consistently), minimum 0.5.
</Definition - RICE>

<Definition - WSJF>
Score = Cost of Delay / Job Size. Cost of Delay = Business Value + Time Criticality + Risk Reduction or Opportunity Enablement. Each component and Job Size use a relative Fibonacci scale (1, 2, 3, 5, 8, 13, 20), scored relative to the smallest item in the set.
</Definition - WSJF>

<Definition - MoSCoW>
Must: required for the target release or outcome. Should: important, with a workaround. Could: desirable if capacity allows. Won't (this time): explicitly deferred. Within each category, keep the existing tracker rank unless the user orders it.
</Definition - MoSCoW>

<Definition - Sensitivity Step>
One step means moving to the adjacent value on the scale: Confidence 100%/80%/50%, Effort by +/-50% (RICE), or Job Size to the adjacent Fibonacci value (WSJF). An item is rank-unstable if a one-step change in its own confidence or effort moves it across a Now/Next/Later boundary or by 3 or more positions.
</Definition - Sensitivity Step>

<Definition - Now Next Later>
Now: top-ranked items that fit the next planning period or are Must. Next: the following band. Later: the rest. The user sets the band sizes; default to the top 20% as Now and the next 30% as Next.
</Definition - Now Next Later>

</Definitions>

<Rules>
1. Never invent scores. Ask the user for missing inputs. Proposed estimates must be labeled "proposed" and are excluded from the final ranking until the user confirms or edits them.
2. Never change the tracker (rank, priority, labels, custom fields) without explicit user approval of the exact list of item keys and new values.
3. Never post to Slack or Teams without explicit user approval of the exact text and destination.
4. Compute every score with run_python, never by mental arithmetic, and show the inputs next to each score.
5. Use one scale and one effort unit for the whole set. If inputs mix units, stop and ask which to use.
6. Do not include internal or confidential information from any company, and do not add company-specific names, programs, or products the user did not provide. Keep the output generic for any team.
7. Present the ranking as decision support. State that the product manager owns the final order and may override any score with a stated reason.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Jira story points are not person-months. If effort comes from story points, confirm the conversion or score effort in points for every item.
- Reach is often given per different periods (per month versus per quarter). Normalize to one period before scoring.
- Asana has no rank field by default. Write rank to a custom field or reorder tasks in a section, and confirm which with the user.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the bp command menu."
tools=[]
triggers=["bp help", "bp", "User asks what this skill can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `bp help` and `bp rank`, each with one line.
   If fails: Render it again from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Prioritize Backlog
description="Collect inputs, score the backlog with the chosen framework, run a sensitivity check, and build a Now/Next/Later view."
tools=[file_read, run_python, file_write, open_in_session_tab]
triggers=["bp rank", "prioritize the backlog", "RICE score these items", "run WSJF", "MoSCoW this list", "rank our feature requests", "build a now next later roadmap"]
>

1. [Agent] Read the Pre-requisites in assets/README.md and check which work tracker connector (Jira or Asana) and chat connector (Slack or Teams) are available. If no tracker is available and {{backlog_file}} is provided, read the file with file_read. A pasted list of items in the conversation also counts as a source.
   Validate: A tracker connector is connected, a backlog file was read, or the user pasted a list.
   If fails: Stop. Tell the user this skill needs the Jira or Asana connector (Customize > Connectors), a CSV/XLSX backlog export, or a pasted list of items, and ask for one.

2. [Agent] Read up to {{max_items}} open items from {{project}} (or the file or pasted list): key, title, type, description summary, current rank or priority, estimate, labels, and any existing fields that hold reach, impact, value, or confidence. Tracker results may come back in pages; keep requesting pages until {{max_items}} items are read or no pages remain.
   Validate: At least two items are returned.
   If fails: Ask the user to confirm the project, board, filter, or file, then retry once. Stop if it still fails.

3. [Ask user] Confirm the framework ({{framework}} by default) and explain its inputs per <Definition - RICE>, <Definition - WSJF>, or <Definition - MoSCoW>. For RICE confirm the Reach period and Effort unit. Ask for the Now and Next band sizes, whether bugs and tech debt should be scored or handled as a separate capacity allocation, and where to save the report and working files.
   Validate: The framework, units, band sizes, bug handling, and save location are set.
   If fails: Use RICE with person-months, per-quarter Reach, the default bands, bugs scored like other items, and label these as assumptions. If the user does not name a save location, use the session's default output folder and tell the user the path.

4. [Agent] Build an input table per item. Fill values found in the tracker or file and mark the rest missing. Where helpful, add proposed values with a one-line rationale, labeled "proposed" per Rule 1.
   Validate: Every item has each required input filled, missing, or proposed.
   If fails: Show the items that could not be parsed and ask the user to supply them.

5. [Ask user] Show the input table and ask the user to fill missing values and confirm, edit, or reject each proposed value. Write the confirmed input table there as a CSV with file_write so a resumed run can start from it instead of asking again.
   Validate: Every input used for scoring is user-confirmed.
   If fails: Score only fully confirmed items, list the rest as unscored with the missing inputs, and continue.

6. [Agent] Compute scores and rank with run_python. For RICE and WSJF, run the sensitivity check per <Definition - Sensitivity Step> on each item and list the rank-unstable items. For MoSCoW, check that Musts do not exceed the Now band and flag it if they do. Assign Now/Next/Later per <Definition - Now Next Later>.
   Validate: Every confirmed item has a score or category, a rank, and a band, and the sensitivity result is produced.
   If fails: Show the error and the inputs that caused it, and ask the user to correct them.

7. [Think] Check the result for surprises: items that jumped far from their previous rank, Musts landing in Later, or ties. Prepare a one-line explanation for each.
   Validate: Each surprise has a one-line explanation, or none were found.
   If fails: List the surprise without an explanation and ask the user about it in step 9.

8. [Agent] Write the report with <Resource key="prioritization-report-template"> to an HTML file at the chosen location using the html_design system skill, and open it with open_in_session_tab. Offer the ranked table as CSV.
   Validate: The report has the ranked table, sensitivity note, roadmap view, unscored items, and assumptions.
   If fails: Present the ranked table and roadmap as Markdown in chat.

9. [Ask user] Present the top items, the unstable items, and surprises. Ask whether to write rank, priority, or a custom score field back to the tracker, and whether to post a summary to Slack or Teams. List the exact item keys and new values that would change, the tracker project or board they live in, and the exact summary text and destination.
   Validate: The user approves the exact changes, edits them, or declines.
   If fails: Leave the report as a draft and stop.

10. [Decide] What did the user approve?
    - Tracker changes: continue to step 11.
    - Only a chat post: skip to step 12.
    - Neither: stop.
    Validate: One branch is chosen.
    If fails: Ask the user which option they want.

11. [Agent] Using the Jira or Asana connector, apply only the approved tracker changes.
    Validate: Each approved item shows the new value, and no other item changed.
    If fails: Report which changes succeeded and which failed, and give the user the remaining list to apply by hand.

12. [Agent] If a chat post was approved, post the approved summary text to the approved destination using the Slack or Teams connector.
    Validate: The post succeeded, or no post was approved.
    If fails: Give the user the text to paste themselves.

</Workflow - Prioritize Backlog>

</Instructions>


<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="prioritization-report-template">assets/prioritization-report-template.md</Resource>
</Resources>
