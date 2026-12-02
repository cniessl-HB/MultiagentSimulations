"""
ncm_tasks.py - RPCs for a network call manager.

Copyright 2026 - Christopher T Niessl

See LICENSE.txt for usage.
"""

class ncm_state(Enum):
    
    NEED_CONNECTION_INFO = 0
    IDLE = 1
    EXPECTING_RESPONSE = 2
    
    FAILED = 99
    SUCCESS = 100


class ncm_task:
    def __init__(
        self,
        task_name_root: str,
        task_state: ncm_state,
    ):
        self._task_name_root = task_name_root
        self._uuid = uuid.uuid4()
        self._full_task_name = self._task_name_root + "_" + str(self._uuid)
        self._task_state = task_state
        self._completion_notifier = threading.Event()
        self._outbound_packet = None

    def get_full_task_name(self):
        return self._full_task_name

    def get_outbound_packet(self):
        ret_packet = self._outbound_packet
        self._outbound_packet = None
        return ret_packet

    def handle_input(self, input_json) -> bool:
        raise NotImplementedError

class init_task(ncm_task):
    
    def __init__(self):
        self._super(self, "peer_connect", ncm_state.NEED_CONNECTION_INFO)
    
    def handle_input(self, input_json) -> bool:
        packet_type = input_json["packet_type"]
        if packet_type != PACK_TYPE_PEER_NETWORK_INFO:
            # Set outbound packet to request PEER_NETWORK_INFO
            self._outbound_packet = create_from(GET_PEER_NETWORK_INFO)
            self._outbound_packet["packet_id"] = self._uuid
            # TODO: Setup outbound packet
            return False
        else:
            # TODO: provide means to pass up peer info to ncm to distributed table
            self._task_state = ncm_state.SUCCESS
            return True
