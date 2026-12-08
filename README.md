# authentico-site-releases

Public release packages of the Authentico Site WordPress plugin (sites 1 HE and 11 RU of authentico.co.il). Source: `dov-cyber/authentico-wp-updates-and-geo`, `plugins/authentico-site` (WP #166).

- `update.json` (this branch) names the current version, its package and SHA-256. The plugin's update client reads it and installs only that package when its SHA-256 matches.
- Releases `v<version>` carry `authentico-site-<version>.zip` and `.sha256`.
- Publishing: `tools/release.sh` in the source repository builds the files; they are pushed to `dist/` here with the version's notes in `dist/NOTES.md`, and the workflow `.github/workflows/publish.yml` checks them, creates the release and then moves `update.json` to the root. Each version is published on Dov's word.
