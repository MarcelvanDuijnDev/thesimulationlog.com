# The Simulation Log

History, written as a server log: real events from the Big Bang until now, each with a dry log line, a short explanation of what really happened and a source. Live at [thesimulationlog.com](https://thesimulationlog.com).

## How it is built

A static site without dependencies. `build.py` (Python 3, standard library only) writes all pages from two text files:

- `data/log.txt`: the log, in order of time. Each entry is three lines: `year | date shown | kind | place | title | Wikipedia page | anniversary (MM-DD, optional)`, the log line, and what really happened. Kinds: Added, Changed, Fixed, Removed, Incident. A line with `==` starts a new period.
- `data/issues.txt`: the page with open issues and scheduled events.

After a change, run this and commit the result, including the HTML files:

```
python build.py
```

The script stops if an entry is incomplete, has the same title as another one, or is not in order of time. Search, filters and "On this day" are in `js/log.js`, all styling is in `css/site.css`.

## Writing entries

- The date and the title are always real, and there is always a source.
- The log line is short and dry: a system administrator who has seen worse.
- Where people suffered, the joke is about the system that failed, never about the people. If there is no such joke, leave it out.

Suggestions are welcome through [GitHub issues](https://github.com/MarcelvanDuijnDev/thesimulationlog.com/issues/new/choose).
