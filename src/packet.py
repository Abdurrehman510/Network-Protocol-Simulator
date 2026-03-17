"""
Network Protocol Simulator - Packet Module
Author: Abdur Rehman
Date: February 2026

This module defines the Packet class which represents a data packet
in the network simulation.
"""

import time
from typing import Optional


class Packet:
    """
    Represents a network packet with sequence number, data, and metadata.

    Attributes:
        seq_num (int): Sequence number of the packet
        data (str): Payload data
        timestamp (float): Timestamp when packet was created
        is_ack (bool): Flag indicating if this is an acknowledgment packet
        ack_num (Optional[int]): Acknowledgment number (for ACK packets)
    """

    def __init__(self, seq_num: int, data: str = "", is_ack: bool = False,
                 ack_num: Optional[int] = None):
        """
        Initialize a new packet.

        Args:
            seq_num: Sequence number of the packet
            data: Payload data (default: empty string)
            is_ack: Whether this is an ACK packet (default: False)
            ack_num: Acknowledgment number for ACK packets (default: None)
        """
        self.seq_num = seq_num
        self.data = data
        self.timestamp = time.time()
        self.is_ack = is_ack
        self.ack_num = ack_num if ack_num is not None else seq_num

    def __str__(self) -> str:
        """String representation of the packet."""
        if self.is_ack:
            return f"ACK[{self.ack_num}]"
        return f"PKT[{self.seq_num}]: {self.data[:20]}{'...' if len(self.data) > 20 else ''}"

    def __repr__(self) -> str:
        """Detailed representation of the packet."""
        return (f"Packet(seq_num={self.seq_num}, is_ack={self.is_ack}, "
                f"ack_num={self.ack_num}, data_len={len(self.data)})")

    def copy(self) -> 'Packet':
        """Create a deep copy of the packet."""
        return Packet(
            seq_num=self.seq_num,
            data=self.data,
            is_ack=self.is_ack,
            ack_num=self.ack_num
        )
