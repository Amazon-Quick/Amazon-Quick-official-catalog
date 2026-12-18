---
name: raci-stakeholder-planner
display_name: RACI and Stakeholder Planner
author: AWS
description: "Turn a program charter or interview into a validated RACI matrix, an influence and interest stakeholder map, and a communications plan, output as XLSX and HTML with optional owner prefill from Jira or Asana. Use when asked to 'build a RACI', 'who is accountable for what', 'stakeholder map', 'communications plan for the program', 'power interest grid', or 'rsp help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the optional connectors; verify each is available and note reduced capability for any that are missing."
icon: assets/users.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: program
    description: "Program or project name, used in output titles"
    type: string
    required: true
  - name: charter_file
    description: "Optional program charter, scope document, or project plan (DOCX, PDF, TXT, CSV, or XLSX)"
    type: path
    required: false
  - name: project
    description: "Optional Jira project key or Asana project name whose epic or project owners can prefill the RACI"
    type: string
    required: false
  - name: output_format
    description: "Output to produce (default: both)"
    type: choice
    options: [xlsx, html, both]
    required: false
    default: both
  - name: overload_threshold
    description: "Number of R plus A assignments at or above which a person is flagged as overloaded (default: 5)"
    type: number
    required: false
    default: 5
tools: [file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab]
checksum: "sha256:0f111b0e80aed5d47d82f4eb9a21acfd59b0be4c9bb81c2a952478f9e38cf9b4"
id: "a8ce08cd-2da1-49f3-a014-414ccdeffe2f"
---

## Overview

Helps a program or project manager set up clear roles and communication at the start of a program, or reset them mid-flight. From a charter, scope document, or a short interview, it lists deliverables and stakeholders, builds a RACI matrix, and validates it: exactly one Accountable per deliverable, at least one Responsible per row, and people with too many R or A assignments flagged. It places stakeholders on an influence and interest grid and writes a communications plan per audience. Owners can be prefilled from Jira or Asana. Output is an XLSX workbook and an HTML summary, shared to chat only on approval.

## Workflow

<Goal>
Produce a validated RACI matrix, a stakeholder map with quadrant and engagement approach for each stakeholder, and a communications plan, all traceable to the charter, the tracker, or the user's answers, with every validation issue listed and final role decisions left to the user.
</Goal>

<Definitions>

<Definition - RACI>
- R (Responsible): does the work. At least one per deliverable.
- A (Accountable): owns the outcome and signs off. Exactly one per deliverable.
- C (Consulted): gives input before the work is done (two-way).
- I (Informed): told about progress or decisions (one-way).
One person may hold A and R on the same row. Rows are deliverables or decisions, columns are people or roles.
</Definition - RACI>

<Definition - RACI Validation>
Flag each of these: a row with no A; a row with more than one A; a row with no R; a person whose count of R plus A is at or above {{overload_threshold}}; a column with no assignments; a row where everyone is C or I. Report each issue with the row or person and a suggested fix.
</Definition - RACI Validation>

<Definition - Stakeholder Quadrants>
Rate influence (power over decisions or resources) and interest (how much the outcome affects them) as high or low.
- High influence, high interest: manage closely. Communication: frequent two-way updates.
- High influence, low interest: keep satisfied. Communication: concise, decision-focused updates.
- Low influence, high interest: keep informed. Communication: regular broadcast updates.
- Low influence, low interest: monitor. Communication: milestone notices.
</Definition - Stakeholder Quadrants>

</Definitions>

<Rules>
1. Never post to Slack or Teams and never change the tracker without explicit user approval of the exact content and destination.
2. Never fabricate people, roles, or ratings. Use names or roles from the charter, tracker, or user, and label any inferred assignment or rating as an assumption for the user to confirm. If the charter says a deliverable has no owner, leave its R and A empty and flag both as missing; don't infer an owner for it.
3. Every deliverable must end with exactly one Accountable. If the user cannot decide, or asks to keep more than one, explain the rule in your reply before writing any file, offer alternatives (one A with the others as R or C, or split the row), and mark the row unresolved rather than choosing for them. Written outputs never show two A cells on a row: put A as TBD on an unresolved row and list the candidates in the open issues.
4. Keep influence and interest ratings factual and professional. Never record personal opinions about stakeholders.
5. Do not include internal or confidential company information, customer names, or company-specific references beyond what the user provides.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- A Jira assignee is the person doing the work, which maps to R, not A. Ask before turning an assignee into an Accountable.
- Where a Jira epic's owner lives can differ between company-managed and team-managed projects (assignee, reporter, or a custom field). Confirm which one the team uses.
- Asana project owners and task assignees are different fields. A project owner is accountable for the project as a whole, not automatically for each deliverable.
- The same person can appear under different display names or emails across sources. Merge duplicates before counting overload.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the rsp command menu."
tools=[]
triggers=["rsp help", "rsp", "User asks what the RACI and stakeholder planner can do"]
>

1. [Agent] Render <Resource key="help-menu"> as written, then stop and wait for the user's choice.
   Validate: The menu lists `rsp help` and `rsp build`, each with a one-line description.
   If fails: Re-render from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Build RACI and Stakeholder Plan
description="Build a validated RACI matrix, a stakeholder map, and a communications plan from a charter or interview."
tools=[file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab]
triggers=["rsp build", "build a RACI", "who is accountable for what", "stakeholder map", "stakeholder analysis", "communications plan", "power interest grid"]
>

1. [Agent] Read the `## Pre-requisites` section of assets/README.md and check whether each listed connector is available: a work tracker (Jira or Asana) and a chat tool (Slack or Teams). All are optional. Read {{charter_file}} if provided.
   Validate: Each connector is recorded as available or missing, and the charter was read or none was given.
   If fails: Continue without the missing connectors and tell the user which capability is reduced (no owner prefill, no sharing). If no charter is given and no tracker is connected, plan to interview the user in step 2.

2. [Ask user] Confirm or collect the deliverables (or key decisions), the people or roles involved, and the stakeholders outside the team, using the charter as a starting point. Ask whether to prefill owners from {{project}}, and which folder to save the outputs in.
   Validate: At least 2 deliverables and 2 people or roles are listed, and a save folder is named.
   If fails: If deliverables or people are missing, stop and tell the user a RACI needs at least a list of deliverables and people, and offer to restart when they have them. If no folder is named, save to the session's default output folder and tell the user the path.

3. [Decide] Did the user approve prefill, and is a tracker connected?
   Validate: One branch is chosen.
   If fails: Treat as "no" and skip prefill.
   - Yes to both: continue to step 4.
   - Approved but no tracker connected: tell the user prefill was skipped because the tracker is not connected, then go to step 5.
   - Not approved: go to step 5.

4. [Agent] Read the epics or projects in {{project}} with owner, assignee, and watchers, paging through results until none remain, and map them to deliverables as proposed R assignments per the Gotchas.
   Validate: Each mapped deliverable has a proposed person labeled as prefilled, and deliverables with no owner in the tracker are listed as such.
   If fails: Skip prefill, say so, and continue from the charter and the user's answers.

5. [Think] Draft the RACI per <Definition - RACI>. Propose A and C or I assignments from the charter and roles, marking inferred cells as assumptions per Rule 2. Draft influence and interest ratings per <Definition - Stakeholder Quadrants>.
   Validate: Every deliverable is a row, every person or role is a column, and every inferred cell or rating is marked as an assumption.
   If fails: Add the missing rows, columns, or assumption marks before continuing.

6. [Agent] Run <Definition - RACI Validation> with run_python and list every issue with a suggested fix.
   Validate: Every row and person has been checked and the issue list is complete.
   If fails: Present the matrix and ask the user to check A and R coverage by hand.

7. [Ask user] Present the RACI, validation issues, and stakeholder ratings. Ask the user to resolve each issue, confirm the Accountable per row, and confirm or change ratings.
   Validate: Each row has exactly one A or is marked unresolved per Rule 3, and ratings are confirmed.
   If fails: Keep open issues in the output as unresolved and continue.

8. [Think] Build the communications plan from the quadrants per <Definition - Stakeholder Quadrants>. Set audience, channel, cadence, owner role, and content per row.
   Validate: Every stakeholder has a row with all five fields, and the cadence matches its quadrant.
   If fails: Fill the missing fields, marking any guessed channel or owner as an assumption.

9. [Agent] Before writing, confirm every row has exactly one A or is unresolved with A as TBD per Rule 3. Then, in the folder from step 2, produce {{output_format}} output following <Resource key="workbook-template">, titled with {{program}}: an XLSX built with run_python and openpyxl, and an HTML summary with the quadrant grid, opened with open_in_session_tab.
   Validate: The files exist and contain the RACI, validation, load, stakeholder map, and communications plan sections.
   If fails: Present the tables as Markdown in chat.

10. [Ask user] Ask whether to share the HTML summary or workbook to Slack or Teams, showing the exact message and asking for the destination. The message names each resolved ownership conflict with its deliverable and confirmed Accountable, and each unresolved one, taken from the validated matrix and issue list.
    Validate: The user approves the exact text and a destination, edits, or declines.
    If fails: Stop. The files stay local.

11. [Decide] Did the user approve sharing?
    Validate: One branch is chosen from the user's reply.
    If fails: Treat as "no".
    - Yes: continue to step 12.
    - No: stop. The files stay local.

12. [Agent] Post the approved message and file to the approved Slack or Teams destination.
    Validate: The post succeeded.
    If fails: Give the user the files and text to share themselves.

</Workflow - Build RACI and Stakeholder Plan>

</Instructions>

<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="workbook-template">assets/raci-workbook-template.md</Resource>
</Resources>
