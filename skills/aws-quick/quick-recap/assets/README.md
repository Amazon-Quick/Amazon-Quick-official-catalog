---
description: "Human-facing overview, prerequisites and data notes for the Quick recap skill."
last_updated: 2026-12-16
---

# Quick recap

A tap-through recap of how you worked in AWS Quick: your chats, the project you kept coming back to, your busiest hours and your Quick personality.

## Overview

The skill reads your own Quick data, writes a short set of cards, and builds one self-contained HTML story. The story ends with two recap cards. Save the HTML or take a screenshot to share them. Say `qr help` to see its commands.

## Pre-requisites

No connector is required. It works best on desktop and web, where it can save and open the story file. Where it can't write files, it shows the story inline, or as a short text recap.

## What it reads

- Your own chat history in Quick, for counts and times.
- Your own message text, only inside the database: the queries count phrases and words there and return numbers, never the text.
- Your knowledge graph, for most connected people and projects (optional).
- Light memory hints for your Quick personality (optional).

The story is one HTML file with no network calls. Nothing leaves your account unless you share a screenshot or the file.

## What you can share

The page has no Share or Copy button, because the Quick preview blocks the clipboard, downloads and the share sheet. Take a screenshot of a recap card, or save the HTML and open it in a browser. Cards show habits and counts by default. Names appear only if you turn on Include names.

## License and trademarks

The MIT-0 license covers this skill's code and text only. It grants no rights to `assets/example-output.png`, or to AWS or Amazon trademarks, logos or brand assets, which remain reserved. The story uses no AWS logo. Its footer says "Made with AWS Quick" in plain text. The skill carries no brand colors: it reads them from the example image `assets/example-output.png` each time it runs, and draws only its own simple rocket and clock outlines. It bundles no font files. The page names Ember Modern Display first in its font stack, so it shows Ember only where Ember is installed.

The skill icon, `assets/party-popper.svg`, is from Lucide under the ISC license.
