---
name: customer-feedback-synthesizer
display_name: Customer Feedback Synthesizer
author: AWS
description: "Combine customer feedback from survey and support exports, interview notes, labeled Jira or Asana tickets, and an optional Slack or Teams channel into de-duplicated themes scored by frequency, severity, and segment, with PII-redacted verbatim quotes and backlog links, delivered as an HTML insight report and an XLSX theme table. Use when asked to 'synthesize customer feedback', 'find themes in this survey', 'analyze support tickets', 'voice of the customer report', 'map feedback to the backlog', or 'cfs help'."
readme: "Read assets/README.md before running. Its ## Pre-requisites lists the optional connectors and the rule that at least one feedback source is required; verify which are available and stop if no source is usable."
icon: assets/message-square-quote.svg
created_date: "2026-11-18"
last_updated: "2026-11-18"
origin: original
license: "MIT-0"
inputs:
  - name: feedback_files
    description: "Optional feedback files: CSV or XLSX survey or support exports, and DOCX or PDF interview notes"
    type: path
    required: false
  - name: tracker_label
    description: "Optional Jira or Asana label or tag that marks feedback tickets"
    type: string
    required: false
  - name: backlog_project
    description: "Optional Jira project key or Asana project name to match themes against existing backlog items"
    type: string
    required: false
  - name: chat_channel
    description: "Optional Slack or Teams channel to read feedback from, named by the user"
    type: string
    required: false
  - name: date_range
    description: "Period to include, for example 'last 90 days' (default: all data provided)"
    type: string
    required: false
tools: [file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab, get_current_time]
checksum: "sha256:0cd4fd1a0d375e54d76ddc505f47706b40f5a3978c9d3dfcc3acc244c10d3119"
id: "2e523271-91f3-47a6-9362-395d4e5306ba"
---

## Overview

Turns scattered customer feedback into a short list of evidence-backed themes. It ingests survey and support exports, interview notes, feedback tickets carrying a label, and optionally a chat channel the user names. It normalizes and de-duplicates the records, clusters them into themes, scores each theme by frequency and severity, breaks it down by segment, picks representative verbatim quotes with personal data redacted, and links each theme to existing backlog items or flags that none match. Output is an HTML insight report, an XLSX theme table, and recommended next actions. Every count and quote traces to a source record.

## Workflow


<Goal>
Produce an insight report that a product team can act on: a ranked theme table with frequency, severity, segment mix, and score; one to three redacted verbatim quotes per theme; the matching backlog items or a "no matching item" flag; the sample size and source mix; and recommended next actions. Nothing in the report is invented.
</Goal>

<Definitions>

<Definition - Feedback Record>
One distinct piece of customer feedback with: record ID, source (survey, support, interview, tracker, chat), date, segment fields if present (plan, customer size, region, role), text, and any rating. Duplicates are merged into one record that keeps all source IDs, but only with evidence: the same customer shown by a matching identifier before redaction (email, account ID, or name) and the same issue within 7 days, or the same text copied across sources. Similar complaints from different or unidentified customers stay separate records. List every merge with its reason, so the before and after counts can be checked.
</Definition - Feedback Record>

<Definition - Severity Scale>
4 Blocker: customer cannot complete a core task, or threatens to churn. 3 Major: core task possible only with a painful workaround. 2 Moderate: friction or missing capability on a non-core task. 1 Minor: cosmetic or nice to have. Each record gets one severity; a theme's severity is the mean of its records, rounded to one decimal.
</Definition - Severity Scale>

<Definition - Theme Score>
Score = frequency (number of distinct records in the theme) x theme severity. Also report frequency as a share of the total sample, the count per segment, and the number of distinct customers when a customer field exists, so one vocal customer cannot pass as a broad theme. Themes with fewer than 3 records are listed as emerging, not ranked.
</Definition - Theme Score>

<Definition - PII Redaction>
Replace personal names with [name], email addresses with [email], phone numbers with [phone], account, customer, order, or ticket IDs with [id], and street addresses with [address]. Company names of customers become [company]. Redaction applies to quotes, theme descriptions, and every exported file.
</Definition - PII Redaction>

<Definition - Backlog Match>
A theme matches a backlog item when the item's title or description shares the theme's key terms or clearly describes the same problem or capability. Label each match strong or partial. If no item qualifies, write "no matching item".
</Definition - Backlog Match>

</Definitions>

<Rules>
1. Never invent quotes, counts, segments, or customer details. Every quote is verbatim from a single text field of a single source record (redacted per <Definition - PII Redaction>); never join a title and its notes, or text from two records, into one quote. Every count is computed with run_python.
2. Always show the sample size, date range, and source mix (records per source) at the top of the report, and state limitations such as small samples or one dominant source.
3. Redact PII in every output, including chat summaries and tracker comments. Never output raw contact details or IDs.
4. Read a Slack or Teams channel only if the user names it, and only for the stated date range.
5. Never create, edit, or comment on tracker items, and never post to Slack or Teams, without explicit user approval of the exact content and destination.
6. Do not include internal or confidential information from any company beyond what the user supplies for this analysis, and do not add company-specific names or programs. Keep the method generic for any product.
7. Distinguish what customers said from your interpretation. Label recommendations as recommendations.
</Rules>

<Agent Annotations>
Workflow steps use these prefixes:
- [Agent] = Execute using tools. Do not involve the user.
- [Ask user] = Present to the user and wait for a response before continuing.
- [Decide] = Evaluate conditions and follow the appropriate branch.
- [Think] = Reason internally before proceeding. Do not call tools or output to the user.
</Agent Annotations>

<Gotchas>
- Survey exports often put several answers in one row. Split each open-text answer into its own record and keep the row ID.
- Support exports include agent replies. Keep only the customer's words.
- Interview notes are paraphrased by the interviewer. Quote only text the notes mark as a direct quote, and label paraphrase as such.
- Chat channels mix feedback with internal discussion. Include only messages that relay what a customer said.
</Gotchas>

<Instructions>

<Workflow - Help
description="Show the cfs command menu."
tools=[]
triggers=["cfs help", "cfs", "User asks what this skill can do"]
>

1. [Agent] Render <Resource key="help-menu">, then stop and wait for the user's choice.
   Validate: The menu lists `cfs help` and `cfs synthesize`, each with one line.
   If fails: Render it again from <Resource key="help-menu">.

</Workflow - Help>

<Workflow - Synthesize Feedback
description="Ingest, de-duplicate, cluster, score, and redact customer feedback, link themes to the backlog, and produce an insight report."
tools=[file_read, file_read_docx, file_read_pdf, run_python, file_write, open_in_session_tab, get_current_time]
triggers=["cfs synthesize", "synthesize customer feedback", "find themes in this survey", "analyze support tickets", "summarize interview notes", "voice of the customer report", "map feedback to the backlog"]
>

1. [Agent] Read the Pre-requisites in assets/README.md and check which work tracker connector (Jira or Asana) and chat connector (Slack or Teams) are available. Get the current date with get_current_time to resolve {{date_range}}. List the sources that can be used: {{feedback_files}}, tickets with {{tracker_label}}, and {{chat_channel}}.
   Validate: At least one source is available: a provided file or pasted text, a tracker label with a connected tracker, or a named channel with a connected chat connector.
   If fails: Stop. Tell the user this skill needs feedback files (CSV, XLSX, DOCX, PDF, or pasted text), or the Jira or Asana connector with a label, or the Slack or Teams connector with a channel name (Customize > Connectors), and ask for one.

2. [Ask user] Show the sources and date range you will use, and ask where to save the report, theme table, and working files.
   Validate: The user confirms the sources and gives a save location.
   If fails: Use the listed sources. If the user does not name a save location, use the session's default output folder and tell the user the path.

3. [Agent] Read each source: files with file_read, file_read_docx, or file_read_pdf; tickets carrying {{tracker_label}} using the Jira or Asana connector; and messages in {{chat_channel}} using the Slack or Teams connector, limited to {{date_range}}. Tracker and chat results may come back in pages; keep requesting pages until the date range is covered or no pages remain.
   Validate: Each requested source returned data or was reported as empty.
   If fails: Tell the user which source failed and why, and continue with the others if any returned data.

4. [Agent] With run_python, normalize the data into records per <Definition - Feedback Record>, apply the source cleanup in <Gotchas>, de-duplicate, and apply <Definition - PII Redaction>. Count records per source. Save the redacted record table as a CSV at the chosen location with file_write, so a resumed run can start from it instead of re-reading the sources.
   Validate: A record table exists with a total count, a per-source count, and a duplicate count, no unredacted email or phone pattern remains, and the CSV is saved.
   If fails: Show the columns or files that could not be parsed and ask the user which fields hold the feedback text, date, and segment.

5. [Think] Read the records and cluster them into themes by underlying problem or need, not by product area alone. Name each theme as a customer problem. Keep different symptoms of the same capability in one theme when the same team or backlog item would fix them (for example, a card that won't save and a saved card that disappears), and list each symptom as a sub-issue with its count. Split them only when they need different fixes. Praise and positive feedback are not problem themes: never rank them in the theme table or score them. Count them in a separate "What customers like" section with their record count and one or two quotes. Assign each record one primary theme and a severity per <Definition - Severity Scale>.
   Validate: Every record has one primary theme (or is marked unassigned) and one severity.
   If fails: Mark the records that do not fit as unassigned and continue.

6. [Agent] Compute frequency, share, segment counts, distinct customers, mean severity, and score per <Definition - Theme Score> with run_python, and save the computed theme table (theme, sub-issues, counts, score) as a CSV next to the report. Every count in the report, including any count of contacts or emails, comes from that run_python output, not from reading the data by eye. Select one to three verbatim quotes per theme that represent the range of the theme, using only redacted text.
   Validate: Theme counts add up to the record total (plus unassigned), every count in the report matches the saved CSV, and every quote matches a source record exactly after redaction.
   If fails: Recompute, and drop any quote that cannot be matched to a record.

7. [Decide] Is a backlog source available ({{backlog_project}} with a connected tracker, or a backlog file)?
   - Yes: continue to step 8.
   - No: mark backlog links as "not checked" and skip to step 9.
   Validate: One branch is chosen.
   If fails: Mark backlog links as "not checked" and skip to step 9.

8. [Agent] Read open items in {{backlog_project}} (requesting further pages until none remain) or the backlog file, and match each theme per <Definition - Backlog Match>.
   Validate: Each theme has at least one match labeled strong or partial, or "no matching item".
   If fails: Mark backlog links as "not checked" and say why in the report.

9. [Agent] Write the report with <Resource key="insight-report-template"> as HTML using the html_design system skill, and the theme table as XLSX using the canvas_xlsx system skill, with file_write at the chosen location. Open the report with open_in_session_tab.
   Validate: The report shows sample size, date range, source mix, ranked themes, emerging themes, quotes, backlog links, and next actions, and the XLSX has one row per theme.
   If fails: Present the theme table and top findings as Markdown in chat.

10. [Ask user] Present the top themes and recommended next actions. Ask whether to add a comment or link on matching backlog items, create draft items for themes with no matching item, or post a summary to Slack or Teams. List the exact content and destination for each proposed change.
    Validate: The user approves the exact changes, edits them, or declines.
    If fails: Leave the outputs as files and stop.

11. [Decide] What did the user approve?
    - Tracker changes: continue to step 12.
    - Only a chat post: skip to step 13.
    - Neither: stop.
    Validate: One branch is chosen.
    If fails: Ask the user which option they want.

12. [Agent] Using the Jira or Asana connector, apply only the approved tracker comments, links, or draft items, using redacted text only.
    Validate: Each approved change exists as approved, and nothing else changed.
    If fails: Report which changes succeeded and which failed, and give the user the remaining list to apply by hand.

13. [Agent] If a chat post was approved, post the approved summary to the approved destination using the Slack or Teams connector.
    Validate: The post succeeded, or no post was approved.
    If fails: Give the user the text to paste themselves.

</Workflow - Synthesize Feedback>

</Instructions>


<Resources>
<Resource key="help-menu">assets/help-menu.md</Resource>
<Resource key="insight-report-template">assets/insight-report-template.md</Resource>
</Resources>
