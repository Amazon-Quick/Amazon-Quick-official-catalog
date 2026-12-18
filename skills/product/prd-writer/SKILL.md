---
name: prd-writer
display_name: PRD Writer
author: AWS
description: "Interview a product manager and draft a product requirements document with user stories, Given/When/Then acceptance criteria, MoSCoW-prioritized requirements, and success metrics, plus an optional working-backwards PRFAQ and, after approval, a draft epic and stories in Jira or Asana, marking missing data as TK instead of inventing it. Use when asked to 'write a PRD', 'turn these notes into a PRD', 'write a PRFAQ', 'write user stories with acceptance criteria', 'push these user stories to Jira', or 'pw help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the optional connectors; verify which are available and note reduced capability for any that are missing."
icon: assets/file-text.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: feature_name
    description: "Working name of the product, feature, or initiative the PRD covers"
    type: string
    required: true
  - name: source_files
    description: "Optional notes, research, or prior docs (DOCX, PDF, or Markdown) to draw from"
    type: path
    required: false
  - name: output_format
    description: "File format for the PRD (default: docx)"
    type: choice
    options: [docx, markdown, html]
    required: false
    default: docx
  - name: include_prfaq
    description: "Also draft a working-backwards PRFAQ (press release and FAQ) (default: no)"
    type: choice
    options: ["yes", "no"]
    required: false
    default: "no"
  - name: tracker_project
    description: "Optional Jira project key or Asana project name where a draft epic and stories can be created after approval"
    type: string
    required: false
tools: [file_read, file_read_docx, file_read_pdf, file_write, run_python, open_in_session_tab, get_current_time]
checksum: "sha256:140653000f41d1c109289cc730bdeb166a9f5e12a47d38bb8536cd59a1b579c0"
id: "36bf2281-d543-4402-be9c-391c9368e6f0"
---

## Overview

Turns a product idea and whatever evidence the product manager has into a reviewable PRD. It runs a short discovery interview (two to three rounds), reads any source documents provided, and drafts a PRD with problem statement, users, goals and non-goals, user stories with Given/When/Then acceptance criteria, MoSCoW-prioritized requirements, success metrics with baseline and target, dependencies, risks, open questions, and milestones. It can also draft a working-backwards PRFAQ. Anything the user has not supplied is marked TK rather than invented. The skill runs with no connector at all; Jira or Asana is used only to create a draft epic and stories after approval, and Slack or Teams only to share the draft after approval.

## Workflow


<Goal>
Produce a PRD for {{feature_name}} that a cross-functional team can review in one meeting: every requirement is testable, every metric has a baseline and target or is marked TK, every assumption is labeled, and open questions are listed with an owner where known. Optionally produce a PRFAQ in the same voice.
</Goal>

<Definitions>

<Definition - TK>
TK ("to come") marks a fact, number, owner, or date the user has not provided. Write "TK" inline with a short note of what is needed and, when a source says why it is missing, that reason, for example "Baseline: TK (current weekly active users of the export flow; analytics not instrumented yet)". Every TK also appears in the Open Questions section.
</Definition - TK>

<Definition - MoSCoW>
Must: launch is not viable without it. Should: important, but launch can proceed with a workaround. Could: desirable if time allows. Won't (this release): explicitly out of scope, kept to prevent scope creep. Each requirement gets exactly one label, even when a value inside it is TK: TK marks a missing number or fact, never the priority. If the priority itself is unclear, choose the most likely label, mark it as an assumption, and add it to Open Questions.
</Definition - MoSCoW>

<Definition - Acceptance Criteria>
Written as Given (context), When (action), Then (observable outcome). Each user story has at least one criterion, each criterion is testable by someone outside the team, and none uses vague words such as "fast", "easy", or "intuitive" without a measurable threshold.
</Definition - Acceptance Criteria>

<Definition - PRFAQ>
A working-backwards document: a one-page press release written as if on launch day (headline, subheading, summary paragraph, customer problem, solution, a quote from a spokesperson role, a customer quote marked as illustrative, how to get started), followed by an external FAQ (customer questions) and an internal FAQ (cost, risks, dependencies, why now, what we are not doing).
</Definition - PRFAQ>

</Definitions>

<Rules>
1. Never fabricate metrics, research findings, customer counts, quotes, dates, or owners. Use TK per <Definition - TK> or label the value as an assumption.
2. Keep evidence and assumption separate. Cite the source document or the user's answer for each evidence statement.
3. Never create, edit, or link tracker items without explicit user approval of the exact list of epic and story titles, descriptions, and destination project.
4. Never post to Slack or Teams without explicit user approval of the exact message text and destination channel.
5. Do not include internal or confidential information from any company unless the user supplies it for this document, and never insert company-specific names, products, or programs the user did not provide.
6. Keep the document generic and reusable for any industry. Use the user's terminology, not your own.
7. Customer quotes in a PRFAQ are always labeled "illustrative" unless the user supplies a real, approved quote.
8. Ask at most three interview rounds. If gaps remain, draft anyway and mark them TK.
9. When a source document contradicts the user's latest answer, use the answer and list the contradiction in Open Questions.
10. Do not decide product strategy for the user. Make their reasoning explicit and show the gaps.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Asana has no epic item type. Represent an epic as a parent task with the stories as subtasks, or as a section holding the story tasks.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the pw command menu."
tools=[]
triggers=["pw help", "pw", "User asks what this skill can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `pw help`, `pw draft`, and `pw epic`, each with one line.
   If fails: Render it again from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Draft PRD
description="Interview the user, read source docs, and draft a PRD and optional PRFAQ with gaps marked TK."
tools=[file_read, file_read_docx, file_read_pdf, file_write, run_python, open_in_session_tab, get_current_time]
triggers=["pw draft", "write a PRD", "draft a product requirements document", "turn these notes into a PRD", "write a PRFAQ", "working backwards doc", "spec out this feature"]
>

1. [Agent] Read the Pre-requisites in assets/README.md and check which work tracker connector (Jira or Asana) and chat connector (Slack or Teams) are available. Get the current date with get_current_time. No connector is required to draft the PRD.
   Validate: The available connectors are known and the date is set.
   If fails: Continue without connectors. Tell the user the PRD and PRFAQ can still be drafted as files, and that creating tracker items or sharing in chat will need the Jira or Asana and Slack or Teams connectors (Customize > Connectors).

2. [Agent] If {{source_files}} is provided, read each file with file_read_docx, file_read_pdf, or file_read. Extract the problem, users, evidence, metrics, constraints, and decisions already made, with the source for each.
   Validate: Each provided file was read, or there were no files.
   If fails: Tell the user which file could not be read and ask them to paste the relevant text or continue without it.

3. [Ask user] Round 1 (problem and users): ask what problem {{feature_name}} solves, for whom (target users or personas), how they cope today, and what evidence exists (research, support data, usage data, sales feedback). If the user states a solution ("we need a dashboard"), ask what decision or task it enables and write the problem in those terms. Skip anything already answered by the source files and show what you already have. Also ask where to save the PRD files.
   Validate: A problem statement and at least one target user or persona are stated.
   If fails: Ask once more with a concrete example. If still missing, mark them TK and continue. If the user does not name a save location, use the session's default output folder and tell the user the path.

4. [Ask user] Round 2 (outcomes and limits): ask for goals and non-goals, success metrics with baseline and target, constraints (time, budget, technical, legal or compliance), dependencies on other teams or systems, and known risks. If the user gives no non-goals, propose two or three, labeled as suggestions, for them to confirm. For each suggested non-goal, cite the evidence for it from the sources (for example, no interviewee asked for it) in the PRD itself, not only in chat.
   Validate: At least one goal and one success metric are stated, with baseline and target or TK.
   If fails: Propose candidate metric types, clearly labeled as suggestions, and ask the user to confirm or replace them. Mark unconfirmed values TK.

5. [Decide] Are launch scope, milestones, or major requirements still unclear?
   - Yes: continue to step 6.
   - No: skip to step 7.
   Validate: One branch is chosen.
   If fails: Continue to step 6.

6. [Ask user] Round 3 (scope): ask for the launch scope (first release versus later), target milestones or dates, key user journeys, and any must-have non-functional needs (performance, availability, accessibility, security, privacy, localization).
   Validate: The user answers or says to proceed.
   If fails: Proceed with TK markers per Rule 8.

7. [Think] Turn the answers into user stories ("As a [user], I want [capability], so that [outcome]"). Write acceptance criteria per <Definition - Acceptance Criteria>. Split requirements into functional and non-functional and label each per <Definition - MoSCoW>. Check that every Must traces to a goal, and every goal has a metric.
   Validate: Every story has at least one acceptance criterion, every requirement has one MoSCoW label (never TK), every goal has a metric or a TK, and every TK in the document has a matching Open Questions entry.
   If fails: Fill the gap with a TK and list it in Open Questions.

8. [Agent] Draft the PRD with <Resource key="prd-template"> in {{output_format}} at the chosen location using file_write (DOCX via the canvas_docx system skill, HTML via html_design, or Markdown). If {{include_prfaq}} is yes, also draft the PRFAQ with <Resource key="prfaq-template">. Open the result with open_in_session_tab.
   Validate: All template sections are present, every TK is also listed in Open Questions, and no metric, quote, or date appears without a source or TK.
   If fails: Present the PRD as Markdown in chat and offer to retry the file.

9. [Ask user] Present a short summary (counts of user stories, Must requirements, and TK items) and ask for edits. Then ask whether to create a draft epic and stories in the tracker and whether to share the draft in Slack or Teams.
   Validate: The user approves the draft, requests edits, or declines further actions.
   If fails: Leave the PRD as a draft file and stop.

10. [Decide] What did the user choose?
    - Edits requested: apply them and return to step 8.
    - Tracker items or a chat share wanted: continue to <Workflow - Create Draft Epic>.
    - Nothing further: stop.
    Validate: One branch is chosen.
    If fails: Ask the user which option they want.

</Workflow - Draft PRD>

<Workflow - Create Draft Epic
description="After approval, create a draft epic and stories in Jira or Asana from the PRD and optionally share the draft in chat."
tools=[file_read, file_read_docx, file_write]
triggers=["pw epic", "create the epic from this PRD", "push these user stories to Jira", "add these stories to Asana", "share the PRD in Slack"]
>

1. [Agent] If no PRD was drafted in this session, ask for the PRD file and read it with file_read or file_read_docx. Check which tracker and chat connectors are available per the Pre-requisites in assets/README.md.
   Validate: The PRD's user stories are loaded and the available connectors are known.
   If fails: Ask the user for the PRD file or to paste the user stories.

2. [Decide] What was requested?
   - Tracker items, and a Jira or Asana connector is available: continue to step 3.
   - Tracker items, but no tracker connector: offer a CSV of the epic and stories, ask where to save it, write it with file_write, then go to step 6 if a chat share was also requested, or stop.
   - Only a chat share: skip to step 6.
   Validate: One branch is chosen.
   If fails: Ask the user whether they want tracker items, a chat share, or both.

3. [Agent] Build the exact list to create in {{tracker_project}}: one epic (title, summary, link or attachment reference to the PRD) and one story per user story (title, description, acceptance criteria, MoSCoW label as a label or tag). All items are created in a draft or backlog state. In Asana, use the epic structure in <Gotchas> in the form the user named, or a parent task with subtasks by default; the user confirms it in step 4.
   Validate: Every user story in the PRD maps to exactly one story, and the destination project is known.
   If fails: Ask the user for the project key or Asana project name.

4. [Ask user] Show the full list (epic plus each story with its fields) and the destination project. Ask for explicit approval, edits, or cancellation.
   Validate: The user explicitly approves the exact list.
   If fails: Make no tracker changes. Offer a CSV export of the list, ask where to save it, write it with file_write, and stop.

5. [Agent] Using the Jira or Asana connector, create only the approved epic and stories and link each story to the epic (or parent task in Asana).
   Validate: Each approved item exists with the approved fields, and no other item was changed.
   If fails: Report which items were created and which failed, and give the user the remaining list to add by hand.

6. [Ask user] If a chat share was requested, show the exact message text (title, two-line summary, file or epic link) and the destination channel, and ask for approval.
   Validate: The user approves the exact text and destination.
   If fails: Do not post. Give the user the text to paste themselves.

7. [Agent] Post the approved message using the Slack or Teams connector.
   Validate: The post succeeded.
   If fails: Give the user the text to paste themselves.

</Workflow - Create Draft Epic>

</Instructions>


<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="prd-template">assets/prd-template.md</Resource>
<Resource key="prfaq-template">assets/prfaq-template.md</Resource>
</Resources>
