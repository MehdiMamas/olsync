# olsync

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/MehdiMamas/olsync/badge)](https://scorecard.dev/viewer/?uri=github.com/MehdiMamas/olsync)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17256/badge)](https://www.bestpractices.dev/projects/17256)

Sync a local folder to an Overleaf project every time you save a file. Works on free Overleaf accounts.

It is one small Python script on top of [olcli](https://github.com/aloth/olcli), which does all the talking to Overleaf. olsync only adds the missing piece: it watches the folder and runs `olcli sync` when files change.

## Requirements

- Python 3.8 or newer (no packages needed)
- Node 22 or newer, and olcli: `npm install -g @aloth/olcli`

## Setup (once per folder)

```
olcli auth --browser
cd path/to/your/paper
olcli sync . --project <overleaf project id or name> --no-delete
```

The project id is the last part of the project's Overleaf link. The second command links the folder to the project (it writes `.olcli.json`).

## Use

```
python olsync.py path/to/your/paper
```

Leave the terminal open. After every saved edit it prints `synced at HH:MM:SS`. Press Ctrl+C or close the terminal to stop.

## How it behaves

- Each sync pulls from Overleaf first, then pushes local changes. When the same file changed on both sides, the local copy wins; the other version stays in Overleaf's History.
- Files deleted locally are **not** deleted on Overleaf (`--no-delete`).
- Files matched by `.olignore` in the folder are not watched or uploaded.
- It checks file times every 2 seconds and waits 3 seconds for edits to settle.

## Caveats

- Not affiliated with Overleaf. olcli uses Overleaf's web endpoints, not an official API, so it can break when Overleaf changes and may not fit their terms of service. Use at your own risk.
- When the Overleaf session expires, run `olcli auth --browser` again.

## License

MIT
