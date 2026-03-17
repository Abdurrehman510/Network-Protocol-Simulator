"""
Network Protocol Simulator - Go-Back-N Protocol
Author: Abdur Rehman
Date: February 2026

This module implements the Go-Back-N ARQ protocol with sliding window.
"""

import random
import time
from typing import List, Optional
from packet import Packet
from network_channel import NetworkChannel


class GoBackNSender:
    """
    Sender implementation for Go-Back-N protocol.

    Uses a sliding window to send multiple packets before waiting for ACK.
    On timeout or NAK, retransmits all unacknowledged packets.
    """

    def __init__(self, channel: NetworkChannel, window_size: int = 4,
                 timeout: float = 1.0):
        """
        Initialize the sender.

        Args:
            channel: Network channel for transmission
            window_size: Size of the sending window (default: 4)
            timeout: Timeout duration in seconds (default: 1.0)
        """
        self.channel = channel
        self.window_size = window_size
        self.timeout = timeout
        self.base = 0  # Base of the window
        self.next_seq = 0  # Next sequence number to send
        self.packets_to_send: List[str] = []
        self.send_times = {}  # Track send time for each packet
        self.stats = {
            'packets_sent': 0,
            'retransmissions': 0,
            'acks_received': 0,
            'timeouts': 0,
            'window_moves': 0
        }

    def send_data(self, data_list: List[str]):
        """
        Send a list of data packets using Go-Back-N protocol.

        Args:
            data_list: List of data strings to send
        """
        self.packets_to_send = data_list
        self.base = 0
        self.next_seq = 0

        print("\n" + "="*60)
        print("GO-BACK-N PROTOCOL - TRANSMISSION START")
        print(f"Window Size: {self.window_size}")
        print("="*60)

        while self.base < len(data_list):
            # Send packets within window
            while (self.next_seq < len(data_list) and
                   self.next_seq < self.base + self.window_size):
                self._send_packet(self.next_seq)
                self.next_seq += 1

            # Wait for ACKs
            time.sleep(0.2)  # Simulate waiting

            # Check for timeout
            if self._check_timeout():
                print(f"\n  TIMEOUT! Retransmitting from base {self.base}")
                self.stats['timeouts'] += 1
                self._retransmit_window()
            else:
                # Simulate ACK reception
                self._process_acks()

        print("\n" + "="*60)
        print("GO-BACK-N PROTOCOL - TRANSMISSION COMPLETE")
        print("="*60)
        self._print_statistics()

    def _send_packet(self, seq_num: int):
        """
        Send a single packet.

        Args:
            seq_num: Sequence number of packet to send
        """
        data = self.packets_to_send[seq_num]
        packet = Packet(seq_num, data)

        position = seq_num - self.base
        window_display = self._get_window_display(seq_num)

        print(f"  Sending PKT[{seq_num}] {window_display}")

        self.channel.send(packet, None)
        self.send_times[seq_num] = time.time()
        self.stats['packets_sent'] += 1

    def _get_window_display(self, current_seq: int) -> str:
        """
        Generate window visualization string.

        Args:
            current_seq: Current sequence number being sent

        Returns:
            str: String representation of window state
        """
        window_end = min(self.base + self.window_size, len(self.packets_to_send))
        window_repr = f"[Window: {self.base}-{window_end-1}]"
        return window_repr

    def _retransmit_window(self):
        """Retransmit all packets in the current window."""
        window_end = min(self.base + self.window_size, len(self.packets_to_send))

        print(f"  Retransmitting packets {self.base} to {window_end-1}")

        for seq_num in range(self.base, window_end):
            data = self.packets_to_send[seq_num]
            packet = Packet(seq_num, data)

            print(f"    Retransmitting PKT[{seq_num}]")
            self.channel.send(packet, None)
            self.send_times[seq_num] = time.time()
            self.stats['retransmissions'] += 1

        self.next_seq = window_end

    def _check_timeout(self) -> bool:
        """
        Check if base packet has timed out.

        Returns:
            bool: True if timeout occurred, False otherwise
        """
        if self.base in self.send_times:
            elapsed = time.time() - self.send_times[self.base]
            return elapsed > self.timeout
        return False

    def _process_acks(self):
        """Process acknowledgments (simulated)."""

        # Simulate receiving cumulative ACK
        # In real implementation, this would receive actual ACK packets
        ack_num = self.base
        if random.random() > self.channel.loss_probability:
            ack_packet = Packet(ack_num, is_ack=True, ack_num=ack_num)
            self.channel.emit_event("send", ack_packet)
            self.channel.emit_event("deliver", ack_packet, delivered=True)
            self._handle_ack(ack_num)
        else:
            ack_packet = Packet(ack_num, is_ack=True, ack_num=ack_num)
            self.channel.emit_event("send", ack_packet)
            self.channel.emit_event("loss", ack_packet, delivered=False)

    def _handle_ack(self, ack_num: int):
        """
        Handle received cumulative ACK.

        Args:
            ack_num: Cumulative acknowledgment number
        """
        if ack_num >= self.base:
            print(f"  Cumulative ACK[{ack_num}] received")
            self.stats['acks_received'] += 1

            # Move window
            old_base = self.base
            self.base = ack_num + 1
            self.stats['window_moves'] += 1

            # Clean up send times
            for seq in range(old_base, self.base):
                if seq in self.send_times:
                    del self.send_times[seq]

            print(f"  Window moved: base is now {self.base}")

    def _print_statistics(self):
        """Print transmission statistics."""
        print(f"\nStatistics:")
        print(f"  Total packets sent: {self.stats['packets_sent']}")
        print(f"  Retransmissions: {self.stats['retransmissions']}")
        print(f"  ACKs received: {self.stats['acks_received']}")
        print(f"  Timeouts: {self.stats['timeouts']}")
        print(f"  Window moves: {self.stats['window_moves']}")

        if self.stats['packets_sent'] > 0:
            overhead = (self.stats['retransmissions'] /
                        self.stats['packets_sent'] * 100)
            print(f"  Retransmission overhead: {overhead:.2f}%")


class GoBackNReceiver:
    """
    Receiver implementation for Go-Back-N protocol.

    Accepts packets in order and sends cumulative acknowledgments.
    """

    def __init__(self, channel: NetworkChannel):
        """
        Initialize the receiver.

        Args:
            channel: Network channel for ACK transmission
        """
        self.channel = channel
        self.expected_seq = 0
        self.received_data: List[str] = []
        self.stats = {
            'packets_received': 0,
            'acks_sent': 0,
            'out_of_order': 0
        }

    def receive_packet(self, packet: Packet):
        """
        Process a received packet.

        Args:
            packet: Received packet
        """
        print(f"[RECEIVER] Received {packet}")
        self.stats['packets_received'] += 1

        if packet.seq_num == self.expected_seq:
            # Expected packet received
            self.received_data.append(packet.data)
            self._send_cumulative_ack(packet.seq_num)
            self.expected_seq += 1
        else:
            # Out-of-order packet, discard and send last ACK
            self.stats['out_of_order'] += 1
            print(f"[RECEIVER] Out of order! Expected {self.expected_seq}, "
                  f"got {packet.seq_num}. Discarding.")
            if self.expected_seq > 0:
                self._send_cumulative_ack(self.expected_seq - 1)

    def _send_cumulative_ack(self, seq_num: int):
        """
        Send cumulative acknowledgment.

        Args:
            seq_num: Sequence number to acknowledge (all packets up to this)
        """
        ack = Packet(seq_num, is_ack=True, ack_num=seq_num)
        self.channel.send(ack, None)
        self.stats['acks_sent'] += 1
        print(f"[RECEIVER] Sent cumulative ACK[{seq_num}]")

    def get_received_data(self) -> List[str]:
        """Get all correctly received data."""
        return self.received_data
