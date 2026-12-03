---
name: harvest-peer-media
description: Harvest peer pages' and channels' posts, metadata, and subtitles with yt-dlp for the content factory's outlier analysis and research capture. Use for the weekly peer harvest and for pulling a specific video's captions or metadata.
---

# Harvest Peer Media

## Objective

Collect peer content data (titles, view and engagement counts where exposed, subtitles, metadata) in a form the factory's outlier filter and teardowns can work from.

## Required context

- The peer set in scope (the peers named in the task, or the project peer-set file if one exists).
- The harvest window (default: last 90 days) and the destination folder for raw data.

## Workflow

1. Run yt-dlp from a home IP for harvest work; datacenter IPs get bot-walled and the data comes back thin or wrong.
2. Pull metadata and subtitles before media. Most teardowns need titles, counts, and captions, not video files.
3. Save raw output in the harvest data folder, dated, one file per source, before any analysis touches it.
4. Compute medians per source and flag outliers at 3x median or better for teardown; everything else stays raw.

## Output standard

Dated raw harvest files per source, plus the outlier list the teardown step will work from.

## Guardrails

- Harvesting is research: it informs format and craft only. Peer content never becomes our copy, and peer data never touches story canon.
- Respect platform rate limits. A blocked or rate-limited source is recorded as a gap, not retried around.
- Facebook peer data does not come from this tool; the connector reads only Pages the author manages, and that limit stands.

## References

- Upstream tool: yt-dlp/yt-dlp (Unlicense), https://github.com/yt-dlp/yt-dlp. Keep it updated; sites break it often.
