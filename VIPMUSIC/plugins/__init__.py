#
# Safe external plugin loader for VIPMUSIC.
# External code is kept in an isolated directory; existing project files are never deleted.
#
import os
import subprocess
import sys
from os.path import abspath, dirname, isfile, join

from config import EXTRA_PLUGINS, EXTRA_PLUGINS_FOLDER, EXTRA_PLUGINS_REPO
from VIPMUSIC import LOGGER

logger = LOGGER(__name__)
ROOT_DIR = abspath(join(dirname(__file__), "..", ".."))

# Exclude modules whose upstream implementation exposes secrets, performs
# unattended account/group actions, enables destructive filesystem operations,
# or contains bulk moderation/spam commands. Other plugins are attempted one
# by one; a broken optional plugin must not prevent VIPMUSIC from starting.
DISABLED_EXTRA_MODULES = {
    "filter",       # upstream /starts handler discloses bot token, DB URI and session
    "init",         # unattended assistant-bot invitations across existing dialogs
    "remote",       # remote self-promotion/demotion in arbitrary groups
    "filemanager",  # arbitrary local file inspection/deletion
    "downloadrepo", # arbitrary remote repository cloning and archiving on the host
    "voicechat",    # leaks credentials and uses eval for math expressions
    "Upgrade",      # stores GitHub tokens and uploads arbitrary repositories
    "ban",          # bulk moderation operations
    "autobroadcast",# unattended bulk messaging
    "tagall",       # bulk tagging/spam
    "single_tag",   # bulk tagging/spam
    "bot_add",      # automatic bot invitations
    "zombies",      # bulk member-removal functionality
    "ban",          # includes bulk-ban-all functionality
    "autobroadcast",# unattended bulk messaging
    "tagall",       # bulk user tagging/spam
    "single_tag",   # bulk user tagging/spam
    "bot_add",      # automatic bot invitations to chats
    "zombies",      # bulk member-removal functionality
}


def _external_path():
    folder = EXTRA_PLUGINS_FOLDER or "extra_plugins"
    candidate = abspath(join(ROOT_DIR, folder))
    if os.path.commonpath([ROOT_DIR, candidate]) != ROOT_DIR or candidate == ROOT_DIR:
        raise ValueError("EXTRA_PLUGINS_FOLDER must be a directory inside the project root.")
    return candidate


EXTERNAL_REPO_PATH = _external_path()
extra_plugins_enabled = str(EXTRA_PLUGINS).lower() == "true"


def _prepare_external_repo():
    if not extra_plugins_enabled:
        return False
    if os.path.isdir(EXTERNAL_REPO_PATH):
        if not os.path.isdir(join(EXTERNAL_REPO_PATH, ".git")):
            logger.error("Extra plugin path exists but is not a Git repository: %s", EXTERNAL_REPO_PATH)
            return False
        return True

    os.makedirs(dirname(EXTERNAL_REPO_PATH), exist_ok=True)
    result = subprocess.run(
        ["git", "clone", "--depth", "1", EXTRA_PLUGINS_REPO, EXTERNAL_REPO_PATH],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if result.returncode:
        logger.error("Unable to clone extra plugins: %s", result.stderr.strip())
        return False
    return True


def _module_names(work_dir, package_prefix, external=False):
    modules = []
    if not os.path.isdir(work_dir):
        return modules
    for root, _, filenames in os.walk(work_dir):
        for filename in filenames:
            if not filename.endswith(".py") or filename == "__init__.py":
                continue
            stem = filename[:-3]
            if external and stem in DISABLED_EXTRA_MODULES:
                logger.warning("Skipping disabled external plugin: %s", stem)
                continue
            if not stem.isidentifier():
                logger.warning("Skipping invalid Python module filename: %s", filename)
                continue
            full_path = join(root, filename)
            if not isfile(full_path):
                continue
            relative = os.path.relpath(full_path, work_dir)[:-3]
            parts = relative.split(os.sep)
            if any(not part.isidentifier() for part in parts):
                continue
            modules.append(package_prefix + "." + ".".join(parts))
    return modules


def __list_all_modules():
    modules = _module_names(dirname(__file__), "VIPMUSIC.plugins")
    if extra_plugins_enabled and _prepare_external_repo():
        # Keep the extra repository isolated. Never move or overwrite VIPMUSIC files.
        if EXTERNAL_REPO_PATH not in sys.path:
            sys.path.insert(0, EXTERNAL_REPO_PATH)
        external_plugins = join(EXTERNAL_REPO_PATH, "plugins")
        logger.info("Loading compatible extra plugins from %s", EXTRA_PLUGINS_REPO)
        modules.extend(_module_names(external_plugins, "extra_plugins.plugins", external=True))
    return sorted(set(modules))


ALL_MODULES = __list_all_modules()
__all__ = ALL_MODULES + ["ALL_MODULES"]
