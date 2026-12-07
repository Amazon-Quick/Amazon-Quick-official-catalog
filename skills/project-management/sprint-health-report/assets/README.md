---
description: "Human-facing overview, prerequisites, installation, and getting started for the Sprint Health Report skill."
last_updated: 2026-11-18
origin: original
---

# Sprint Health Report

See how an active or just-closed sprint is really going, with a burndown or burnup chart, scope change, blockers, and a clear goal-at-risk call.

## Overview

Sprint Health Report reads a sprint from Jira or Asana and rebuilds its progress from status history. It shows committed versus done, carryover, scope added or removed after the sprint started, open blockers with their age, and items stuck in one status longer than you allow. It then says whether the sprint goal is at risk and which condition triggered that answer. The HTML report uses team-level metrics only and never ranks individuals. It posts a summary to chat only after you approve the text and the channel.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, required: one of the two): ensure it is installed, you are signed in, and it is enabled. It provides the sprint items and status history. Without it, you can provide a CSV or XLSX sprint export instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to post the approved summary to a channel you choose.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML sprint health report with the embedded chart.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say "how is the current sprint going for project ABC", "show me a burnup for last sprint", or "is our sprint goal at risk and what is stuck". Say "shr help" to see the commands.
