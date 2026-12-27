Authentico ACF REST API Helper 3.9.0

- New WordPress abilities over the plugin's existing functions: read, update and create a TablePress table; read and update the ACF fields of a category; read and update the stored Schema data of a post or page; add language pairs.
- Fix: stored Schema data with a quote or a backslash is saved exactly, and a value damaged by an earlier version is repaired when the right one is sent.
- Fix: ACF values keep their backslashes.

Existing REST routes keep their contract. Requires WordPress 7.2 and PHP 8.1.
