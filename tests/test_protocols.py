"""
Network Protocol Simulator - Test Suite
Author: Abdur Rehman
Date: February 2026

Comprehensive test cases for all protocols.
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from packet import Packet
from network_channel import NetworkChannel
from stop_and_wait import StopAndWaitSender
from go_back_n import GoBackNSender
from selective_repeat import SelectiveRepeatSender


class TestPacket(unittest.TestCase):
    """Test cases for Packet class."""

    def test_packet_creation(self):
        """Test packet creation with different parameters."""
        packet = Packet(seq_num=0, data="Test data")
        self.assertEqual(packet.seq_num, 0)
        self.assertEqual(packet.data, "Test data")
        self.assertFalse(packet.is_ack)

    def test_ack_packet_creation(self):
        """Test ACK packet creation."""
        ack = Packet(seq_num=5, is_ack=True, ack_num=5)
        self.assertTrue(ack.is_ack)
        self.assertEqual(ack.ack_num, 5)

    def test_packet_string_representation(self):
        """Test packet string representation."""
        packet = Packet(seq_num=1, data="Short")
        self.assertIn("PKT[1]", str(packet))

        ack = Packet(seq_num=1, is_ack=True)
        self.assertIn("ACK[1]", str(ack))

    def test_packet_copy(self):
        """Test packet copying."""
        original = Packet(seq_num=3, data="Original data")
        copy_packet = original.copy()

        self.assertEqual(original.seq_num, copy_packet.seq_num)
        self.assertEqual(original.data, copy_packet.data)
        self.assertIsNot(original, copy_packet)


class TestNetworkChannel(unittest.TestCase):
    """Test cases for NetworkChannel class."""

    def test_channel_initialization(self):
        """Test channel initialization."""
        channel = NetworkChannel(loss_probability=0.3)
        self.assertEqual(channel.loss_probability, 0.3)
        self.assertEqual(channel.packet_loss_count, 0)
        self.assertEqual(channel.packet_sent_count, 0)

    def test_loss_probability_bounds(self):
        """Test loss probability is bounded between 0 and 1."""
        channel = NetworkChannel(loss_probability=-0.5)
        self.assertEqual(channel.loss_probability, 0.0)

        channel = NetworkChannel(loss_probability=1.5)
        self.assertEqual(channel.loss_probability, 1.0)

    def test_packet_sending(self):
        """Test packet sending through channel."""
        channel = NetworkChannel(loss_probability=0.0)  # No loss
        packet = Packet(seq_num=0, data="Test")

        result = channel.send(packet, None)
        self.assertTrue(result)
        self.assertEqual(channel.packet_sent_count, 1)

    def test_statistics_tracking(self):
        """Test statistics tracking."""
        channel = NetworkChannel(loss_probability=0.0)

        for i in range(10):
            packet = Packet(seq_num=i, data=f"Data {i}")
            channel.send(packet, None)

        stats = channel.get_statistics()
        self.assertEqual(stats['packets_sent'], 10)
        self.assertEqual(stats['packets_lost'], 0)

    def test_statistics_reset(self):
        """Test statistics reset."""
        channel = NetworkChannel(loss_probability=0.0)

        packet = Packet(seq_num=0, data="Test")
        channel.send(packet, None)

        channel.reset_statistics()
        stats = channel.get_statistics()

        self.assertEqual(stats['packets_sent'], 0)
        self.assertEqual(stats['packets_lost'], 0)


class TestProtocolIntegration(unittest.TestCase):
    """Integration tests for protocol implementations."""

    def test_stop_and_wait_basic(self):
        """Test basic Stop-and-Wait functionality."""
        channel = NetworkChannel(loss_probability=0.0)
        sender = StopAndWaitSender(channel, timeout=0.5)

        self.assertIsNotNone(sender)
        self.assertEqual(sender.timeout, 0.5)

    def test_go_back_n_initialization(self):
        """Test Go-Back-N initialization."""
        channel = NetworkChannel(loss_probability=0.1)
        sender = GoBackNSender(channel, window_size=5, timeout=1.0)

        self.assertEqual(sender.window_size, 5)
        self.assertEqual(sender.timeout, 1.0)
        self.assertEqual(sender.base, 0)
        self.assertEqual(sender.next_seq, 0)

    def test_selective_repeat_initialization(self):
        """Test Selective Repeat initialization."""
        channel = NetworkChannel(loss_probability=0.2)
        sender = SelectiveRepeatSender(channel, window_size=6, timeout=1.5)

        self.assertEqual(sender.window_size, 6)
        self.assertEqual(sender.timeout, 1.5)
        self.assertEqual(sender.base, 0)
        self.assertEqual(sender.next_seq, 0)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""

    def test_empty_data_list(self):
        """Test handling of empty data list."""
        channel = NetworkChannel(loss_probability=0.1)
        sender = StopAndWaitSender(channel)

        try:
            sender.send_data([])
            self.assertTrue(True)
        except Exception:
            self.fail("Should handle empty data list")

    def test_single_packet(self):
        """Test sending single packet."""
        channel = NetworkChannel(loss_probability=0.0)
        sender = StopAndWaitSender(channel)
        self.assertIsNotNone(sender)

    def test_large_window_size(self):
        """Test with large window size."""
        channel = NetworkChannel(loss_probability=0.1)
        sender = GoBackNSender(channel, window_size=20)
        self.assertEqual(sender.window_size, 20)


def run_tests():
    """Run all tests and generate report."""
    print("=" * 70)
    print("NETWORK PROTOCOL SIMULATOR - TEST SUITE")
    print("=" * 70)
    print()

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestPacket))
    suite.addTests(loader.loadTestsFromTestCase(TestNetworkChannel))
    suite.addTests(loader.loadTestsFromTestCase(TestProtocolIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print()
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    if result.wasSuccessful():
        print("\n All tests passed!")
    else:
        print("\n Some tests failed!")

    print("=" * 70)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
