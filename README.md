# authentico-site-releases

Public release packages of the Authentico Site and Auto Schema WordPress plugins and the Authentico New Gen theme (sites 1 HE and 11 RU of authentico.co.il). Source: `dov-cyber/authentico-wp-updates-and-geo`, `plugins/authentico-site`, `plugins/authentico-auto-schema` and `themes/authentico-new-gen` (WP #166).

- `update.json` (this branch) names the current version, its package and SHA-256. The plugin's update client reads it and installs only that package when its SHA-256 matches.
- `schema-update.json` identifies the independent Auto Schema package `authentico-auto-schema-<version>.zip` and its SHA-256 under `schema-v<version>`. Requires the Auto Schema update client in Authentico Site. Publishing does not install or activate a plugin.
- `theme-update.json` (this branch) does the same for the theme; the plugin's update client (1.4.0+) reads it too.
- Releases `v<version>` carry `authentico-site-<version>.zip` and `.sha256`; releases `theme-v<version>` carry `authentico-new-gen-<version>.zip` and `.sha256`.
- Publishing: each package's `tools/release.sh` in the source repository builds the files; they are pushed to `dist/` here (one package per push) with the version's notes in `dist/NOTES.md`, and the workflow `.github/workflows/publish.yml` checks them (manifest, SHA-256, package URL, version in the package's header, no existing tag), creates the release and then moves the manifest to the root. Each version is published on Dov's word.
