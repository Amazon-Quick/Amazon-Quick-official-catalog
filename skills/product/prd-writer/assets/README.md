---
description: "Human-facing overview, prerequisites, installation, and getting started for the PRD Writer skill."
last_updated: 2026-11-18
origin: original
---

# PRD Writer

Interview, draft, and refine a product requirements document, with an optional working-backwards PRFAQ.

## Overview

PRD Writer runs a short discovery interview about the problem, target users, evidence, goals and non-goals, constraints, success metrics, risks, and launch scope, and reads any notes or research you provide. It then drafts a PRD with user stories, Given/When/Then acceptance criteria, MoSCoW-prioritized functional and non-functional requirements, success metrics with baseline and target, dependencies, risks, open questions, and milestones. Anything you have not supplied is marked TK instead of invented. After you approve, it can create a draft epic and stories in your tracker and share the draft in chat.

## Pre-requisites

- Jira Cloud or Asana (cloud connector, cloud runtime, optional): used only to create a draft epic and stories after you approve the exact list. Without it, the skill can export the list as a CSV.
- Slack or Microsoft Teams (cloud connector, cloud runtime, optional): used only to share the approved draft to a channel you choose.

No connector is required to draft the PRD or PRFAQ.

This skill also uses built-in AWS Quick system skills. They are pre-installed and marked with a System badge; make sure each is enabled in Customize > Skills (see https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html):

- `canvas_docx`: builds the PRD and PRFAQ as Word documents.
- `html_design`: builds the PRD as formatted HTML when you choose HTML output.

## Installation

1. In AWS Quick on desktop, go to Customize > Skills, choose Browse all, select the Official tab, and search for the skill by name. Choose Install. See [Browsing for more skills](https://docs.aws.amazon.com/quick/latest/userguide/skills-desktop.html).
2. Install and enable any connectors listed in Pre-requisites above. For connector setup, see https://docs.aws.amazon.com/quick/latest/userguide/connections-desktop.html

## Getting started

Say `pw help` to see the commands, or say "write a PRD for bulk export", "turn these interview notes into a PRD", or "draft a PRFAQ for our new onboarding flow".
