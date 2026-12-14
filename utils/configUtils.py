import copy
import json
import time
from pathlib import Path

CONFIG_PATH = Path(__file__).parents[1] / "data" / "global_config_data.json.def"

# unmodfied config
_base_config = None

# config with affectedActions applied for events
_full_config = None
_full_config_for_tutorial = None # without shopOrder changes, because event items mess it up
_active_event_ids = None

SHOP_SECTIONS = {
    "cages": (1, "cage"),
    "decos": (3, "decor"),
}


def load_base_config():
    global _base_config
    if _base_config is None:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            _base_config = json.load(f)
    return _base_config


def get_active_events(config_data):
    current_time = int(time.time())
    active_events = []
    for event in config_data["events"].values():
        start = int(event["startDate"])
        end = int(event["endDate"])
        if start <= current_time < end:
            active_events.append(event)

    return active_events

def apply_themes(config_data, events):
    for event in events:
        actions = json.loads(event["affectedActions"])

        theme = actions.get("theme")
        if isinstance(theme, dict):
            if "theme" not in config_data:
                config_data["theme"] = {}
            config_data["theme"].update(theme)

def apply_event_items(config_data, events):
    shop_additions = {section: {} for section in SHOP_SECTIONS}

    for event in events:
        actions = json.loads(event["affectedActions"])

        for section in SHOP_SECTIONS:
            items = actions.get(section)
            if not isinstance(items, dict):
                continue
            game_items = config_data["gameItems"][section]
            for item_id, overrides in items.items():
                item_id = str(item_id)
                if item_id not in game_items:
                    continue
                if isinstance(overrides, dict):
                    game_items[item_id].update(overrides)
                shop_additions[section][item_id] = None

    tabs = config_data["shopOrder"]["normal"]

    for section, (tab_index, entry_key) in SHOP_SECTIONS.items():
        item_ids = list(shop_additions[section])
        if not item_ids or tab_index >= len(tabs):
            continue
        new_entries = [
            {entry_key: int(i) if i.isdigit() else i} for i in item_ids
        ]
        # remove duplicates
        existing = [
            entry for entry in tabs[tab_index]
            if str(entry.get(entry_key)) not in shop_additions[section]
        ]
        tabs[tab_index] = new_entries + existing

def refresh_config(base, events, event_ids):
        global _full_config, _full_config_for_tutorial, _active_event_ids

        config = copy.deepcopy(base)
        apply_themes(config, events)
        _full_config_for_tutorial = copy.deepcopy(config)
        apply_event_items(config, events)
        _full_config_for_tutorial["shopOrder"] = copy.deepcopy(config["shopOrder"]) # shopOrder needs to be the config with event items, because it doesn't get refreshed by the client
        _full_config = config
        _active_event_ids = event_ids

def is_event_active():
    global _full_config, _active_event_ids

    base = load_base_config()
    events = get_active_events(base)
    event_ids = tuple(str(event.get("eventId")) for event in events)

    if _full_config is None or event_ids != _active_event_ids:
        refresh_config(base, events, event_ids)

    if not events:
        return False
    return True

def get_config():
    global _full_config, _active_event_ids

    base = load_base_config()
    events = get_active_events(base)
    event_ids = tuple(str(event.get("eventId")) for event in events)

    if not events:
        return base

    if _full_config is None or event_ids != _active_event_ids:
        refresh_config(base, events, event_ids)

    return _full_config

def get_config_for_tutorial():
    global _full_config, _full_config_for_tutorial, _active_event_ids

    base = load_base_config()
    events = get_active_events(base)
    event_ids = tuple(str(event.get("eventId")) for event in events)

    if not events:
        return base

    if _full_config is None or event_ids != _active_event_ids:
        refresh_config(base, events, event_ids)

    return _full_config_for_tutorial