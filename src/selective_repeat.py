"""
Network Protocol Simulator - Selective Repeat Protocol
Author: Abdur Rehman
Date: February 2026

This module implements the Selective Repeat ARQ protocol with
individual acknowledgments and selective retransmission.
"""

import random
import time
from typing import List, Dict, Optional
from packet import Packet
from network_channel import NetworkChannel


class SelectiveRepeatSender:
    """
    Sender implementation for Selective Repeat protocol.

    Uses a sliding window and retransmits only the packets that
    are not acknowledged (selective retransmission).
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
        self.base = 0
        self.next_seq = 0
        self.packets_to_send: List[str] = []
        self.send_times: Dict[int, float] = {}
        self.acked: Dict[int, bool] = {}  # Track which packets are ACKed
        self.stats = {
            'packets_sent': 0,
            'retransmissions': 0,
            'acks_received': 0,
            'selective_retransmissions': 0,
            'window_moves': 0
        }

    def send_data(self, data_list: List[str]):
        """
        Send a list of data packets using Selective Repeat protocol.

        Args:
            data_list: List of data strings to send
        """
        self.packets_to_send = data_list
        self.base = 0
        self.next_seq = 0
        self.acked = {}

        print("\n" + "="*60)
        print("SELECTIVE REPEAT PROTOCOL - TRANSMISSION START")
        print(f"Window Size: {self.window_size}")
        print("="*60)

        while self.base < len(data_list):
            # Send new packets within window
            while (self.next_seq < len(data_list) and
                   self.next_seq < self.base + self.window_size):
                if self.next_seq not in self.acked or not self.acked[self.next_seq]:
                    self._send_packet(self.next_seq)
                self.next_seq += 1

            # Wait for ACKs
            time.sleep(0.2)

            # Check for selective timeouts and retransmit
            self._check_and_retransmit_timeouts()

            # Process ACKs (simulated)
            self._process_acks()

            # Try to move window
            self._try_move_window()

        print("\n" + "="*60)
        print("SELECTIVE REPEAT PROTOCOL - TRANSMISSION COMPLETE")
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

        window_display = self._get_window_display()
        ack_display = self._get_ack_display()

        print(f"  Sending PKT[{seq_num}] {window_display} {ack_display}")

        self.channel.send(packet, None)
        self.send_times[seq_num] = time.time()
        self.stats['packets_sent'] += 1

    def _get_window_display(self) -> str:
        """Generate window visualization string."""
        window_end = min(self.base + self.window_size, len(self.packets_to_send))
        return f"[Window: {self.base}-{window_end-1}]"

    def _get_ack_display(self) -> str:
        """Generate ACK status display for window."""
        window_end = min(self.base + self.window_size, len(self.packets_to_send))
        ack_status = ""
        for seq in range(self.base, window_end):
            if seq in self.acked and self.acked[seq]:
                ack_status += "✓"
            else:
                ack_status += "✗"
        return f"[ACKs: {ack_status}]"

    def _check_and_retransmit_timeouts(self):
        """Check for timeouts and selectively retransmit."""
        window_end = min(self.base + self.window_size, len(self.packets_to_send))

        for seq_num in range(self.base, window_end):
            if seq_num in self.send_times and (seq_num not in self.acked or
                                                 not self.acked[seq_num]):
                elapsed = time.time() - self.send_times[seq_num]

                if elapsed > self.timeout:
                    print(f"\n  Timeout for PKT[{seq_num}]! Selective retransmission")
                    self._retransmit_packet(seq_num)
                    self.stats['selective_retransmissions'] += 1

    def _retransmit_packet(self, seq_num: int):
        """
        Selectively retransmit a single packet.

        Args:
            seq_num: Sequence number of packet to retransmit
        """
        data = self.packets_to_send[seq_num]
        packet = Packet(seq_num, data)

        print(f"    Retransmitting PKT[{seq_num}]")
        self.channel.send(packet, None)
        self.send_times[seq_num] = time.time()
        self.stats['retransmissions'] += 1

    def _process_acks(self):
        """Process individual acknowledgments (simulated)."""

        window_end = min(self.base + self.window_size, len(self.packets_to_send))

        # Simulate receiving individual ACKs
        for seq_num in range(self.base, window_end):
            if seq_num not in self.acked or not self.acked[seq_num]:
                # Random ACK reception
                ack_packet = Packet(seq_num, is_ack=True, ack_num=seq_num)
                if random.random() > self.channel.loss_probability:
                    self.channel.emit_event("send", ack_packet)
                    self.channel.emit_event("deliver", ack_packet, delivered=True)
                    self._handle_ack(seq_num)
                else:
                    self.channel.emit_event("send", ack_packet)
                    self.channel.emit_event("loss", ack_packet, delivered=False)

    def _handle_ack(self, ack_num: int):
        """
        Handle received individual ACK.

        Args:
            ack_num: Sequence number being acknowledged
        """
        if ack_num not in self.acked or not self.acked[ack_num]:
            print(f"  Individual ACK[{ack_num}] received")
            self.acked[ack_num] = True
            self.stats['acks_received'] += 1

            # Clean up send time
            if ack_num in self.send_times:
                del self.send_times[ack_num]

    def _try_move_window(self):
        """Try to move the window forward if base is acknowledged."""
        old_base = self.base

        # Move window forward while base is acknowledged
        while self.base < len(self.packets_to_send) and self.acked.get(self.base, False):
            self.base += 1

        if self.base > old_base:
            self.stats['window_moves'] += 1
            print(f"  Window moved: base {old_base}->{self.base}")

    def _print_statistics(self):
        """Print transmission statistics."""
        print(f"\nStatistics:")
        print(f"  Total packets sent: {self.stats['packets_sent']}")
        print(f"  Retransmissions: {self.stats['retransmissions']}")
        print(f"  Selective retransmissions: {self.stats['selective_retransmissions']}")
        print(f"  Individual ACKs received: {self.stats['acks_received']}")
        print(f"  Window moves: {self.stats['window_moves']}")

        if self.stats['packets_sent'] > 0:
            overhead = (self.stats['retransmissions'] /
                        self.stats['packets_sent'] * 100)
            print(f"  Retransmission overhead: {overhead:.2f}%")


class SelectiveRepeatReceiver:
    """
    Receiver implementation for Selective Repeat protocol.

    Buffers out-of-order packets and sends individual acknowledgments.
    """

    def __init__(self, channel: NetworkChannel, window_size: int = 4):
        """
        Initialize the receiver.

        Args:
            channel: Network channel for ACK transmission
            window_size: Size of the receiving window (default: 4)
        """
        self.channel = channel
        self.window_size = window_size
        self.base = 0
        self.buffer: Dict[int, str] = {}  # Buffer for out-of-order packets
        self.received_data: List[str] = []
        self.stats = {
            'packets_received': 0,
            'acks_sent': 0,
            'buffered': 0,
            'delivered_from_buffer': 0
        }

    def receive_packet(self, packet: Packet):
        """
        Process a received packet.

        Args:
            packet: Received packet
        """
        print(f"[RECEIVER] Received {packet}")
        self.stats['packets_received'] += 1

        # Check if packet is within receiving window
        if self.base <= packet.seq_num < self.base + self.window_size:
            # Send individual ACK
            self._send_individual_ack(packet.seq_num)

            if packet.seq_num == self.base:
                # Expected packet - deliver immediately
                self.received_data.append(packet.data)
                self.base += 1

                # Deliver any buffered packets that are now in order
                self._deliver_buffered_packets()

            elif packet.seq_num > self.base:
                # Out-of-order but within window - buffer it
                if packet.seq_num not in self.buffer:
                    self.buffer[packet.seq_num] = packet.data
                    self.stats['buffered'] += 1
                    print(f"[RECEIVER] Buffered PKT[{packet.seq_num}] "
                          f"(expecting {self.base})")
        else:
            # Outside window
            print(f"[RECEIVER] Packet {packet.seq_num} outside window "
                  f"[{self.base}, {self.base + self.window_size - 1}]")

    def _send_individual_ack(self, seq_num: int):
        """
        Send individual acknowledgment.

        Args:
            seq_num: Sequence number to acknowledge
        """
        ack = Packet(seq_num, is_ack=True, ack_num=seq_num)
        self.channel.send(ack, None)
        self.stats['acks_sent'] += 1
        print(f"[RECEIVER] Sent individual ACK[{seq_num}]")

    def _deliver_buffered_packets(self):
        """Deliver contiguous buffered packets."""
        while self.base in self.buffer:
            self.received_data.append(self.buffer[self.base])
            del self.buffer[self.base]
            self.stats['delivered_from_buffer'] += 1
            print(f"[RECEIVER] Delivered buffered PKT[{self.base}]")
            self.base += 1

    def get_received_data(self) -> List[str]:
        """Get all correctly received data."""
        return self.received_data

    def get_buffer_status(self) -> str:
        """Get current buffer status for display."""
        if not self.buffer:
            return "Buffer: empty"
        buffered_seqs = sorted(self.buffer.keys())
        return f"Buffer: {buffered_seqs}"
