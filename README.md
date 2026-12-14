# authentico-site-releases

Public release packages of the Authentico Site and Auto Schema WordPress plugins and the Authentico New Gen theme (sites 1 HE and 11 RU of authentico.co.il). Source: `dov-cyber/authentico-wp-updates-and-geo`, `plugins/authentico-site`, `plugins/authentico-auto-schema` and `themes/authentico-new-gen` (WP #166).

- `update.json` (this branch) names the current version, its package and SHA-256. The plugin's update client reads it and installs only that package when its SHA-256 matches.
- `schema-update.json` identifies the independent Auto Schema package `authentico-auto-schema-<version>.zip` and its SHA-256 under `schema-v<version>`. Requires the Auto Schema update client in Authentico Site. Publishing does not install or activate a plugin.
- `theme-update.json` (this branch) does the same for the theme; the plugin's update client (1.4.0+) reads it too.
- Releases `v<version>` carry `authentico-site-<version>.zip` and `.sha256`; releases `theme-v<version>` carry `authentico-new-gen-<version>.zip` and `.sha256`.
- Publishing: each package's `tools/release.sh` in the source repository builds the files; they are pushed to `dist/` here (one package per push) with the version's notes in `dist/NOTES.md`, and the workflow `.github/workflows/publish.yml` checks them (manifest, SHA-256, package URL, version in the package's header, no existing tag), creates the release and then moves the manifest to the root. Each version is published on Dov's word.

## Release approval

Before creating a tag the publisher verifies an independent Ed25519 signature over a short-lived release-review/v1 receipt. Include only the compact approval.json and base64 approval.sig in dist/ alongside the existing release files. Keep private review inputs, logs and signing material out of this repository. The repository variable RELEASE_REVIEW_PUBLIC_KEY is the separately provisioned 32-byte public key in hex. Never read the key from dist/. A missing key, signature, expired receipt, wrong component, prior manifest drift, stale main, reused version or changed archive stops publication. Protect the workflow, verifier, variable and direct release rights separately before enabling the new path. One component per push. Do not rerun after an uncertain result until the tag, assets and root manifest have been reconciled.

The reviewer must establish an independently enforced freeze of the source main before final verification. Under that freeze pin WP_SOURCE_LOCK to the observed source SHA via protected configuration. Clear the pin before releasing the freeze and reconcile any in-flight run first. A variable alone cannot lock the private repository. Do not activate without enforcement. The public job compares the signed source with that pin and never reads private source. Do not push any private material to dist/ even for a dry run.

### One publication attempt per version

The first main push reserves the actual version tag by creating a single Git reference to the exact commit containing the approved files. This creates a visible tag before release assets exist. Protect all release tags against modification or deletion before activation. Use immutable clean workers. The workflow reads back the tag and requires it to exist when creating the release. A second writer cannot claim the same version by changing the receipt. Do not manually invoke the reservation command, rerun, move or delete a tag. After a timeout, missing receipt, partial upload or unexpected result reconcile the tag, release, assets and root manifest before a separately authorized recovery. A reserved tag alone is never evidence of a published package. No automatic recovery or reuse of an orphan version.
