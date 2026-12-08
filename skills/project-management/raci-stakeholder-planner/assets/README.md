---
description: "Human-facing overview, prerequisites, installation, and getting started for the RACI and Stakeholder Planner skill."
last_updated: 2026-11-18
origin: original
---

# RACI and Stakeholder Planner

Turn a program charter into a validated RACI matrix, a stakeholder map, and a communications plan.

## Overview

RACI and Stakeholder Planner makes ownership and communication explicit for a program or project. From a charter, scope document, or a short interview, it builds a RACI matrix and validates it: exactly one Accountable per deliverable, at least one Responsible on every row, and anyone carrying too many R or A assignments flagged. It places stakeholders on an influence and interest grid (manage closely, keep satisfied, keep informed, monitor) and writes a communications plan with audience, channel, cadence, owner, and content. It can prefill owners from Jira or Asana epics. Output is an XLSX workbook and an HTML summary, shared to chat only after you approve.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, optional): ensure it is installed, you are signed in, and it is enabled if you want to prefill owners from epics or projects. Without it, provide a charter file or answer a short interview instead.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to share the approved summary to a channel you choose.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `canvas_xlsx`: builds the RACI and stakeholder workbook.
- `html_design`: builds the formatted HTML summary with the stakeholder grid.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say "build a RACI from this charter", "who should be accountable for each deliverable in project ABC", or "make a stakeholder map and comms plan for our migration program". Say "rsp help" to see the commands.
