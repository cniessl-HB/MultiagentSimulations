"""
dist_sort_table.py - Distributed organized table.

Copyright 2026 - Christopher T Niessl

See LICENSE.txt for usage.
"""

import json
import socket

from BTrees.IOBTree import IOBTree


class dist_sort_table:
    """Distributed sorted table."""

    def __init__(
        self, my_ranking: int, expected_num_agents: int, parent_object, listening_port
    ):

        # Communication related variables
        self._listening_port = listening_port

        # Distributed peer talk table
        self._my_ranking = my_ranking
        self._expected_num_agents = expected_num_agents
        self._obj_key_table = IOBTree()
        self._peer_table = IOBTree()

        # Task related variables
        self._standby_peers = []
        self._peer_connections = {}

        # Callback to manager.
        self._parent_object = parent_object

    def _accept_connection(self, client_sock, addr):
        new_network_manager = network_call_manager(client_sock, addr, self)
        net_network_manager.start()
        self._standby_peers.append(new_network_manager)

    def add_resource(self, resource) -> bool:
        new_key = self._find_next_key_to_use()
        if new_key % self._my_ranking == 0:
            self._add_to_my_table(new_key, resource)
        else:
            raise NotImplementedError

    def find_resource(self, target_key: str) -> str:
        if self._dist_key_table.has_key(target_key):
            return self._dist_key_table[target_key]
        # TODO: Add task in outstanding tasks for execution in comms_loop
        return self._continuation_find_resc(target_key)

    def get_min_key(self) -> str:
        return self._obj_key_table.minKey()

    def get_max_key(self) -> str:
        return self._obj_key_table.maxKey()

    def _add_to_my_table(self, key, resource):
        raise NotImplementedError

    def _continuation_find_resc(self, target_key: str):
        completed = False
        raise NotImplementedError
        """
        while not completed:
            with self._task_manager_mutex:
                if target_key in self._outstanding_tasks:
                    task_to_exec = self.outstanding_tasks.pop(target_key)
                    return self._process_task(task_to_exec)
            self.
        """

    def _find_next_key_to_use(self) -> int:
        # Start by finding three reference points for
        highest_known = self.get_max_key()
        raise NotImplementedError
        """
        for peer in list(self._peer_table.keys()):
        
        
        compare_list[0] = self.get_max_key()
        
        mid_peer = 
        
        compare_list[1] = 
        """

    def _handshake_peer(self, target_host, target_port) -> bool:
        raise NotImplementedError

    def _pass_request_on(self, target) -> str:
        raise NotImplementedError

    def _give_my_info(self) -> str:
        """return JSON string containing target information."""
        ret_dict = {
            "ranking": self._my_ranking,
            "min_key": self.get_min_key(),
            "max_key": self.get_max_key(),
            "hostname": self._my_host,
            "port": self._my_port,
        }

        return json.dumps(ret_dict)

    def _check_standby_peers(self):
        for peer_network_manager in self._standby_peers:
            if peer_network_manager.
        
    
    def _check_connected_peers(self):
        raise NotImplementedError

    def _comms_loop(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM, 0) as sock:
            sock.bind(("127.0.0.1", 8443))
            sock.listen(5)
            sock.settimeout(5.0)
            while self.is_running():
                try:
                    client_sock, addr = sock.accept()
                    self.accept_connection(client_sock, addr)
                except TimeoutError:
                    printf("No connection received")
                self._check_standby_peers()
                self._check_connected_peers()
