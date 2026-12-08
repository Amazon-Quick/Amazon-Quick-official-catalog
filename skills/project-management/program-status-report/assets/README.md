---
description: "Human-facing overview, prerequisites, installation, and getting started for the Program Status Report skill."
last_updated: 2026-11-18
origin: original
---

# Program Status Report

Roll up several Jira or Asana workstreams into a weekly program status report with criteria-based RAG, milestone slip, and week-over-week changes.

## Overview

Program Status Report helps a technical program manager write the weekly update in one pass. It reads each workstream from Jira projects or epics, or Asana projects, compares milestone forecasts with baseline dates, and reports slip in days. Each workstream gets a Red, Amber, or Green status from explicit, stated criteria, with the criterion that triggered it. The report adds highlights, lowlights, top risks and issues, asks and decisions needed, and next week's plan. Give it last week's report and it shows what changed. It posts to chat only after you approve the text and the channel.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, required: one of the two): ensure it is installed, you are signed in, and it is enabled. It provides milestones, dates, and progress per workstream. Without it, you can provide a CSV or XLSX export per workstream instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to post the approved summary to a channel you choose.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML status report.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say "write this week's status report for the Checkout program across ABC, DEF, and GHI", "show milestone slip against baseline for my workstreams", or "update last week's status report and show what changed". Say "psr help" to see the commands.
