"""
Network Protocol Simulator - Tutorial System
Author: Abdur Rehman
Date: February 2026

Interactive tutorial system to guide users through the simulator.
"""


class TutorialSystem:
    """Interactive tutorial lessons for learning about protocols."""
    
    LESSONS = [
        {
            "id": 1,
            "title": "Introduction to ARQ Protocols",
            "description": "Learn the basics of Automatic Repeat Request protocols",
            "content": """
Welcome to the Network Protocol Simulator!

This tutorial will teach you about three important data link layer protocols:

1. **Stop-and-Wait ARQ**: The simplest protocol
   - Sends one packet at a time
   - Waits for acknowledgment before sending next
   - Simple but inefficient

2. **Go-Back-N ARQ**: Sliding window protocol
   - Sends multiple packets without waiting
   - Uses cumulative acknowledgments
   - More efficient than Stop-and-Wait

3. **Selective Repeat ARQ**: Most efficient protocol
   - Individual acknowledgments for each packet
   - Buffers out-of-order packets
   - Retransmits only lost packets

Let's start by running a simple Stop-and-Wait simulation!
            """,
            "suggested_params": {
                "protocol": "Stop-and-Wait",
                "packets": 5,
                "loss_probability": 0.2,
                "timeout": 1.0
            }
        },
        
        {
            "id": 2,
            "title": "Understanding Stop-and-Wait",
            "description": "Deep dive into the Stop-and-Wait protocol",
            "content": """
**Stop-and-Wait Protocol**

How it works:
1. Sender transmits one packet
2. Sender waits for ACK (acknowledgment)
3. If ACK received → send next packet
4. If timeout → retransmit same packet

**Advantages:**
✓ Simple to implement
✓ Requires minimal buffering
✓ Easy to understand

**Disadvantages:**
✗ Very inefficient
✗ Low throughput
✗ Wastes bandwidth

Try running a simulation with different packet loss rates to see
how retransmissions affect efficiency!
            """,
            "suggested_params": {
                "protocol": "Stop-and-Wait",
                "packets": 10,
                "loss_probability": 0.3,
                "timeout": 1.0
            }
        },
        
        {
            "id": 3,
            "title": "Go-Back-N Protocol",
            "description": "Understanding sliding window and cumulative ACKs",
            "content": """
**Go-Back-N Protocol**

Key Concepts:
• **Sliding Window**: Allows multiple unacknowledged packets
• **Cumulative ACK**: ACK for packet N acknowledges all packets up to N
• **Window Size**: Maximum number of unacknowledged packets

How it works:
1. Sender can send up to N packets without waiting
2. Receiver sends cumulative ACKs
3. On timeout: retransmit ALL packets from base of window
4. Window slides forward when ACKs arrive

**Advantages:**
✓ Much more efficient than Stop-and-Wait
✓ Better bandwidth utilization
✓ Moderate complexity

**Disadvantages:**
✗ May retransmit packets unnecessarily
✗ Receiver must discard out-of-order packets

Try different window sizes to see the impact!
            """,
            "suggested_params": {
                "protocol": "Go-Back-N",
                "packets": 15,
                "loss_probability": 0.2,
                "window_size": 4,
                "timeout": 1.0
            }
        },
        
        {
            "id": 4,
            "title": "Selective Repeat Protocol",
            "description": "The most efficient ARQ protocol",
            "content": """
**Selective Repeat Protocol**

Key Features:
• **Individual ACKs**: Each packet is acknowledged separately
• **Buffering**: Receiver buffers out-of-order packets
• **Selective Retransmission**: Only retransmit lost packets

How it works:
1. Sender maintains window of unacknowledged packets
2. Each packet has individual timer
3. Receiver buffers out-of-order packets
4. Only timed-out packets are retransmitted

**Advantages:**
✓ Most efficient protocol
✓ Minimum retransmissions
✓ Best bandwidth utilization

**Disadvantages:**
✗ Most complex to implement
✗ Requires more buffering
✗ More overhead in tracking

This is the protocol used in modern TCP!
            """,
            "suggested_params": {
                "protocol": "Selective Repeat",
                "packets": 15,
                "loss_probability": 0.2,
                "window_size": 6,
                "timeout": 1.0
            }
        },
        
        {
            "id": 5,
            "title": "Comparing All Protocols",
            "description": "See the differences in action",
            "content": """
**Protocol Comparison**

Now let's compare all three protocols side-by-side!

**What to observe:**
1. **Packets Sent**: How many total transmissions?
2. **Retransmissions**: How many packets resent?
3. **Efficiency**: Ratio of useful vs. total transmissions

**Expected Results:**
• Stop-and-Wait: Most retransmissions, lowest efficiency
• Go-Back-N: Moderate retransmissions
• Selective Repeat: Fewest retransmissions, highest efficiency

**Key Insight:**
The efficiency difference becomes more pronounced as:
- Packet loss rate increases
- Network delay increases
- Window size increases

Run "Compare All" to see the graphs!
            """,
            "suggested_params": {
                "protocol": "Compare All",
                "packets": 20,
                "loss_probability": 0.2,
                "window_size": 5,
                "timeout": 1.0
            }
        }
    ]
    
    @staticmethod
    def get_lesson(lesson_id):
        """Get lesson by ID."""
        for lesson in TutorialSystem.LESSONS:
            if lesson['id'] == lesson_id:
                return lesson
        return None
    
    @staticmethod
    def get_all_lessons():
        """Get all lessons."""
        return TutorialSystem.LESSONS
    
    @staticmethod
    def get_total_lessons():
        """Get total number of lessons."""
        return len(TutorialSystem.LESSONS)
