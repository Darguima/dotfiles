#!/usr/bin/env python3
"""Apply the declared Zen Browser settings to the installation's default profile."""

import configparser
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import lz4.block


MAGIC = b"mozLz40\0"


def profile_path(app_data, profiles, section):
    entry = profiles[section]
    path = Path(entry["Path"])
    if entry.get("IsRelative", "1") == "1":
        path = app_data / path
    return path.resolve()


def find_profile(app_data):
    profiles_file = app_data / "profiles.ini"
    if not profiles_file.exists():
        return None, "profiles.ini does not exist", True

    profiles = configparser.ConfigParser()
    try:
        profiles.read(profiles_file)
    except configparser.Error as error:
        return None, f"could not read profiles.ini: {error}", False

    profile_sections = [
        section
        for section in profiles.sections()
        if section.lower().startswith("profile")
    ]
    if not profile_sections:
        return None, "profiles.ini contains no profiles", True

    install_defaults = [
        values.get("Default")
        for section, values in profiles.items()
        if section.lower().startswith("install") and values.get("Default")
    ]
    install_paths = {
        (app_data / value).resolve()
        if not Path(value).is_absolute()
        else Path(value).resolve()
        for value in install_defaults
    }
    matches = [
        section
        for section in profile_sections
        if profile_path(app_data, profiles, section) in install_paths
    ]

    defaults = [
        section
        for section in profile_sections
        if profiles[section].get("Default") == "1"
    ]
    candidates = matches or defaults
    if not candidates and len(profile_sections) == 1:
        candidates = profile_sections
    if len(candidates) != 1:
        return None, "the default profile is ambiguous", False

    path = profile_path(app_data, profiles, candidates[0])
    if not path.is_dir():
        return None, "the profile directory does not exist", True
    return path, "", False


def start_headless_zen():
    try:
        result = subprocess.run(
            ["zen-browser", "--headless", "--screenshot", "/dev/null", "about:blank"],
            capture_output=True,
            text=True,
            timeout=45,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"headless startup could not run: {error}"

    if result.returncode:
        details = result.stderr.strip().splitlines()
        reason = details[-1] if details else f"exit code {result.returncode}"
        return f"headless startup failed: {reason}"
    return ""


def read_session(session_file):
    data = session_file.read_bytes()
    size = int.from_bytes(data[8:12], "little")
    decoded = lz4.block.decompress(data[12:], uncompressed_size=size)
    return json.loads(decoded)


def write_atomically(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary.write(data)
        temporary.flush()
        os.fsync(temporary.fileno())
        temporary_path = Path(temporary.name)
    os.replace(temporary_path, path)


def load_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def update_regular_tabs(tabs, current_spaces, workspaces):
    current_names = {space["uuid"]: space.get("name") for space in current_spaces}
    configured_ids = {space["uuid"] for space in workspaces}
    configured_names = {space["name"]: space["uuid"] for space in workspaces}
    default_workspace = workspaces[0]["uuid"]
    updated_tabs = []

    for tab in tabs:
        if tab.get("zenEssential"):
            continue

        tab = dict(tab)
        workspace_id = tab.get("zenWorkspace")
        if workspace_id and workspace_id not in configured_ids:
            workspace_name = current_names.get(workspace_id)
            tab["zenWorkspace"] = configured_names.get(
                workspace_name, default_workspace
            )
        updated_tabs.append(tab)

    return updated_tabs


def configure_profile(profile):
    config_dir = Path(__file__).parent
    shortcuts_file = config_dir / "customKeys.json"
    workspaces_file = config_dir / "workspaces.json"
    essentials_file = config_dir / "essentials.json"
    session_file = profile / "zen-sessions.jsonlz4"
    shortcuts_target = profile / "customKeys.json"

    if not session_file.is_file():
        return (
            False,
            "Zen session data is missing. Open and close Zen Browser, then run the dotfiles again.",
        )

    shortcuts = shortcuts_file.read_bytes()
    workspaces = load_json(workspaces_file)
    essentials = load_json(essentials_file)
    session = read_session(session_file)

    updated_session = dict(session)
    updated_session["spaces"] = workspaces
    updated_session["tabs"] = (
        update_regular_tabs(
            session.get("tabs", []), session.get("spaces", []), workspaces
        )
        + essentials
    )

    session_changed = updated_session != session
    shortcuts_changed = (
        not shortcuts_target.exists() or shortcuts_target.read_bytes() != shortcuts
    )

    if session_changed:
        encoded = json.dumps(updated_session, ensure_ascii=False).encode("utf-8")
        compressed = MAGIC + len(encoded).to_bytes(4, "little")
        compressed += lz4.block.compress(encoded, store_size=False)

    if shortcuts_changed:
        write_atomically(shortcuts_target, shortcuts)
    if session_changed:
        write_atomically(session_file, compressed)

    return (
        shortcuts_changed or session_changed,
        "Zen Browser settings applied."
        if shortcuts_changed or session_changed
        else "Zen Browser is already configured.",
    )


def main():
    app_data = Path(sys.argv[1]) / ".config" / "zen"
    profile, reason, can_start = find_profile(app_data)

    if not profile and can_start:
        headless_error = start_headless_zen()
        if headless_error:
            return False, f"Zen configuration skipped (headless start): {headless_error}."
        profile, reason, _ = find_profile(app_data)

    if not profile:
        return False, f"Zen configuration skipped (no profile): {reason}."

    return configure_profile(profile)


if __name__ == "__main__":
    try:
        changed, message = main()
        print(json.dumps({"changed": changed, "message": message}))
    except Exception as error:
        print(
            json.dumps(
                {
                    "changed": False,
                    "message": f"Zen configuration skipped: {error}",
                }
            )
        )
        sys.exit(1)
