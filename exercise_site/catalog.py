"""Read YAML safely, reject ambiguous data, and validate cross-references."""
from pathlib import Path
import re
import yaml
from exercise_site.video import parse_video, playlist_urls


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate YAML keys instead of quietly discarding an earlier value."""


def unique_mapping(loader: UniqueLoader, node):
    """Build a YAML mapping while checking each key is unique."""
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str):
            raise ValueError("YAML mapping keys must be text.")
        if key in result:
            raise ValueError(f"Duplicate YAML key: {key!r}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)
FIELDS = {
    "exercises": {"id", "title", "category", "summary", "instructions", "dose", "equipment", "favorite", "video", "notes"},
    "routines": {"id", "title", "summary", "exercises", "playlist_ids"},
    "playlists": {"id", "title", "summary", "url"},
}


def require_text(record: dict, key: str) -> str:
    """Require a nonempty text field and return it unchanged."""
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be nonempty text.")
    return value


def text_list(value: object, name: str) -> list[str]:
    """Check a list contains only nonempty strings."""
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{name} must be a list of nonempty strings.")
    return value


def read_records(path: Path, kind: str) -> list[dict]:
    """Load one collection and validate its shared fields before normalization."""
    try:
        document = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
        if not isinstance(document, dict) or set(document) != {kind} or not isinstance(document[kind], list):
            raise ValueError(f"Expected a single '{kind}:' list.")
        seen = set()
        for item in document[kind]:
            if not isinstance(item, dict) or set(item) - FIELDS[kind]:
                raise ValueError(f"Unknown fields or invalid record in {kind}.")
            identifier = require_text(item, "id")
            if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", identifier):
                raise ValueError(f"Invalid id {identifier!r}; use lowercase words joined by hyphens.")
            if identifier in seen:
                raise ValueError(f"Duplicate id {identifier!r} in {kind}.")
            seen.add(identifier)
            require_text(item, "title")
            for key in {"summary", "dose", "equipment", "notes", "category"} & item.keys():
                if not isinstance(item[key], str):
                    raise ValueError(f"{identifier}.{key} must be text; quote numbers and YAML special words.")
        return document[kind]
    except (ValueError, yaml.YAMLError) as error:
        raise ValueError(f"{path.name}: {error}") from error


def load_catalog(directory: Path) -> dict:
    """Load all collections, normalize links, and check routine references."""
    catalog = {kind: read_records(directory / f"{kind}.yaml", kind) for kind in FIELDS}
    for exercise in catalog["exercises"]:
        try:
            require_text(exercise, "category")
            exercise.setdefault("favorite", False)
            if type(exercise["favorite"]) is not bool:
                raise ValueError("favorite must be true or false.")
            exercise["instructions"] = text_list(exercise.get("instructions", []), "instructions")
            video = parse_video(exercise.get("video"))
            exercise["video"] = video.as_json() if video else None
        except ValueError as error:
            raise ValueError(f"exercises.yaml / {exercise['id']}: {error}") from error
    for playlist in catalog["playlists"]:
        try:
            reference = playlist.get("url")
            if reference is not None and (not isinstance(reference, str) or not reference):
                raise ValueError("url must be a YouTube playlist URL, ID, or null.")
            watch, embed = playlist_urls(reference) if reference else (None, None)
            playlist.update(watch_url=watch, embed_url=embed)
        except ValueError as error:
            raise ValueError(f"playlists.yaml / {playlist['id']}: {error}") from error
    exercise_ids = {item["id"] for item in catalog["exercises"]}
    playlist_ids = {item["id"] for item in catalog["playlists"]}
    for routine in catalog["routines"]:
        for key, available in (("exercises", exercise_ids), ("playlist_ids", playlist_ids)):
            refs = text_list(routine.get(key, []), key)
            if key == "exercises" and not refs:
                raise ValueError(f"Routine {routine['id']} needs at least one exercise.")
            missing = set(refs) - available
            if missing:
                raise ValueError(f"Routine {routine['id']}: unknown {key}: {sorted(missing)}")
            if len(refs) != len(set(refs)):
                raise ValueError(f"Routine {routine['id']}: duplicate {key} references.")
            routine[key] = refs
    return {"schema_version": 1, **catalog}
