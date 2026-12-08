---
description: "Human-facing overview, prerequisites, installation, and getting started for the Sprint Retrospective Facilitator skill."
last_updated: 2026-11-18
origin: original
---

# Sprint Retrospective Facilitator

Run a blameless sprint retrospective with the right format, clustered themes, and 1 to 3 owned improvement actions.

## Overview

Sprint Retrospective Facilitator helps you plan and close the loop on a retrospective. It recommends a format (Start/Stop/Continue, 4Ls, Sailboat, or Mad/Sad/Glad), writes a timed facilitation plan with prompts, and clusters raw notes from a file, pasted text, or a Slack or Teams thread into anonymized themes. It checks whether last retro's action items were done, then helps the team agree on up to three SMART actions with an owner and a due date. It never blames individuals and creates nothing in your tracker until you approve the exact items.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, optional): ensure it is installed, you are signed in, and it is enabled. It provides previous retro action items and receives approved new ones. Without it, you can paste previous actions or provide a CSV or XLSX export instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used to read a retro thread and to post the approved summary to a channel you choose. Without it, provide notes as a file or pasted text.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `html_design`: builds the formatted HTML facilitation plan and retro summary.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say "plan a 45 minute retro for the Payments team", "pick a retro format after a stressful sprint", or "summarize these retro notes and check last sprint's action items in project ABC". Say "srf help" to see the commands.
