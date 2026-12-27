"""
ncm_tasks.py - RPCs for a network call manager.

Copyright 2026 - Christopher T Niessl

See LICENSE.txt for usage.
"""

import threading
import uuid
from datetime import datetime
from typing import Any, Enum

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

    def _populate_defaults(self, schema: dict) -> dict:
        result = {}
        for key, prop in schema.get("properties", {}).items():
            if "default" in prop:
                result[key] = prop["default"]
            elif prop.get("type") == "object":
                result[key] = self._populate_defaults(prop)
        return result

    def _gen_packet(self, pack_type: dict, dict_fields: dict) -> None:
        if self._outbound_packet != None:
            raise OverwriteOutPacketError
        self._outbound_packet = self._populate_defaults(pack_type)
        for key, val in dict_fields.items():
            self._outbound_packet[key] = val
    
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

