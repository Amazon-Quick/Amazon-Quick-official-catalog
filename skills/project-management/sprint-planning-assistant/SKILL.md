---
name: sprint-planning-assistant
display_name: Sprint Planning Assistant
author: AWS
description: "Plan the next sprint from a Jira or Asana backlog by computing team capacity, forecasting a commitment from recent velocity, proposing a sprint goal and scope, and flagging items that are not ready, writing to the tracker only after approval. Use when asked to 'plan the sprint', 'how much can we commit to', 'what fits in the next sprint', 'draft a sprint goal', 'prep for sprint planning', or 'spa help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the required and optional connectors; verify each is available and stop if a required one is missing."
icon: assets/calendar-range.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: project
    description: "Jira project key or board name, or Asana project name, that holds the backlog"
    type: string
    required: true
  - name: sprint_length_days
    description: "Working days in the sprint (default: 10)"
    type: number
    required: false
    default: 10
  - name: velocity_sprints
    description: "How many completed sprints to average for velocity (default: 3)"
    type: number
    required: false
    default: 3
  - name: focus_factor
    description: "Share of each person's time available for sprint work after meetings, support, and interruptions, from 0.5 to 0.9 (default: 0.7)"
    type: number
    required: false
    default: 0.7
  - name: backlog_file
    description: "Optional CSV or XLSX backlog export to use when no tracker connector is available"
    type: path
    required: false
tools: [file_read, run_python, file_write, open_in_session_tab]
checksum: "sha256:13290de298f556db095417e1414be6ab9b8820703820f56c6200fd8538015982"
id: "4693ac23-94f2-4ec4-84b5-e254c8982ed8"
---

## Overview

Turns a ranked backlog and the team's recent delivery history into a realistic sprint plan. It calculates capacity from who is available, forecasts how much the team can commit to from recent velocity, proposes a sprint goal, and fills the sprint in backlog order up to the forecast. Items that are not ready (no estimate, no acceptance criteria, blocked, or too large for one sprint) are flagged instead of silently included. The skill reads from Jira or Asana and only creates or moves tracker items after the user approves the plan.

## Workflow

<Goal>
Produce a draft sprint plan the team can review in one sitting, so sprint planning is spent on trade-offs, not arithmetic, and the team still decides its own commitment: a capacity table per person, a velocity-based commitment range, a one-sentence sprint goal, a proposed scope list in backlog order that fits inside the range, and a readiness list of items that need work before they can be pulled in. Every number traces to tracker data or a user-provided value.
</Goal>

<Definitions>

<Definition - Capacity>
Per person: available days = sprint length minus planned time off and holidays. Capacity hours = available days x hours per day (default 6) x focus factor. Team capacity is the sum. When the team estimates in story points, convert capacity to a capacity ratio (this sprint's capacity divided by the average capacity of the velocity sprints) and scale velocity by it.
</Definition - Capacity>

<Definition - Velocity Forecast>
Average completed points (or completed item count when items are not estimated) over the last {{velocity_sprints}} closed sprints. Only work completed inside a sprint counts. Carryover does not count. The forecast range is low = minimum of those sprints scaled by the capacity ratio, high = average scaled by the capacity ratio. Recommend committing at or below the midpoint.
</Definition - Velocity Forecast>

<Definition - Ready Item>
An item is ready when it has an estimate, a clear description or acceptance criteria, no open blocking link or dependency, and an estimate no larger than half the forecast high. Items that fail any check go on the readiness list with the reason.
</Definition - Ready Item>

</Definitions>

<Rules>
1. Never change the tracker (create sprints, move items, edit estimates, assign people) and never post to Slack or Teams without explicit user approval of the specific changes, the exact text, and the destination.
2. Never fabricate velocity, estimates, or availability. If data is missing, ask for it or label the value as an assumption.
3. Keep the product owner's backlog order. Skip a non-ready item and continue down the list, but never reorder ready items by your own judgment.
4. Never assign work to named people unless the user asks. Present capacity per person, scope per team.
5. Treat capacity and velocity as a forecast, not a target. Say so in the output, and never present per-person velocity or rank individuals.
6. If fewer than 2 closed sprints exist, say the forecast is low confidence and base it on capacity hours and the team's own estimate.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Jira boards can mix story points and time estimates. Use whichever field the board's estimation setting uses, and say which.
- Asana has no native sprints. Treat a section, milestone, or tag the team uses for the sprint as the sprint boundary, and confirm which one with the user.
- Items completed after the sprint end date but before the sprint was closed can inflate velocity. Use the completion date against the sprint window.
- Subtasks can carry estimates that double count the parent. Count estimates at one level only.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the spa command menu."
tools=[]
triggers=["spa help", "spa", "User asks what the sprint planning assistant can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `spa help` and `spa plan`, each with a one-line description.
   If fails: Re-render from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Plan Sprint
description="Compute capacity and velocity, propose a sprint goal and scope, and apply approved changes to the tracker."
tools=[file_read, run_python, file_write, open_in_session_tab]
triggers=["spa plan", "plan the sprint", "sprint planning", "how much can we commit to", "what fits in the next sprint", "team capacity", "draft a sprint goal"]
>

1. [Agent] Read the `## Pre-requisites` in assets/README.md and verify each dependency: whether a Jira or Asana connector is connected, and whether a Slack or Teams connector is connected. If neither tracker is connected and {{backlog_file}} is provided, read the file instead.
   Validate: A tracker connector is connected, or a backlog file was read. A missing Slack or Teams connector is noted as reduced capability (no chat post).
   If fails: Stop. Tell the user this skill needs the Jira or Asana connector (see the connector setup link in assets/README.md) or a CSV/XLSX backlog export, and ask for one.

2. [Agent] Read the ranked backlog for {{project}} (top 50 items: key, title, type, estimate, status, acceptance criteria or description length, blocking links, labels) and the last {{velocity_sprints}} closed sprints with their completed work. If the tracker returns results in pages, keep requesting pages until 50 backlog items or the end of the backlog, and until every item in each history sprint is read.
   Validate: At least one backlog item is returned. Sprint history may be empty.
   If fails: Ask the user to confirm the project key, board, or Asana project name, then retry once. Stop if it still fails.

3. [Ask user] Ask for team availability for the sprint: team members, planned time off or holidays per person, and any non-sprint duties (on-call, support rotation). Offer to use {{focus_factor}} and {{sprint_length_days}} as defaults. Also ask where to save the plan file.
   Validate: Each team member has an available-days value.
   If fails: Assume full availability for anyone not covered, and label it as an assumption in the plan. If no save location is given, save to the session's working folder and tell the user the path.

4. [Agent] Compute capacity per <Definition - Capacity> and the forecast range per <Definition - Velocity Forecast> with run_python. Apply Rule 6 when history is short.
   Validate: Team capacity and a low/high forecast are numbers, and the confidence level is stated.
   If fails: Show the inputs that could not be computed and ask the user for the missing values.

5. [Agent] Walk the backlog in order. Check each item against <Definition - Ready Item>. Add ready items to the proposed scope until the next item would exceed the forecast midpoint. Put non-ready items on the readiness list with the failing check.
   Validate: Proposed scope total is at or below the midpoint, and every skipped item has a reason.
   If fails: If no item is ready, present the readiness list alone and recommend a refinement session before planning.

6. [Think] Draft a one-sentence sprint goal that describes the outcome the top-ranked ready items deliver together, not a list of tickets. Check that the goal can still be met if the lowest-ranked scope items slip.
   Validate: The goal is one sentence, names an outcome, and is still reachable without the lowest-ranked scope item.
   If fails: Base the goal on the top-ranked ready item alone and mark it as a draft for the team to edit.

7. [Agent] Write the plan following <Resource key="sprint-plan-template"> to an HTML file in the location from step 3 and open it with open_in_session_tab. Include a short text summary in chat.
   Validate: The plan has capacity, forecast, goal, scope, readiness list, and assumptions sections.
   If fails: Present the plan as Markdown in chat.

8. [Ask user] Present the plan. Ask the user to adjust the goal, scope, or availability, and whether to apply it to the tracker and post the summary to Slack or Teams. List the exact tracker changes that would be made, and show the exact summary text.
   Validate: The user approves, edits, or declines.
   If fails: Leave the plan as a draft and stop.

9. [Decide] Did the user approve tracker changes or a chat post?
   - Tracker changes approved: continue to step 10.
   - Only a chat post approved: skip to step 11.
   - Neither: stop. The plan stays as a draft file.
   Validate: Exactly one branch is chosen from the user's reply in step 8.
   If fails: Treat the reply as declined and stop, telling the user the plan stays a draft.

10. [Agent] Apply only the approved tracker changes: create or select the sprint (or Asana section), set the sprint goal, and move the approved items into it.
    Validate: Each approved item shows the new sprint, and no other item changed.
    If fails: Report which changes succeeded and which failed, and give the user the remaining list to apply by hand.

11. [Agent] If a chat post was approved, post the approved summary text to the approved Slack or Teams destination.
    Validate: The post succeeded, or no post was approved.
    If fails: Give the user the text to paste themselves.

</Workflow - Plan Sprint>

</Instructions>

<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="sprint-plan-template">assets/sprint-plan-template.md</Resource>
</Resources>
