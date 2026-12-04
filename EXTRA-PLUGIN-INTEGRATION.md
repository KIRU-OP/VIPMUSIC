# EXTRA-PLUGIN integration notes

VIPMUSIC can load compatible modules from KIRU-OP/EXTRA-PLUGIN without copying
its `utils` package over VIPMUSIC's own source tree.

## Configuration

The integration defaults are:

- `EXTRA_PLUGINS=True`
- `EXTRA_PLUGINS_REPO=https://github.com/KIRU-OP/EXTRA-PLUGIN.git`
- `EXTRA_PLUGINS_FOLDER=extra_plugins`

Set `EXTRA_PLUGINS=False` to turn off the optional plugin collection.

## Loading behaviour

- VIPMUSIC's own plugins remain in `VIPMUSIC/plugins`.
- The external repository is cloned into the separate `extra_plugins/` directory.
- External plugin modules are imported under the `extra_plugins.plugins` namespace.
- Import failures are logged and skipped so an optional plugin does not abort the bot startup.
- External dependencies are listed separately in `extra-requirements.txt`.

## Safety exclusions

The following upstream modules are intentionally not imported until they are
reviewed and redesigned with explicit, scoped confirmation and permission checks:

| Module | Reason |
| --- | --- |
| `filter.py` | Contains a private command that reveals bot token, database URI and session |
| `init.py` | Automatically attempts to invite an assistant bot into existing dialogs |
| `remote.py` | Performs remote self-promotion/demotion in arbitrary groups |
| `filemanager.py` | Allows local filesystem inspection and deletion |
| `downloadrepo.py` | Clones arbitrary repositories on the bot host |
| `ban.py` | Includes a bulk-ban-all command |
| `autobroadcast.py` | Unattended bulk messaging |
| `tagall.py`, `single_tag.py` | Bulk tagging behaviour |
| `bot_add.py` | Automatic bot invitations |
| `zombies.py` | Bulk member-removal behaviour |

These exclusions do not modify or delete the source repository. They only prevent
those modules from being imported by VIPMUSIC.

## Validation status

This branch contains the integration and startup-isolation changes. A full live
Telegram test still needs to be run with valid deployment environment variables,
MongoDB access, and a test group. Import-time compatibility is not guaranteed
for every upstream plugin; failed optional imports are logged individually.
