---
description: "Human-facing overview, prerequisites, installation, and getting started for the Sprint Planning Assistant skill."
last_updated: 2026-11-18
origin: original
---

# Sprint Planning Assistant

Plan the next sprint from your Jira or Asana backlog with capacity, a velocity-based forecast, a sprint goal, and a readiness check.

## Overview

Sprint Planning Assistant does the arithmetic before sprint planning so the team can spend the meeting on trade-offs. It reads the ranked backlog and recent sprints, computes capacity from each person's availability, forecasts a commitment range from velocity, proposes a sprint goal, and fills the sprint in backlog order. Items without estimates, acceptance criteria, or with open blockers go on a separate readiness list. It changes nothing in your tracker until you approve the exact changes.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, required: one of the two): ensure it is installed, you are signed in, and it is enabled. It provides the backlog and sprint history. Without it, you can provide a CSV or XLSX backlog export instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to post the approved plan summary to a channel you choose.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML sprint plan.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say "plan the next sprint for project ABC", "how much can we commit to next sprint", or "draft a sprint goal from the top of the backlog". Say "spa help" to see the commands.
