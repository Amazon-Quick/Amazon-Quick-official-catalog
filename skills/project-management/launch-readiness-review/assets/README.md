---
description: "Human-facing overview, prerequisites, installation, and getting started for the Launch Readiness Review skill."
last_updated: 2026-11-18
origin: original
---

# Launch Readiness Review

Run an evidence-based go/no-go review for a launch, with open blockers from Jira or Asana and a recorded decision.

## Overview

Launch Readiness Review prepares the go/no-go meeting. It scores a checklist across scope, quality and testing, operational readiness, security and privacy, tested rollback, docs, support and customer comms, legal and compliance, and dependencies. It pulls open launch-blocking items from your tracker using the label, priority, or fix version you name, rates each category Green, Yellow, or Red with an evidence link or "no evidence", and recommends Go, Go with conditions, or No-go from fixed criteria: any Red in a must-have category means No-go. After the meeting it records the decision, approvers, date, and conditions. It changes nothing in your tracker and posts nothing until you approve the exact content.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, required: one of the two): ensure it is installed, you are signed in, and it is enabled. It provides the open launch-blocking items. Without it, you can provide a CSV or XLSX export or paste the list instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to post the approved decision announcement to a channel you choose.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML readiness report.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say "run a launch readiness review for the checkout redesign in project ABC", "are we ready to launch? blockers are labeled launch-blocker", or "record the go/no-go decision from today's meeting". Say "lrr help" to see the commands.
