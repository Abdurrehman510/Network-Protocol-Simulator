# Network Protocol Simulator - User Manual

## Table of Contents

1. [Introduction](#introduction)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [Getting Started](#getting-started)
5. [Using the GUI](#using-the-gui)
6. [Using the CLI](#using-the-cli)
7. [Understanding the Protocols](#understanding-the-protocols)
8. [Interpreting Results](#interpreting-results)
9. [Troubleshooting](#troubleshooting)
10. [Advanced Usage](#advanced-usage)

---

## 1. Introduction

The Network Protocol Simulator is an educational tool designed to demonstrate how reliable data transfer protocols work in computer networks. It simulates three fundamental ARQ (Automatic Repeat reQuest) protocols:

- **Stop-and-Wait**: The simplest protocol that sends one packet at a time
- **Go-Back-N**: A sliding window protocol with cumulative acknowledgments
- **Selective Repeat**: The most efficient protocol with individual acknowledgments

### Purpose

This simulator helps students and professionals:
- Understand how packets are transmitted reliably over unreliable networks
- Visualize the difference between various ARQ protocols
- Compare protocol efficiency under different network conditions
- Learn about timeouts, retransmissions, and acknowledgments

---

## 2. System Requirements

### Minimum Requirements

- **Operating System**: Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python Version**: Python 3.8 or higher
- **RAM**: 2 GB minimum
- **Disk Space**: 100 MB free space
- **Display**: 1024x768 minimum resolution

### Recommended Requirements

- **Python Version**: Python 3.9 or higher
- **RAM**: 4 GB or more
- **Display**: 1920x1080 or higher (for GUI)

### Required Python Packages

- matplotlib (version 3.5.0 or higher)
- numpy (version 1.21.0 or higher)
- tkinter (usually included with Python)

---

## 3. Installation

### Step 1: Install Python

If you don't have Python installed:

**Windows:**
1. Download Python from https://www.python.org/downloads/
2. Run the installer
3. **Important**: Check "Add Python to PATH" during installation
4. Click "Install Now"

**macOS:**
```bash
brew install python3
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-tk
```

### Step 2: Download the Project

Extract the project zip file to a folder of your choice.

### Step 3: Install Dependencies

Open a terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install matplotlib numpy
```

### Step 4: Verify Installation

```bash
cd tests
python test_protocols.py
```

If all tests pass, installation is successful!

---

## 4. Getting Started

### Quick Start (Using the Script)

**On Linux/macOS:**
```bash
./run.sh
```

**On Windows:**
```bash
python src/main_gui.py
```

### Manual Start

**GUI Mode:**
```bash
cd src
python main_gui.py
```

**CLI Mode:**
```bash
cd src
python main_cli.py -p all
```

---

## 5. Using the GUI

### Launch the GUI

```bash
cd src
python main_gui.py
```

### GUI Components

#### 5.1 Header Section
- Displays the application title and subtitle
- Shows which protocols are available

#### 5.2 Control Panel

**Protocol Selection:**
- Drop-down menu to choose which protocol to simulate
- Options: Stop-and-Wait, Go-Back-N, Selective Repeat, or Compare All

**Number of Packets:**
- Enter how many data packets to send (1-100 recommended)
- Default: 10 packets

**Loss Probability:**
- Enter the probability of packet loss (0.0 = no loss, 1.0 = all packets lost)
- Default: 0.2 (20% loss rate)
- Recommended range: 0.1 to 0.4 for meaningful results

**Window Size:**
- Applies to Go-Back-N and Selective Repeat only
- Determines how many packets can be sent before waiting for ACK
- Default: 4
- Recommended range: 3 to 8

**Timeout:**
- Time to wait before retransmitting (in seconds)
- Default: 1.0 second
- Adjust based on simulation speed preference

#### 5.3 Action Buttons

** Run Simulation:**
- Starts the simulation with current parameters
- Button becomes disabled during simulation
- Results appear in the output panel

**Clear Output:**
- Clears the simulation output text
- Use before running a new simulation

**Save Results:**
- Saves simulation statistics to a JSON file
- Files are saved in the `results/` folder
- Filename includes timestamp for easy organization

#### 5.4 Output Panel

Displays real-time simulation progress:
- Packet transmission events
- ACK reception events
- Timeout notifications
- Retransmission details
- Final statistics

#### 5.5 Comparison Panel

Appears when "Compare All" is selected:
- Bar charts comparing all three protocols
- Metrics displayed:
 - Total packets sent
 - Number of retransmissions
 - ACKs received
 - Efficiency percentage

### Typical Workflow

1. **Select Protocol**: Choose from dropdown or select "Compare All"
2. **Configure Parameters**: Set packet count, loss rate, window size, timeout
3. **Run Simulation**: Click " Run Simulation"
4. **Observe Output**: Watch real-time transmission logs
5. **Analyze Results**: Review statistics and comparison graphs
6. **Save Results**: Click "Save Results" to export data
7. **Try Different Settings**: Modify parameters and re-run

### Tips for GUI Usage

- Start with default parameters to understand basic behavior
- Use "Compare All" to see differences between protocols
- Increase packet loss to observe more retransmissions
- Larger window sizes improve efficiency for GBN and SR
- Save results for later analysis or report writing

---

## 6. Using the CLI

### Basic Command Structure

```bash
python main_cli.py [options]
```

### Available Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--protocol` | `-p` | Protocol to simulate (sw/gbn/sr/all) | all |
| `--num-packets` | `-n` | Number of packets to send | 10 |
| `--loss-probability` | `-l` | Packet loss rate (0.0-1.0) | 0.2 |
| `--window-size` | `-w` | Window size for GBN/SR | 4 |
| `--timeout` | `-t` | Timeout in seconds | 1.0 |

### Examples

**Run Stop-and-Wait with default settings:**
```bash
python main_cli.py -p sw
```

**Run Go-Back-N with 20 packets and 30% loss:**
```bash
python main_cli.py -p gbn -n 20 -l 0.3
```

**Compare all protocols with custom parameters:**
```bash
python main_cli.py -p all -n 15 -l 0.25 -w 5 -t 1.5
```

**Run Selective Repeat with low loss and large window:**
```bash
python main_cli.py -p sr -n 30 -l 0.1 -w 8
```

### Understanding CLI Output

The CLI displays:

1. **Banner**: Application title and information
2. **Parameters**: Configuration summary
3. **Simulation Progress**:
 - Packet transmission events
 - Window state (for GBN and SR)
 - ACK reception
 - Timeout and retransmission events
4. **Statistics**: Summary of transmission metrics
5. **Comparison Table** (if comparing all protocols)

### Tips for CLI Usage

- Use CLI for automation and scripting
- Redirect output to file: `python main_cli.py -p all > results.txt`
- CLI is faster than GUI for batch testing
- Perfect for performance benchmarking

---

## 7. Understanding the Protocols

### Stop-and-Wait Protocol

**How it works:**
1. Sender transmits one packet
2. Starts a timer
3. Waits for acknowledgment
4. If ACK received: send next packet
5. If timeout: retransmit the same packet

**Advantages:**
- Simple to implement
- Easy to understand
- Reliable

**Disadvantages:**
- Very inefficient
- Low throughput
- High latency
- Network underutilization

**Best Use Cases:**
- Very simple applications
- Low-bandwidth connections
- Educational purposes

### Go-Back-N Protocol

**How it works:**
1. Sender maintains a sliding window of packets
2. Sends multiple packets without waiting
3. Receiver sends cumulative ACKs
4. On timeout: retransmit entire window
5. Window slides when base packet is acknowledged

**Advantages:**
- Better throughput than Stop-and-Wait
- Simple receiver (no buffering)
- Good for moderate loss rates

**Disadvantages:**
- Retransmits entire window on error
- Wastes bandwidth on retransmissions
- Inefficient with high loss rates

**Best Use Cases:**
- Moderate reliability requirements
- Simple receiver implementation preferred
- Moderate packet loss environments

### Selective Repeat Protocol

**How it works:**
1. Sender maintains a sliding window
2. Sends multiple packets
3. Receiver sends individual ACKs
4. Receiver buffers out-of-order packets
5. Only lost packets are retransmitted

**Advantages:**
- Most efficient protocol
- Minimal retransmissions
- Best throughput
- Handles high loss well

**Disadvantages:**
- More complex implementation
- Requires receiver buffering
- More memory required

**Best Use Cases:**
- High-reliability applications
- High packet loss environments
- Maximum throughput needed

---

## 8. Interpreting Results

### Key Metrics

**Total Packets Sent:**
- Includes original transmissions + retransmissions
- Lower is better (means fewer retransmissions)

**Retransmissions:**
- Number of packets that had to be resent
- Direct indicator of protocol efficiency
- 0 retransmissions = perfect transmission

**ACKs Received:**
- Number of successful acknowledgments
- Should equal number of original packets

**Timeouts:**
- Number of times sender waited too long for ACK
- High timeouts indicate network problems or packet loss

**Efficiency:**
- Percentage of useful transmissions
- Formula: (1 - Retransmissions/Total Packets) 100%
- Higher is better
- 100% = no retransmissions

**Window Moves** (GBN and SR only):
- Number of times the sending window advanced
- More moves = better progress

### Comparing Protocols

**Expected Results (Typical Scenario):**

With 20 packets, 20% loss rate, window size 4:

| Metric | Stop-and-Wait | Go-Back-N | Selective Repeat |
|--------|---------------|-----------|------------------|
| Total Sent | ~30 | ~32 | ~24 |
| Retransmissions | ~10 | ~12 | ~4 |
| Efficiency | ~70% | ~65% | ~85% |

**Why Selective Repeat is Best:**
- Only retransmits lost packets
- Receiver buffers out-of-order packets
- Maintains high throughput even with loss

**Why Go-Back-N is Middle:**
- Retransmits entire window on error
- More overhead than SR
- Better than Stop-and-Wait due to pipelining

**Why Stop-and-Wait is Worst:**
- No pipelining
- One packet at a time
- Very slow

### Factors Affecting Performance

1. **Packet Loss Rate:**
 - Higher loss = more retransmissions
 - SR handles loss best

2. **Window Size:**
 - Larger window = better throughput (GBN, SR)
 - Too large = more retransmissions (GBN)

3. **Timeout Value:**
 - Too short = premature timeouts
 - Too long = slow recovery

4. **Number of Packets:**
 - More packets = more reliable statistics
 - Recommended: at least 10 packets

---

## 9. Troubleshooting

### Common Issues

**Problem: "Python not found" error**
- Solution: Install Python 3.8+ and add to PATH
- Verify: Run `python --version`

**Problem: "No module named 'matplotlib'" error**
- Solution: Install dependencies
- Run: `pip install matplotlib numpy`

**Problem: "tkinter not found" error (Linux)**
- Solution: Install tkinter package
- Run: `sudo apt-get install python3-tk`

**Problem: GUI window doesn't appear**
- Solution: Check if running in headless environment
- Use CLI instead: `python main_cli.py`

**Problem: Simulation hangs or is very slow**
- Solution: Reduce number of packets
- Increase timeout value
- Check system resources

**Problem: No comparison graph appears**
- Solution: Make sure matplotlib is installed
- Try updating: `pip install --upgrade matplotlib`

**Problem: "Permission denied" when saving results**
- Solution: Check write permissions on results folder
- Create folder manually: `mkdir results`

### Getting Help

1. Check README.md for quick solutions
2. Review code comments in source files
3. Run test suite to verify installation
4. Check Python and package versions

---

## 10. Advanced Usage

### Custom Network Conditions

Modify `network_channel.py` to simulate:
- Variable delay patterns
- Burst errors
- Correlated losses
- Different loss models

### Adding Custom Protocols

1. Create new protocol file in `src/`
2. Inherit from base sender class
3. Implement `send_data()` method
4. Add to GUI/CLI interfaces

### Batch Testing

Create a script to test multiple configurations:

```python
import subprocess

configs = [
 ("-n 10 -l 0.1", "low_loss"),
 ("-n 10 -l 0.3", "high_loss"),
 ("-n 20 -l 0.2", "more_packets"),
]

for params, name in configs:
 cmd = f"python main_cli.py -p all {params} > results_{name}.txt"
 subprocess.run(cmd, shell=True)
```

### Performance Benchmarking

Use CLI with timing:

```bash
time python main_cli.py -p all -n 100
```

### Data Analysis

Results are saved as JSON. Load and analyze:

```python
import json
import matplotlib.pyplot as plt

with open('results/simulation_results_TIMESTAMP.json') as f:
 data = json.load(f)

# Create custom analysis
protocols = list(data.keys())
retrans = [data[p]['retransmissions'] for p in protocols]
plt.bar(protocols, retrans)
plt.show()
```

### Integration

Use simulator in larger projects:

```python
from network_channel import NetworkChannel
from selective_repeat import SelectiveRepeatSender

# Create channel
channel = NetworkChannel(loss_probability=0.15)

# Create sender
sender = SelectiveRepeatSender(channel, window_size=5)

# Send data
data = ["packet1", "packet2", "packet3"]
sender.send_data(data)

# Get statistics
stats = sender.stats
print(f"Efficiency: {stats['efficiency']}")
```

---

## Appendix A: Keyboard Shortcuts (GUI)

- **Ctrl+C**: Copy selected text from output
- **Ctrl+Q**: Quit application (if implemented)
- **Alt+F4**: Close window

## Appendix B: File Locations

- **Source Code**: `src/`
- **Tests**: `tests/`
- **Documentation**: `docs/`
- **Results**: `results/`
- **Configuration**: `requirements.txt`

## Appendix C: Default Values

| Parameter | Default Value |
|-----------|---------------|
| Packets | 10 |
| Loss Probability | 0.2 (20%) |
| Window Size | 4 |
| Timeout | 1.0 second |
| Min Delay | 0.01 second |
| Max Delay | 0.05 second |

---

**Document Version**: 1.0 
**Last Updated**: February 2026 
**Author**: CSE Student 

For additional support, refer to README.md or source code documentation.
