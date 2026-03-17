"""
Network Protocol Simulator - Stop-and-Wait Protocol
Author: Abdur Rehman
Date: February 2026

This module implements the Stop-and-Wait ARQ protocol.
"""

import random
import time
from typing import List
from packet import Packet
from network_channel import NetworkChannel


class StopAndWaitSender:
    """
    Sender implementation for Stop-and-Wait protocol.

    The sender transmits one packet at a time and waits for
    acknowledgment before sending the next packet.
    """

    def __init__(self, channel: NetworkChannel, timeout: float = 1.0):
        """
        Initialize the sender.

        Args:
            channel: Network channel for transmission
            timeout: Timeout duration in seconds (default: 1.0)
        """
        self.channel = channel
        self.timeout = timeout
        self.packets_to_send: List[str] = []
        self.current_seq = 0
        self.stats = {
            'packets_sent': 0,
            'retransmissions': 0,
            'acks_received': 0,
            'timeouts': 0
        }

    def send_data(self, data_list: List[str]):
        """
        Send a list of data packets using Stop-and-Wait protocol.

        Args:
            data_list: List of data strings to send
        """
        self.packets_to_send = data_list
        self.current_seq = 0

        print("\n" + "="*60)
        print("STOP-AND-WAIT PROTOCOL - TRANSMISSION START")
        print("="*60)

        for i, data in enumerate(data_list):
            print(f"\n[SENDER] Processing packet {i+1}/{len(data_list)}")
            self._send_packet_with_retry(data, i)

        print("\n" + "="*60)
        print("STOP-AND-WAIT PROTOCOL - TRANSMISSION COMPLETE")
        print("="*60)
        self._print_statistics()

    def _send_packet_with_retry(self, data: str, seq_num: int):
        """
        Send a packet and retry until ACK is received.

        Args:
            data: Data to send
            seq_num: Sequence number of the packet
        """
        ack_received = False
        attempt = 0

        while not ack_received:
            attempt += 1
            packet = Packet(seq_num, data)

            print(f"  Sending PKT[{seq_num}] (Attempt {attempt})")
            self.stats['packets_sent'] += 1
            if attempt > 1:
                self.stats['retransmissions'] += 1

            # Send packet
            send_time = time.time()
            self.channel.send(packet, None)

            # Wait for ACK with timeout
            ack_received = self._wait_for_ack(seq_num, send_time)

            if ack_received:
                print(f"  ACK[{seq_num}] received")
                self.stats['acks_received'] += 1
                ack_packet = Packet(seq_num, is_ack=True, ack_num=seq_num)
                self.channel.emit_event("send", ack_packet)
                self.channel.emit_event("deliver", ack_packet, delivered=True)
            else:
                print(f"  Timeout! Retransmitting...")
                self.stats['timeouts'] += 1

    def _wait_for_ack(self, expected_seq: int, send_time: float) -> bool:
        """
        Wait for acknowledgment with timeout.

        Args:
            expected_seq: Expected sequence number
            send_time: Time when packet was sent

        Returns:
            bool: True if ACK received within timeout, False otherwise
        """
        # Simulate ACK reception (in real implementation, this would listen for ACK)
        # For simulation, we determine if ACK was "received" based on channel reliability
        time.sleep(0.1)  # Simulate processing time

        # Random ACK loss simulation (complementary to packet loss)
        ack_lost = random.random() < self.channel.loss_probability

        elapsed = time.time() - send_time

        if not ack_lost and elapsed < self.timeout:
            return True
        return False

    def _print_statistics(self):
        """Print transmission statistics."""
        print(f"\nStatistics:")
        print(f"  Total packets sent: {self.stats['packets_sent']}")
        print(f"  Retransmissions: {self.stats['retransmissions']}")
        print(f"  ACKs received: {self.stats['acks_received']}")
        print(f"  Timeouts: {self.stats['timeouts']}")

        if self.stats['packets_sent'] > 0:
            efficiency = (self.stats['acks_received'] /
                          self.stats['packets_sent'] * 100)
            print(f"  Efficiency: {efficiency:.2f}%")


class StopAndWaitReceiver:
    """
    Receiver implementation for Stop-and-Wait protocol.

    The receiver accepts packets in order and sends acknowledgments.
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
            'duplicates_received': 0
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
            # Correct packet received
            self.received_data.append(packet.data)
            self._send_ack(packet.seq_num)
            self.expected_seq += 1
        else:
            # Duplicate or out-of-order packet
            self.stats['duplicates_received'] += 1
            print(f"[RECEIVER] Duplicate packet, expected {self.expected_seq}")
            # Send ACK for last correctly received packet
            self._send_ack(self.expected_seq - 1)

    def _send_ack(self, seq_num: int):
        """
        Send acknowledgment.

        Args:
            seq_num: Sequence number to acknowledge
        """
        ack = Packet(seq_num, is_ack=True, ack_num=seq_num)
        self.channel.send(ack, None)
        self.stats['acks_sent'] += 1
        print(f"[RECEIVER] Sent ACK[{seq_num}]")

    def get_received_data(self) -> List[str]:
        """Get all correctly received data."""
        return self.received_data
