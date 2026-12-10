---
description: "The JSON shapes the Quick Wrapped CLI takes: the stats request for the stats command, and the story (cards and recap cards) for the build and render commands, with an example of each."
last_updated: 2026-12-09
---

# Quick Wrapped: CLI input

Pass each JSON object as one string argument. The CLI rejects unknown keys and prints which field failed, with `exit_code` 2.

## Stats request (`stats --request-json`)

| Key | Type | Notes |
|---|---|---|
| `year` | number | The year to recap. |
| `time_zone` | string | The user's IANA time zone, such as `America/Los_Angeles`. Daylight saving is applied by date. |
| `utc_offset_hours` | number | Only when the time zone isn't known. The result then has `times_approximate: true`. |
| `sessions` | list | `{"title": ..., "created_at": <unix seconds>}` for each row of the chats query. |
| `message_times` | list | The unix seconds of each row of the messages query. |
| `topic_words` | list | Optional. Words for the repeat project, picked from `title_words` of a first run. |

```json
{"year": 2026, "time_zone": "America/Los_Angeles", "sessions": [{"title": "Budget plan", "created_at": 1785254400}], "message_times": [1785254460, 1785258000], "topic_words": []}
```

The response's `stats` holds `chats`, `messages`, `first_chat`, `days_with_new_chat`, `busiest_month`, `busiest_day`, `title_words`, `project`, `prime_time`, `after_midnight`, `after_midnight_nights`, and `times_approximate`. A key is missing or null when there was no data for it.

## Story (`build --story-json ... --out <file.html>`, `render --story-json ...`)

| Key | Type | Notes |
|---|---|---|
| `year` | number | Shown in the page title and share text. |
| `cards` | list | 1 to 12 story cards, in order. Alternate `theme`. |
| `recap_cards` | list | Up to 2 recap cards for the end. |

A story card has `theme` (`dark` or `light`) and `label`, plus any of:

- `big`: the headline number or word. Add `"name": true` when it is long, such as a name.
- `head` and `body`: a short line and a sentence under it.
- `items`: a numbered list of short strings, such as the top five topics.
- `stats`: rows of `{"value": ..., "label": ...}`.
- `stats_names`: rows of the same shape that replace `stats` only after the user turns on Include names.

A recap card has `title`, `theme`, and `sections`, plus optional `sections_names`, which replace `sections` after Include names. Each section has a `label` and either `big` or `lines`, with optional `small` (a smaller `big`) and `wide` (spans both columns). `lines` is a numbered list of names, such as top people, and the card numbers each line itself. Put a count in `big`, never in `lines`.

```json
{"year": 2026,
 "cards": [
  {"theme": "dark", "label": "Here's your 2026 Quick Wrapped", "big": "2026"},
  {"theme": "light", "label": "Chats since you joined", "big": 189, "body": "Over 62 days with a new chat."},
  {"theme": "dark", "label": "Your hours", "stats": [{"value": "3 PM", "label": "Prime time"}, {"value": 16, "label": "Messages after midnight"}]}
 ],
 "recap_cards": [
  {"title": "Your year in Quick", "theme": "dark",
   "sections": [{"label": "Chats", "big": 189}, {"label": "Prime time", "big": "3 PM", "small": true}],
   "sections_names": [{"label": "Chats", "big": 189}, {"label": "Top people", "lines": ["Name one", "Name two"], "wide": true}]}
 ]}
```
