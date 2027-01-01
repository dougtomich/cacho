# data/sources

One normalised JSON file per open-licensed source, written by that source's ingester
(`tools/ingest_<source>.py`) and merged into `lookup/data` by `tools/merge_sources.py`.
The file format, licence list and merge rules are in the docstring of `tools/merge_sources.py`
and in `PROGRESS.md`. Only public-domain or explicitly open-licensed data goes here.
