# arr-tag-clean

## Project

Python CLI that queries *arr servers for items carrying a named tag and removes it using the bulk editor endpoint. Both Radarr and Sonarr are fully implemented.

## Layout

    arr_tool/
      config.py        # load + validate config/config.json (case-insensitive provider lookup)
      http.py          # ArrClient: requests.Session wrapper (X-Api-Key, timeout, raise_for_status, put())
      models.py        # TaggedItem dataclass (provider, item_id, label)
      providers/
        base.py        # ArrProvider ABC: test_connection / get_tag_id / get_tagged / remove_tag
        radarr.py      # RadarrProvider (tags on movies; bulk editor: PUT /api/v3/movie/editor)
        sonarr.py      # SonarrProvider (tags on series; bulk editor: PUT /api/v3/series/editor)
      cli.py           # argparse entry point + _cmd_clean_tag dispatch
    main.py            # shim: from arr_tool.cli import main; main()
    tests/             # test_config.py, test_radarr.py, test_sonarr.py, test_cli.py (all HTTP mocked)

## Running

```bash
.venv/bin/python3 main.py clean-tag --provider radarr --tag "tagname"           # dry-run
.venv/bin/python3 main.py clean-tag --provider radarr --tag "tagname" --execute # remove immediately
```

## Tests

```bash
.venv/bin/pytest tests/ -v
```

No live server needed — all HTTP is mocked via `unittest.mock`.

## Key facts

- **Radarr bulk editor:** `PUT /api/v3/movie/editor` with `{movieIds, tags, applyTags: "remove"}` (verified live 2026-06-05 against bbm.lan:7878 via remove+restore round-trip).
- **Sonarr bulk editor:** `PUT /api/v3/series/editor` with `{seriesIds, tags, applyTags: "remove"}` (verified live 2026-06-05 against bbm.lan:8989 via remove+restore round-trip).
- **Sonarr operates at series level** — tags are on series objects, not episodes.
- **Tag resolution:** `GET /api/v3/tag` returns `[{id, label}]`; matched case-insensitively.
- **Tag not found** → exit 1. **No items match** → exit 0 (valid no-op).
- **CLI exit codes:** 0 = success or any decline; 1 = error; 2 = argparse usage error.

## Config format

```json
{
  "RADARR": {"URL": "http://host:7878", "API_KEY": "..."},
  "SONARR": {"URL": "http://host:8989", "API_KEY": "..."}
}
```

Save as `config/config.json` (gitignored).

## Working here

- Live servers at `http://bbm.lan:7878` (Radarr) and `http://bbm.lan:8989` (Sonarr) with real keys.
- `--execute` causes **real tag removal** — dry-run by default; don't `--execute` without intent.
- Tests are fully mocked — `.venv/bin/pytest tests/ -v`, no server needed.

## Dependencies

- `requests` — approved third-party dep for HTTP.
- `pytest` — dev only.
- Everything else is stdlib. Installed in `.venv/` (Python 3.14).
