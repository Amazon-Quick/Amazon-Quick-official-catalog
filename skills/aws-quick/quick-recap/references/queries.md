---
description: "Exact queries and counting rules for the Quick recap chat stats, so every run gets the same numbers."
last_updated: 2026-12-10
---

# Quick recap: chat stat queries

Run these with `query_conversations`. It returns at most 1,000 rows per call, so always page with `LIMIT 1000 OFFSET n` and keep going until a page returns fewer than 1,000 rows. A single unpaged call silently drops rows and changes every count.

Run the paging loop inside one run_python call and pass the rows straight to the `stats` command, so no row is copied by hand. In run_python, the tool is a function that takes `sql=` and returns `{"rows": [...], "count": n}`. AWS Quick blocks `.format()` on query strings there, so fill in `START` and `n` with `str.replace`.

Replace `START` with the unix time one day before the window starts, for example `strftime('%s','2025-12-31')` for 2026. The extra day keeps chats from the first hours of the year in time zones behind UTC. The `stats` command drops every row outside the year after converting it to local time.

## Chats

```
SELECT title, created_at FROM sessions WHERE created_at >= START ORDER BY created_at, id LIMIT 1000 OFFSET n
```

## The user's own messages (times only)

```
SELECT timestamp FROM session_messages WHERE role='user' AND timestamp >= START ORDER BY timestamp, id LIMIT 1000 OFFSET n
```

## Counting

Pass every row of both queries to the `stats` command, in the request that `references/cards.md` describes. Use its numbers as they are. Do not recount by hand or estimate.

Pick the repeat project from `title_words`, the most common words in chat titles, and run `stats` again with that word in `topic_words`. The count is approximate because it matches title words.

## Go-to ask and manners (counts only)

```
SELECT SUM(lower(content) LIKE '%can you%') AS can_you, SUM(lower(content) LIKE '%make it%') AS make_it, SUM(lower(content) LIKE '%let''s%') AS lets, SUM(lower(content) LIKE '%shorter%') AS shorter, SUM(lower(content) LIKE '%please%') AS please, SUM(lower(content) LIKE '%thank%') AS thanks FROM session_messages WHERE role='user' AND timestamp >= START AND length(content) < 2000
```

The counts are messages that contain the phrase, not every use. The go-to ask is the highest of the first four. The query returns only totals, so no message text is read.

## Word count (counts only)

```
SELECT timestamp, CASE WHEN length(trim(content)) = 0 THEN 0 ELSE length(trim(content)) - length(replace(trim(content), ' ', '')) + 1 END AS words FROM session_messages WHERE role='user' AND timestamp >= START AND length(content) < 2000 ORDER BY timestamp, id LIMIT 1000 OFFSET n
```

Page it like the others and pass every row as `message_words`, `{"timestamp": ..., "words": ...}`, to the `stats` command. The query counts words in the database and returns only a number per message, so no message text is read. The command returns `words`, `pages` (words divided by 250) and `longest_message_words`. Use them as they are.

## Time zone

Pass the user's IANA time zone as `time_zone`, such as `America/Los_Angeles`, from their saved time zone or get_current_time. If the zone isn't recognized, the command says so; pass `utc_offset_hours` instead, and say the times are approximate.
