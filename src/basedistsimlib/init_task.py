"""
init_task.py - RPCs for a network call manager.

Copyright 2026 - Christopher T Niessl

See LICENSE.txt for usage.
"""

from ncm_tasks import ncm_state
from schema_dict import EXPECTING_RESPONSE, NEED_CONNECTION_INFO, RETRY_GET_INFO


class init_task(ncm_task):
    
    _WAIT_RESEND_TIME = timedelta(seconds=3)
    _MAX_RETRIES_ALLOWED = 3
    
    def __init__(self, parent):
        super().__init__("peer_connect", ncm_state.NEED_CONNECTION_INFO, parent)
        self._num_retries = 0
    
    def _handle_peer_network_info(self, input_json) -> bool:
        raise NotImplementedError
    
    def _handle_packet(self, input_json) -> bool:
        packet_type = input_json["packet_type"]
        if packet_type == schema_dict.PACK_TYPE_PEER_NETWORK_INFO:
            return self._handle_peer_network_info(input_json)
        
        # Send NACK otherwise
        self._gen_packet(schema_dict.NACK_PACKET, {"packet_id": input_json["packet_id"]})
        return True
        
        """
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
        """
        
    def get_outbound_packet(self):
        ret_packet = super().get_outbound_packet()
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
