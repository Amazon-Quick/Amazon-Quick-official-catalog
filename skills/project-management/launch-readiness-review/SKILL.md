---
name: launch-readiness-review
display_name: Launch Readiness Review
author: AWS
description: "Run an evidence-based go/no-go launch readiness review that rates each readiness category Green, Yellow, or Red, pulls open launch-blocking items from Jira or Asana, recommends Go, Go with conditions, or No-go from explicit criteria, and records the decision log. Use when asked to 'run a launch readiness review', 'go/no-go', 'are we ready to launch', 'release readiness checklist', 'record the launch decision', or 'lrr help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the required and optional connectors; verify each is available and stop if a required one is missing."
icon: assets/rocket.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: launch_name
    description: "Name of the launch or release being reviewed"
    type: string
    required: true
  - name: project
    description: "Jira project key or Asana project name that tracks the launch work"
    type: string
    required: true
  - name: blocker_filter
    description: "How launch-blocking items are identified, for example a label, priority, or fix version (default: ask the user)"
    type: string
    required: false
  - name: launch_date
    description: "Planned launch date (YYYY-MM-DD)"
    type: string
    required: false
  - name: evidence_file
    description: "Optional checklist, readiness doc, or CSV/XLSX tracker export to use as evidence or when no tracker connector is available"
    type: path
    required: false
tools: [file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab, get_current_time]
checksum: "sha256:3c38a69685c317d9cee088f7ba0a6070deb5521832c2475fac2917350810b516"
id: "dc8e8650-1f15-4685-9ba9-08d13aa07561"
---

## Overview

Prepares the go/no-go review a technical program manager runs before a launch. It builds a readiness checklist across common launch-risk categories, pulls open launch-blocking items from Jira or Asana using the filter the user names, and rates each category Green, Yellow, or Red with an evidence link or an explicit "no evidence" note. The recommendation follows fixed criteria, so a Red in a must-have category always means No-go. After the meeting it records the decision, approvers, date, and conditions. It changes nothing in the tracker and posts nothing to chat without approval.

## Workflow

<Goal>
Produce a readiness report the approvers can decide from in one meeting: a category-by-category status with evidence, the open launch-blocking items, a recommendation derived from <Definition - Recommendation Criteria>, a list of conditions or owners for each gap, and a decision log entry once the named approvers have decided.
</Goal>

<Definitions>

<Definition - Readiness Categories>
Must-have: scope complete; quality and testing; operational readiness (monitoring, alarms, runbooks, on-call, and every alarm routes to an on-call destination); security and privacy review; rollback plan tested (a rehearsal with a date and a result, not a plan on paper); dependencies ready. Should-have: documentation; support and customer communications. As applicable: legal and compliance (must-have when the launch touches regulated data, contracts, or public claims). The user may move a category between tiers before scoring.
</Definition - Readiness Categories>

<Definition - Status>
Green: all checks in the category are met and each has evidence (a link, document, test result, or ticket). Yellow: a gap exists with a named owner, a fix date before launch, and a workaround or acceptable risk. Red: a gap with no owner or plan, an open launch-blocking item, or no evidence for a required check.
</Definition - Status>

<Definition - Recommendation Criteria>
No-go: any Red in a must-have category. Go with conditions: no must-have Red, but at least one Yellow anywhere or a Red in a should-have category; each condition has an owner and due date. Go: every must-have and should-have category is Green.
</Definition - Recommendation Criteria>

</Definitions>

<Rules>
1. Never mark a category Green without evidence. Write "no evidence" where none was provided and score it per <Definition - Status>.
2. Apply <Definition - Recommendation Criteria> exactly. Never soften a No-go because of schedule pressure; state the conditions that would change it instead.
3. Never fabricate test results, approvals, ticket states, or dates. Label anything the user states without a source as "stated by user".
4. Never change the tracker (comment, relabel, reprioritize, reassign) or post to Slack or Teams without explicit user approval of the exact content and destination.
5. Record only the approvers and decision the user confirms. Never record an approval on someone's behalf.
6. Do not include internal or confidential company information beyond what the user provides, and keep the checklist generic so it fits any team or industry.
7. Legal and compliance findings are flags for the responsible reviewers, not legal advice.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Labels and fix versions drift: an item that blocks the launch is often missing the blocker label, so a filter-only query can miss it.
- Asana has no fix version field. Teams mark launch scope with a tag, section, or custom field instead, so confirm which one.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the lrr command menu."
tools=[]
triggers=["lrr help", "lrr", "User asks what the launch readiness review skill can do"]
>

1. [Agent] Render <Resource key="help-menu"> as written, then stop and wait for the user's choice.
   Validate: The menu lists `lrr help`, `lrr review`, and `lrr decide`, each with a one-line description.
   If fails: Re-render from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Readiness Review
description="Build the readiness checklist, pull launch-blocking items, rate each category with evidence, and recommend a decision."
tools=[file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab, get_current_time]
triggers=["lrr review", "run a launch readiness review", "go/no-go", "are we ready to launch", "release readiness checklist", "launch review", "prep the go/no-go meeting"]
>

1. [Agent] Read the `## Pre-requisites` section of assets/README.md and check whether each listed connector is available: a work tracker (Jira or Asana, required unless an export is given) and a chat tool (Slack or Teams, optional). If no tracker is available and {{evidence_file}} is provided, read the file instead.
   Validate: A tracker connector is connected, or an evidence file was read.
   If fails: Stop. Tell the user this skill needs the Jira or Asana connector, which they can add on the Connectors tab under Customize (Customize > Connectors; see also the Installation section of assets/README.md), or a CSV/XLSX export or pasted list of open launch items, and ask for one. If only the chat tool is missing, continue and note that posting is unavailable.

2. [Ask user] Confirm {{launch_name}}, {{launch_date}}, the approvers, how blockers are identified ({{blocker_filter}}: label, priority, or fix version), whether any category should move tier per <Definition - Readiness Categories>, and which folder to save the report in. Ask for evidence links per category or a readiness document.
   Validate: A blocker filter, at least one approver, and a save folder are named.
   If fails: Use priority Highest or Blocker as the filter, list approvers as "to be confirmed", and label both as assumptions. If no folder is named, present the report in chat only.

3. [Agent] Query {{project}} for open items matching the blocker filter (key, title, status, priority, assignee, due date, category hint from labels or components), paging through results until none remain. Because labels drift (see Gotchas), also list open items at the project's highest priority that fall outside the filter, to ask about in step 6. Read any evidence documents with file_read, file_read_docx, or file_read_pdf.
   Validate: The query ran and returned a list (it may be empty), and the outside-filter list is recorded separately.
   If fails: Ask the user to confirm the project and filter, retry once, then continue with evidence documents only and say tracker data is missing.

4. [Think] Map each blocking item and each piece of evidence to a category. For each category, decide Green, Yellow, or Red per <Definition - Status>, noting the evidence link or "no evidence" for each check.
   Validate: Every category in <Definition - Readiness Categories> has a status, and every check has an evidence link or "no evidence".
   If fails: Mark any unscored check "no evidence" and score its category per Rule 1.

5. [Agent] Compute the recommendation per <Definition - Recommendation Criteria> with run_python, and draft conditions (owner, due date) for every Yellow and should-have Red. In the folder from step 2, write the report following <Resource key="report-template"> to an HTML file and open it with open_in_session_tab.
   Validate: Every category has a status and evidence or "no evidence", and the recommendation matches the criteria.
   If fails: Present the report as Markdown in chat.

6. [Ask user] Present the report and the outside-filter items, asking whether any of them block launch. Ask the user to correct any status with new evidence, and whether the review meeting has happened so the decision can be logged.
   Validate: The user confirms the report, supplies corrections, or defers the decision.
   If fails: Leave the report as a draft and stop.

7. [Decide] What did the user say?
   Validate: One branch is chosen.
   If fails: Treat as "defer".
   - Corrections or newly confirmed blockers: return to step 4 with the new evidence.
   - Meeting held and ready to log: go to <Workflow - Record Decision>.
   - Defer: stop. The report stays as a draft.

</Workflow - Readiness Review>

<Workflow - Record Decision
description="Record the go/no-go decision log and optionally post the approved announcement or tracker comment."
tools=[file_read, file_write, get_current_time]
triggers=["lrr decide", "record the launch decision", "log the go/no-go", "we decided to launch", "post the launch decision"]
>

1. [Ask user] Ask for the decision (Go, Go with conditions, No-go), the approvers who agreed, the date, and the conditions with owners and due dates. If no report was written in this session, ask for the path of the readiness report file to append to.
   Validate: Decision, at least one approver, date, and a report file to append to are provided.
   If fails: Do not record a decision. Keep the report as a draft. If only the report file is missing, offer to write the log as a new file in a folder the user names.

2. [Agent] Get the current time with get_current_time, append the entry following <Resource key="decision-log-template"> to the report file, and draft an announcement message and an optional tracker comment.
   Validate: The log entry contains decision, approvers, date, and conditions exactly as the user stated.
   If fails: Show the entry in chat for the user to save.

3. [Ask user] Show the exact announcement text and destination channel, and any tracker comment with its target item. Ask for approval of each.
   Validate: The user approves, edits, or declines each.
   If fails: Do not post. Give the user the text to share themselves.

4. [Decide] What did the user approve?
   Validate: Each drafted item is marked approved or declined.
   If fails: Treat unclear items as declined.
   - Chat post or tracker comment: continue to step 5.
   - Nothing: stop. The decision log stays in the report file.

5. [Agent] Post only the approved text to the approved Slack or Teams destination and add only the approved tracker comment.
   Validate: Each approved action succeeded and nothing else changed.
   If fails: Report what succeeded and give the user the remaining text to post by hand.

</Workflow - Record Decision>

</Instructions>

<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="report-template">assets/readiness-report-template.md</Resource>
<Resource key="decision-log-template">assets/decision-log-template.md</Resource>
</Resources>
