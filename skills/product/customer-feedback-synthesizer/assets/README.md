---
description: "Human-facing overview, prerequisites, installation, and getting started for the Customer Feedback Synthesizer skill."
last_updated: 2026-11-18
origin: original
---

# Customer Feedback Synthesizer

Turn surveys, support tickets, interview notes, and chat feedback into scored themes with redacted quotes, linked to your backlog.

## Overview

Customer Feedback Synthesizer combines feedback from CSV or XLSX survey and support exports, DOCX or PDF interview notes, Jira or Asana tickets with a label you choose, and optionally a Slack or Teams channel you name. It normalizes and de-duplicates the records, clusters them into themes, and scores each theme by frequency and severity with a segment breakdown. Each theme gets one to three verbatim quotes with names, emails, phone numbers, and account IDs redacted, plus links to matching backlog items or a "no matching item" flag. You get an HTML insight report, an XLSX theme table, and recommended next actions. It never invents quotes or counts, and it changes nothing in your tracker or chat until you approve.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, optional): reads feedback tickets with a label and matches themes to backlog items. Without it, provide feedback and backlog as CSV or XLSX exports.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): reads feedback from a channel you name and posts the approved summary. Without it, paste the messages or skip this source.

At least one feedback source is required: files, a tracker label, or a chat channel.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML insight report.
- `canvas_xlsx`: builds the XLSX theme table.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say `cfs help` to see the commands, or say "synthesize the feedback in this survey export", "find themes in support tickets labeled customer-feedback from the last 90 days", or "map these interview notes to our backlog".
