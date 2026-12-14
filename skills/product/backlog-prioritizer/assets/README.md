---
description: "Human-facing overview, prerequisites, installation, and getting started for the Backlog Prioritizer skill."
last_updated: 2026-11-18
origin: original
---

# Backlog Prioritizer

Score and rank your backlog with RICE, WSJF, or MoSCoW, see which rankings are fragile, and get a Now/Next/Later roadmap view.

## Overview

Backlog Prioritizer reads open items from Jira, Asana, or a CSV export and applies the framework you choose. It asks you for any missing scores instead of inventing them; when it suggests an estimate, the estimate is labeled "proposed" until you confirm it. Scores are computed in Python, and a sensitivity check shows which items would change rank if confidence or effort moved by one step. The result is a ranked table and a Now/Next/Later roadmap in HTML. It changes nothing in your tracker until you approve the exact updates.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, required: one of the two): ensure it is installed, you are signed in, and it is enabled. It provides the backlog and receives approved rank or priority updates. Without it, you can provide a CSV or XLSX backlog export or paste a list instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to post the approved summary to a channel you choose.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML ranking and roadmap view.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say `bp help` to see the commands, or say "RICE score the top 30 items in project ABC", "run WSJF on our feature backlog", or "build a now next later roadmap from this CSV".
