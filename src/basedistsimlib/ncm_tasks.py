"""
ncm_tasks.py - RPCs for a network call manager.

Copyright 2026 - Christopher T Niessl

See LICENSE.txt for usage.
"""

from datetime import datetime

import schema_dict
from dist_exceptions import OverwriteOutPacketError

class ncm_state(Enum):
    
    NEED_CONNECTION_INFO = 0
    IDLE = 1
    EXPECTING_RESPONSE = 2
    SEND_ACK_NOWAIT = 3
    RETRY_GET_INFO = 4
    
    
    FAILED = 99
    SUCCESS = 100


class ncm_task:
    
    def __init__(
        self,
        task_name_root: str,
        task_state: ncm_state,
        parent: Any,
    ):
        # ID and parent information variables
        self._task_name_root = task_name_root
        self._full_task_name = self._task_name_root + "_" + str(self._uuid)
        self._parent = parent
        self._uuid = uuid.uuid4()
        
        # Task state machine related variables
        self._task_state = task_state
        self._task_start_time = datetime.now()
        self._task_state_entry_time = self._task_start_time
        
        # Cleanup related variables
        self._completion_notifier = threading.Event()
        self._outbound_packet = None
        self._completed_data = None

    def _gen_packet(self, pack_type: str, dict_fields: dict) -> None:
        if self._outbound_packet != None:
            raise OverwriteOutPacketError
        self._outbound_packet = create_from(pack_type)
        for key in dict_fields:
            self._outbound_packet[key] = dict_fields[key]
    
    def _transition_state(self, new_state) -> None:
        self._task_state_entry_time = datetime.now()
        self._task_state = new_state

    def get_time_in_state(self):
        return datetime.now() - self._task_state_entry_time

    def get_full_task_name(self):
        return self._full_task_name

    def get_outbound_packet(self):
        ret_packet = self._outbound_packet
        self._outbound_packet = None
        return ret_packet
    
    def get_result(self):
        return self._completed_data

    def handle_input(self, input_json) -> bool:
        raise NotImplementedError

class init_task(ncm_task):
    
    _WAIT_RESEND_TIME = timedelta(seconds=3)
    _MAX_RETRIES_ALLOWED = 3
    
    def __init__(self, parent):
        super.__init__("peer_connect", ncm_state.NEED_CONNECTION_INFO, parent)
        self._num_retries = 0
    
    def _handle_packet(self, input_json) -> bool:
        packet_type = input_json["packet_type"]
        if packet_type != schema_dict.PACK_TYPE_PEER_NETWORK_INFO:
            # Set outbound packet to request PEER_NETWORK_INFO
            self._gen_packet(schema_dict.GET_PEER_NETWORK_INFO,
                             {"packet_id": self._uuid})
            self._task_state = ncm_state(EXPECTING_RESPONSE)
            return False
        
        target_peer = input_json["target_peer_id"]
        response_uuid = input_json["packet_id"]
        if target_peer != -1: 
            self._transition_state(ncm_state.SEND_ACK_NOWAIT)
            self._completed_data = input_json
            self._gen_packet(schema_dict.ACK_PACKET,
                             {"packet_id": self.uuid, "acked_packet_id": response_uuid})
            return True
        
        #TODO: Handle improper target_peer case
        raise NotImplementedError
    
    def get_outbound_packet(self):
        ret_packet = super.get_outbound_packet()
        if self._task_state == ncm_state(SEND_ACK_NOWAIT):
            self._transition_state(ncm_state(SUCCESS))
        if self._task_state == ncm_state(RETRY_GET_INFO):
            self._transition_statet(ncm_state(EXPECTING_RESPONSE))
        return ret_packet
    
    def handle_input(self, input_json) -> bool:
        if input_json is not None:
            return self._handle_packet(input_json)
        if self._task_state == ncm_state(NEED_CONNECTION_INFO):
            raise NotImplementedError
        elif self._task_state == ncm_state(EXPECTING_RESPONSE):
            if self.get_time_in_state() >= self._WAIT_RESEND_TIME:
                self._transition_state(ncm_state(RETRY_GET_INFO))
                raise NotImplementedError
        elif self._task_staet == ncm_state(RETRY_GET_INFO):
            self._num_retries += 1
            if self._num_retries < self._MAX_RETRIES_ALLOWED:
                raise NotImplementedError
        return False

        
        

