"""
Network Protocol Simulator - Network Channel Module
Author: Abdur Rehman
Date: February 2026

This module simulates an unreliable network channel with configurable
packet loss and delay characteristics.
"""

import random
import time
from typing import Optional, Callable
from packet import Packet


class NetworkChannel:
    """
    Simulates an unreliable network channel with packet loss and delay.

    Attributes:
        loss_probability (float): Probability of packet loss (0.0 to 1.0)
        min_delay (float): Minimum transmission delay in seconds
        max_delay (float): Maximum transmission delay in seconds
        packet_loss_count (int): Counter for lost packets
        packet_sent_count (int): Counter for sent packets
    """

    def __init__(self, loss_probability: float = 0.1,
                 min_delay: float = 0.01, max_delay: float = 0.05):
        """
        Initialize the network channel.

        Args:
            loss_probability: Probability of packet loss (default: 0.1)
            min_delay: Minimum delay in seconds (default: 0.01)
            max_delay: Maximum delay in seconds (default: 0.05)
        """
        self.loss_probability = max(0.0, min(1.0, loss_probability))
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.packet_loss_count = 0
        self.packet_sent_count = 0
        self.verbose = False
        self.event_hook: Optional[Callable] = None

    def set_event_hook(self, hook: Optional[Callable]):
        """Attach an event hook for visualization events."""
        self.event_hook = hook

    def emit_event(self, event_type: str, packet: Packet, delivered: Optional[bool] = None):
        """Public helper to emit visualization events."""
        self._emit_event(event_type, packet, delivered)

    def _emit_event(self, event_type: str, packet: Packet, delivered: Optional[bool] = None):
        """Emit a channel event if a hook is attached."""
        if not self.event_hook:
            return
        try:
            self.event_hook({
                "type": event_type,
                "packet": packet,
                "delivered": delivered
            })
        except Exception:
            # Never break simulation for visualization issues
            pass

    def send(self, packet: Packet, callback: Optional[Callable] = None) -> bool:
        """
        Send a packet through the channel.

        The packet may be lost based on loss_probability. If not lost,
        it is delivered after a random delay.

        Args:
            packet: Packet to send
            callback: Optional callback function to call upon delivery

        Returns:
            bool: True if packet was sent (not lost), False if lost
        """
        self.packet_sent_count += 1
        self._emit_event("send", packet)

        # Simulate packet loss
        if random.random() < self.loss_probability:
            self.packet_loss_count += 1
            if self.verbose:
                print(f"[CHANNEL] Packet lost: {packet}")
            self._emit_event("loss", packet, delivered=False)
            return False

        # Simulate network delay
        delay = random.uniform(self.min_delay, self.max_delay)
        time.sleep(delay)

        if self.verbose:
            print(f"[CHANNEL] Packet delivered: {packet} (delay: {delay:.3f}s)")

        # Deliver packet via callback
        self._emit_event("deliver", packet, delivered=True)
        if callback:
            callback(packet)

        return True

    def get_statistics(self) -> dict:
        """
        Get channel statistics.

        Returns:
            dict: Dictionary containing loss rate and packet counts
        """
        loss_rate = (self.packet_loss_count / self.packet_sent_count
                     if self.packet_sent_count > 0 else 0.0)

        return {
            'packets_sent': self.packet_sent_count,
            'packets_lost': self.packet_loss_count,
            'loss_rate': loss_rate,
            'configured_loss_probability': self.loss_probability
        }

    def reset_statistics(self):
        """Reset all statistics counters."""
        self.packet_loss_count = 0
        self.packet_sent_count = 0

    def set_verbose(self, verbose: bool):
        """Enable or disable verbose logging."""
        self.verbose = verbose
