# Build tools

Python 3.10+, standard library only. Everything is cached under `work/` next to this folder (override with `JR27_WORK=/some/dir`), so a re-run only fetches what is missing. The scrapers pause between requests; please keep it that way.

Run in this order:

| Step | Scripts | Result |
|---|---|---|
| RUNNET | `runnet_list.py` → `runnet_detail_dl.py` → `parse_runnet.py` | every 2027 listing with its detail page |
| e-moshicom | `moshi_list.py` → `moshi_detail_dl.py` → `moshi_extra_dl.py` → `parse_moshi.py` | running, trail, track and rogaining events dated in 2027 |
| Sports Entry | `se_list.py` → `se_detail_dl.py` → `parse_se.py` | running category, month by month |
| Smaller sources | `ltike.py`, `jtb.py`, `jaaf.py`, `jaaf26.py`, `misc_fetch.py`, `trail.py`, `trail_dl.py` | LAWSON DO! SPORTS, JTB, JAAF, AIMS, RunDida, TrailRunner.jp |
| Forecast input | `runnet_list26.py` | RUNNET races held April–December 2026 |
| Merge | `assemble.py` | `work/events.json` (calls `load.py`, `build.py`, `forecast.py`) |
| Feeds | `make_ics.py` | `work/out/*.ics`, `work/out/feeds/`, `work/out/data/` |
| Page data and README | `make_readme.py` → `make_page.py` | `work/out/README.md`, `work/out/site/` |

What the merge does, in `build.py`:

- **Triage.** Drops walks, virtual runs, volunteer and merchandise listings, other sports and anything outside Japan. Practice sessions and clinics go to a separate bucket.
- **Classify.** Reads distances from event and ticket names and assigns each race to one discipline by its longest distance, with trail, ekiden and track taking priority.
- **De-duplicate.** Listings on overlapping dates merge when their normalised names match. Two listings with different edition numbers (第N回), or where only one is a relay, never merge.

`forecast.py` projects 2026 races with no 2027 listing onto the same weekday-of-month (or the same public holiday) and reports how often that rule matched races that have already announced.

The dates in `make_ics.py` (`STAMP`, `CHECKED`, `TODAY`) and `assemble.py` (`RETRIEVED`) record when the data was read. Update them when you rebuild.
