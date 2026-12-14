import utils.configUtils as configUtils

def handle_getConfig(request, user_id, obj, json_data, config_data):
    # see also: utils/configUtils.py

    if json_data["uObj"]["uTut"] == 0:
        obj["config"] = configUtils.get_config()
    else:
        # in tutorial
        obj["config"] = configUtils.get_config_for_tutorial()
