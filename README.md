# QCtrl-FPGA: Deterministic Quantum Control and Feedback on Artix-7

A Basys 3 FPGA prototype for deterministic pulse sequencing, DDS waveform generation, synthetic I/Q readout, fixed-point classification, and real-time conditional feedback.

> **Project status:** In development  
> **Target platform:** Digilent Basys 3 with AMD/Xilinx Artix-7 FPGA  
> **Development environment:** VHDL, Vivado, Python, and Jupyter

---

## Overview

**QCtrl-FPGA** is a scaled-frequency quantum-control systems prototype implemented on the Digilent Basys 3 Artix-7 FPGA.

The project investigates how FPGA logic can provide:

- Deterministic waveform scheduling
- Parameterized digital waveform generation
- Streaming fixed-point signal processing
- Synthetic I/Q readout emulation
- Hardware-based state classification
- Low-latency conditional feedback
- Hardware/software co-design
- Automated calibration and performance characterization

The platform uses a custom instruction set to execute pulse and measurement sequences directly in FPGA hardware. Python and Jupyter tools provide experiment configuration, instruction compilation, device communication, calibration, data collection, visualization, and performance benchmarking.

> **Scope statement:** This project emulates selected elements of the classical control and measurement infrastructure surrounding a quantum processor. It does not control, contain, or simulate a physical qubit, and it does not generate microwave-frequency quantum-control signals.

---

## Project Motivation

Quantum-control systems coordinate precisely timed control pulses, measurement windows, signal-processing operations, and measurement-dependent responses.

General-purpose software is valuable for experiment definition, calibration, visualization, and data analysis. However, host operating systems and serial communication interfaces introduce variable latency that makes them unsuitable for the most timing-sensitive portions of a control loop.

This project explores the following engineering question:

> **How can FPGA logic provide more deterministic timing, streaming signal processing, and lower-latency measurement feedback than host-controlled software in a simplified quantum-control workflow?**

The Basys 3 serves as an accessible platform for studying the underlying digital architecture at a reduced frequency and complexity.

---

## Key Features

### Custom Pulse-Sequencing ISA

A compact domain-specific instruction set controls waveform generation, timing, acquisition, classification, and feedback.

Planned instructions include:

```text
SET_FREQ       Configure waveform frequency
SET_PHASE      Configure waveform phase
SET_GAIN       Configure waveform amplitude
PLAY           Generate a pulse for a specified duration
WAIT           Insert a deterministic delay
ACQUIRE        Start a synthetic measurement window
CLASSIFY       Evaluate the current I/Q measurement
BRANCH_IF      Execute a conditional branch
TRIGGER        Generate an external timing event
END            Terminate program execution
```

The sequencer includes:

- Program counter
- Instruction memory
- Instruction decoder
- Timing counter
- Conditional branching
- Hardware status registers
- Illegal-instruction detection
- Execution timestamps
- Diagnostic and performance counters

---

### Direct Digital Synthesis

The waveform engine uses direct digital synthesis to generate parameterized digital signals.

Features include:

- Programmable frequency
- Programmable phase
- Programmable amplitude
- Phase-continuous operation
- Configurable phase reset
- Fixed-point arithmetic
- Sine and cosine lookup
- Pulse-envelope modulation

Initial envelope types:

- Constant
- Rectangular
- Gaussian-style
- Arbitrary waveform stored in block RAM

---

### Synthetic I/Q Readout

The FPGA generates configurable synthetic in-phase and quadrature measurements representing two possible readout states.

The readout model supports:

- State-zero and state-one I/Q centers
- Seeded pseudo-random noise
- Configurable gain
- Configurable DC offset
- I/Q rotation
- Adjustable cluster separation
- Adjustable noise level
- Repeatable experiments using fixed seeds
- Controlled temporal drift

This model provides a repeatable input for developing and evaluating the FPGA classifier and calibration software.

---

### Fixed-Point State Classification

The FPGA uses a configurable linear decision boundary to classify each synthetic I/Q measurement.

The decision function is:

\[
d = aI + bQ - T
\]

The classified state is:

\[
\text{state} =
\begin{cases}
0, & d < 0 \\
1, & d \geq 0
\end{cases}
\]

The coefficients \(a\), \(b\), and threshold \(T\) are calculated in Python, quantized into the selected fixed-point representation, and uploaded to FPGA control registers.

The classifier will be evaluated using:

- Classification accuracy
- False-zero rate
- False-one rate
- Confusion matrix
- FPGA-versus-Python agreement
- Accuracy versus noise level
- Accuracy before and after calibration
- Classification latency

---

### Real-Time Conditional Feedback

The FPGA can respond to a measurement without waiting for the Linux host.

A representative feedback sequence is:

```text
PLAY
  ↓
WAIT
  ↓
ACQUIRE
  ↓
CLASSIFY
  ↓
BRANCH_IF state = 1
  ↓
PLAY corrective pulse
```

Two feedback implementations will be compared:

#### FPGA Feedback

```text
Measurement
    ↓
FPGA classifier
    ↓
Hardware branch
    ↓
Corrective pulse
```

#### Host-Mediated Feedback

```text
Measurement
    ↓
USB-UART
    ↓
Python decision
    ↓
USB-UART
    ↓
Corrective pulse
```

The comparison will measure:

- Average latency
- Minimum and maximum latency
- Worst-case latency
- Standard deviation
- Peak-to-peak timing variation
- Maximum feedback operations per second

---

### Python and Jupyter Tooling

The host software provides:

- USB-UART communication
- Register access
- Instruction assembly
- Program upload
- Experiment execution
- Waveform configuration
- Synthetic readout configuration
- Classifier calibration
- Result collection
- I/Q visualization
- Confusion-matrix generation
- Timing analysis
- FPGA-versus-host benchmarking
- Automated result reporting

The software is organized as a reusable Python package rather than a single notebook.

---

## System Architecture

```text
