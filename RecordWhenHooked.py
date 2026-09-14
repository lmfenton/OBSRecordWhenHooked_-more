import obspython as obs

wanted_source_name = "AsgaardDataCollect"
file_name = "RecordWhenHooked"
recording = False
toggle = False
source = None
global_settings = None
props = None

def script_description():
    return "Starts recording when the specified Game Capture source is hooked."

def find_source():
    global source
    source = None
    sources = obs.obs_enum_sources()

    if sources is None:
        print(f"[{file_name}] No sources found.")
        return

    for s in sources:
        source_id = obs.obs_source_get_unversioned_id(s)
        name = obs.obs_source_get_name(s)

        print(f"[{file_name}] Source: {name} | ID: {source_id}")

        if source_id == "game_capture" and name == wanted_source_name:
            source = s
            print(f"[{file_name}] Found Game Capture: {name}")
            break

    obs.source_list_release(sources)

    if source is None:
        print(
            f"[{file_name}] Game Capture source not found: "
            f"{wanted_source_name}"
        )


def connect_to_source():
    if source is None:
        print(f"[{file_name}] Cannot connect: source is None.")
        return

    handler = obs.obs_source_get_signal_handler(source)

    if handler is None:
        print(f"[{file_name}] Could not get signal handler.")
        return

    obs.signal_handler_connect(handler, "hooked", callback)
    print(f"[{file_name}] Connected to 'hooked' signal.")


def callback(calldata):
    global recording
    print(f"[{file_name}] Game Capture hooked.")

    if not toggle:
        print(f"[{file_name}] Recording when hooked is disabled.")
        return

    if recording:
        print(f"[{file_name}] Already recording.")
        return

    print(f"[{file_name}] Starting recording...")
    obs.obs_frontend_recording_start()


def script_properties():
    global props

    props = obs.obs_properties_create()
    obs.obs_properties_add_bool(props,"record_when_hooked","Record when hooked")
    return props

def script_defaults(settings):
    obs.obs_data_set_default_bool(settings,"record_when_hooked",False)

def script_update(settings):
    global toggle
    toggle = obs.obs_data_get_bool(settings,"record_when_hooked")
    print(f"[{file_name}] Toggle is now: {toggle}")


def on_event(event):
    global recording, global_settings, source, props

    if event == obs.OBS_FRONTEND_EVENT_RECORDING_STARTED:
        recording = True
        print(f"[{file_name}] Recording started.")

    elif event == obs.OBS_FRONTEND_EVENT_RECORDING_STOPPED:
        recording = False
        obs.obs_data_set_bool(global_settings,"record_when_hooked", False)
        print(f"[{file_name}] Recording stopped.")

    elif event == obs.OBS_FRONTEND_EVENT_FINISHED_LOADING:
        find_source()
        if source is not None:
            connect_to_source()



def script_load(settings):
    global toggle, global_settings

    global_settings = settings
    print(f"[{file_name}] Loading script.")
    obs.obs_frontend_add_event_callback(on_event)
    find_source()
    if source is not None:
        connect_to_source()

    toggle = obs.obs_data_get_bool(settings,"record_when_hooked")

def script_unload():
    global source, global_settings

    if source is not None:
        handler = obs.obs_source_get_signal_handler(source)
        if handler is not None:
            obs.signal_handler_disconnect(handler,"hooked",callback)

    obs.obs_frontend_remove_event_callback(on_event)
    source = None
    global_settings = None
    print(f"[{file_name}] Script unloaded.")