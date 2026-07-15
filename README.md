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
┌───────────────────────────────────────────────┐
│ Python and Jupyter Host                       │
│                                               │
│ Experiment Definition                         │
│ Instruction Assembler                         │
│ Classifier Calibration                        │
│ Data Collection and Visualization             │
│ Performance Benchmarking                      │
└───────────────────────┬───────────────────────┘
                        │
                    USB-UART
                        │
                        ▼
┌───────────────────────────────────────────────┐
│ Basys 3 Artix-7 FPGA                          │
│                                               │
│ UART Receiver and Packet Validator            │
│                ↓                              │
│ Control Registers and Instruction Memory      │
│                ↓                              │
│ Deterministic Pulse Sequencer                 │
│                ↓                              │
│ DDS and Envelope Generator                    │
│                ↓                              │
│ Synthetic I/Q Readout Model                   │
│                ↓                              │
│ Fixed-Point State Classifier                  │
│                ↓                              │
│ Conditional Feedback Controller               │
│                ↓                              │
│ Results, Timestamps, and Diagnostics           │
└───────────────────────┬───────────────────────┘
                        │
                        ▼
              ILA / GPIO Timing Outputs
                        │
                        ▼
            Oscilloscope or Logic Analyzer
```

---

## Example Experiment Program

A representative instruction sequence may look like:

```text
SET_FREQ    CH0, 2_MHZ
SET_PHASE   CH0, 0_DEG
SET_GAIN    CH0, 0.75

PLAY        CH0, GAUSSIAN, 200_CYCLES
WAIT        500_CYCLES

ACQUIRE     256_SAMPLES
CLASSIFY    RESULT0
BRANCH_IF   RESULT0, STATE_1, RESET

END

RESET:
PLAY        CH0, CORRECTION, 200_CYCLES
END
```

The software assembler converts these instructions into the binary format expected by the FPGA instruction decoder.

---

## Hardware Platform

### FPGA Board

- Digilent Basys 3
- AMD/Xilinx Artix-7 XC7A35T FPGA
- 100 MHz onboard oscillator
- Block RAM for instructions and waveforms
- DSP slices for fixed-point arithmetic
- USB-UART communication
- Pmod GPIO for timing outputs
- Vivado Integrated Logic Analyzer support

### Initial Physical Outputs

Pmod pins will expose selected internal timing events:

- Pulse active
- Acquisition active
- Classification valid
- Classified state
- Branch taken
- Feedback active
- Program complete
- Fault detected

These outputs allow the digital control path to be measured using an oscilloscope or logic analyzer.

### Future Analog Extension

A later version may add:

- External DAC
- PWM reconstruction filter
- Basys 3 XADC acquisition
- External ADC Pmod
- Physical analog loopback
- Analog interface PCB
- Automated oscilloscope measurements

The initial release does not depend on these extensions.

---

## Hardware/Software Partitioning

### FPGA Responsibilities

The FPGA handles operations requiring deterministic timing or streaming execution:

- Instruction execution
- Pulse timing
- DDS waveform generation
- Envelope generation
- Synthetic measurement generation
- Fixed-point state classification
- Conditional branching
- Feedback initiation
- Timestamp generation
- Fault monitoring
- Performance counters

### Host Responsibilities

Python and Jupyter handle operations that benefit from flexibility and floating-point computation:

- Experiment definition
- Instruction assembly
- Device configuration
- Classifier fitting
- Calibration
- Statistical analysis
- Visualization
- Report generation
- Regression-test orchestration

The intended partition is:

```text
Host software:
Determine what experiment should run and analyze its results.

FPGA hardware:
Execute the time-critical experiment deterministically.
```

---

## Engineering Objectives

The project is designed to answer the following questions:

1. Can a custom FPGA sequencer execute pulse and measurement events with cycle-level repeatability?
2. How closely does the fixed-point waveform engine match a floating-point Python reference?
3. How does fixed-point precision affect numerical accuracy and FPGA resource use?
4. Can an FPGA classifier reliably separate noisy synthetic I/Q states?
5. How much latency is eliminated by performing classification and feedback entirely in hardware?
6. How does FPGA feedback timing variation compare with feedback routed through Python and USB-UART?
7. What diagnostic features are required to debug the integrated control pipeline?
8. How reliably does the design detect invalid commands and internal faults?
9. Which parts of the architecture can be reused on a future high-speed converter platform?

---

## Performance Evaluation

The completed system will be evaluated in several categories.

### Functional Correctness

- Instruction-decoder correctness
- Program-counter behavior
- Branch correctness
- DDS output correctness
- Envelope correctness
- Classifier correctness
- UART packet integrity
- Fault-response behavior

### Timing

- Sequencer timing resolution
- Pulse-duration accuracy
- Event-to-event repeatability
- Classification latency
- Conditional-feedback latency
- Host-feedback latency
- Peak-to-peak timing variation

### Numerical Accuracy

- DDS error
- Waveform root-mean-square error
- Phase-accumulator error
- Fixed-point quantization error
- I/Q classifier agreement with Python
- Overflow and saturation behavior

### FPGA Implementation

- LUT utilization
- Flip-flop utilization
- DSP utilization
- Block RAM utilization
- Worst setup slack
- Worst hold slack
- Maximum achieved clock frequency
- Estimated power

### Reliability

- UART checksum failures
- Invalid instruction detection
- Program-memory bounds checking
- Classifier overflow handling
- Watchdog behavior
- Long-duration execution errors
- Recovery after injected faults

---

## Primary Benchmark

The headline benchmark compares FPGA-only feedback with host-mediated feedback.

```text
FPGA-only path:

Measurement
    → Classification
    → Conditional branch
    → Corrective waveform
```

```text
Host-mediated path:

Measurement
    → USB-UART
    → Linux/Python decision
    → USB-UART
    → Corrective waveform
```

The benchmark will report:

```text
Mean latency
Minimum latency
Maximum latency
Standard deviation
Peak-to-peak timing variation
Feedback operations per second
```

The purpose is to quantify the timing and determinism gained by moving the critical feedback path into FPGA logic.

---

## Verification Strategy

The project follows a layered verification process:

```text
Floating-Point Python Reference
                ↓
Bit-Accurate Fixed-Point Python Model
                ↓
VHDL Module Testbenches
                ↓
Integrated VHDL Simulation
                ↓
Vivado Synthesis and Timing Analysis
                ↓
Basys 3 Hardware Execution
                ↓
Vivado ILA and External Timing Measurements
```

### Planned Test Categories

- Directed unit tests
- Boundary-condition tests
- Randomized instruction programs
- Invalid instruction tests
- Fixed-point overflow tests
- Reproducible PRNG tests
- FPGA-versus-Python comparison
- Feedback-latency tests
- Communication fault injection
- Long-duration stability tests

---

## Project Requirements

Example requirements include:

```text
QCF-SEQ-001
The sequencer shall execute PLAY and WAIT operations with
one-FPGA-clock timing resolution.

QCF-SEQ-002
The sequencer shall enter a defined idle state after executing END.

QCF-SEQ-003
The sequencer shall reject unsupported instruction opcodes.

QCF-DDS-001
The DDS shall support runtime-configurable frequency, phase,
and amplitude parameters.

QCF-DSP-001
The fixed-point waveform output shall agree with the bit-accurate
Python model within a documented error tolerance.

QCF-READ-001
The synthetic readout generator shall produce reproducible results
when initialized with the same random seed.

QCF-CLS-001
The FPGA classifier shall agree with the bit-accurate Python
classifier for all regression-test vectors.

QCF-FBK-001
The hardware feedback path shall begin a conditional response
within a documented number of FPGA cycles after classification.

QCF-COM-001
The UART interface shall reject packets with invalid checksums.

QCF-DIAG-001
The FPGA shall expose diagnostic information for invalid operations,
overflow conditions, and execution state.
```

Final measured results will be traced back to these requirements.

---

## Project Structure

```text
qctrl-fpga-basys3/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── docs/
│   ├── scope-and-limitations.md
│   ├── requirements.md
│   ├── architecture.md
│   ├── instruction-set.md
│   ├── register-map.md
│   ├── fixed-point-design.md
│   ├── uart-protocol.md
│   ├── verification-plan.md
│   ├── test-results.md
│   └── debugging-case-study.md
├── rtl/
│   ├── top/
│   ├── uart/
│   ├── control/
│   ├── sequencer/
│   ├── dds/
│   ├── waveform/
│   ├── readout/
│   ├── classifier/
│   ├── feedback/
│   └── common/
├── testbench/
│   ├── unit/
│   ├── integration/
│   └── vectors/
├── constraints/
│   └── basys3.xdc
├── vivado/
│   ├── scripts/
│   └── ila/
├── python/
│   ├── pyproject.toml
│   ├── src/
│   │   └── qctrl_fpga/
│   └── tests/
├── notebooks/
│   ├── waveform_validation.ipynb
│   ├── readout_calibration.ipynb
│   └── feedback_benchmark.ipynb
├── results/
│   ├── timing/
│   ├── utilization/
│   ├── waveforms/
│   ├── classification/
│   └── stability/
└── media/
    ├── architecture/
    ├── hardware/
    ├── scope-captures/
    └── demo/
```

---

## Development Roadmap

### Phase 1 — Communication and Sequencing

- [ ] Define instruction format
- [ ] Define register map
- [ ] Implement UART receiver and transmitter
- [ ] Implement packet validation
- [ ] Implement instruction memory
- [ ] Implement program counter
- [ ] Implement `PLAY`, `WAIT`, and `END`
- [ ] Verify deterministic GPIO timing

### Phase 2 — Waveform Generation

- [ ] Implement DDS phase accumulator
- [ ] Implement sine/cosine lookup
- [ ] Add frequency configuration
- [ ] Add phase configuration
- [ ] Add amplitude scaling
- [ ] Add rectangular envelope
- [ ] Add Gaussian-style envelope
- [ ] Compare FPGA samples with Python reference

### Phase 3 — Synthetic Readout

- [ ] Implement seeded PRNG
- [ ] Implement configurable I/Q centers
- [ ] Add adjustable noise
- [ ] Add gain and offset errors
- [ ] Stream raw I/Q data to Python
- [ ] Visualize calibration data in Jupyter

### Phase 4 — Classification

- [ ] Fit linear classifier in Python
- [ ] Define fixed-point coefficient formats
- [ ] Upload classifier coefficients
- [ ] Implement hardware classifier
- [ ] Compare FPGA and Python labels
- [ ] Generate confusion matrix

### Phase 5 — Conditional Feedback

- [ ] Implement `ACQUIRE`
- [ ] Implement `CLASSIFY`
- [ ] Implement `BRANCH_IF`
- [ ] Implement corrective pulse path
- [ ] Add hardware timestamps
- [ ] Measure FPGA feedback latency
- [ ] Implement host-mediated feedback
- [ ] Compare latency distributions

### Phase 6 — Verification and Documentation

- [ ] Add fault injection
- [ ] Complete regression suite
- [ ] Run long-duration stability test
- [ ] Capture Vivado utilization reports
- [ ] Capture timing reports
- [ ] Record ILA traces
- [ ] Record oscilloscope measurements
- [ ] Document one detailed debugging case
- [ ] Record project demonstration

---

## Current Limitations

This project is intentionally limited in scope.

It does not currently provide:

- Physical qubit control
- Cryogenic operation
- Microwave-frequency RF output
- High-speed RF ADC or DAC conversion
- JESD204 converter interfaces
- Production-quality quantum-hardware control
- Physical quantum-state measurement
- General quantum-circuit simulation
- Performance representative of commercial quantum-control systems

These limitations are accepted because the project’s purpose is to study the reusable digital-control architecture using accessible FPGA hardware.

---

## Future Extensions

Possible future work includes:

- External DAC output
- XADC or external ADC acquisition
- Physical analog loopback
- Two-channel synchronized waveform generation
- Digital upconversion and downconversion
- FIR or CIC filtering
- Automated oscilloscope control using SCPI
- Qiskit circuit-to-instruction compilation
- Custom analog interface PCB
- Source-synchronous converter interface
- PRBS link testing
- Asynchronous FIFO and multiple clock domains
- Soft-core processor integration
- FPGA-based repetition-code decoder
- Migration to Zynq, RFSoC, or a high-speed converter platform

---

## Technology Stack

```text
FPGA board:       Digilent Basys 3
FPGA device:      AMD/Xilinx Artix-7 XC7A35T
RTL language:     VHDL
FPGA tools:       Vivado
Host language:    Python
Analysis:         Jupyter, NumPy, SciPy, Matplotlib
Communication:    USB-UART
Verification:     VHDL testbenches and Python reference models
Hardware debug:   Vivado Integrated Logic Analyzer
Version control:  Git and GitHub
```

---

## Expected Final Results

The finished repository will include:

- Complete VHDL source
- Python host package
- Jupyter calibration notebooks
- Instruction-set specification
- Register-map specification
- UART protocol description
- Fixed-point design documentation
- Unit and integration tests
- Vivado utilization report
- Vivado timing report
- FPGA-versus-Python accuracy results
- FPGA-versus-host latency comparison
- I/Q calibration plots
- Confusion matrix
- ILA and oscilloscope traces
- Long-duration stability results
- Fault-injection results
- Debugging case study
- Short demonstration video

---

## Disclaimer

QCtrl-FPGA is an independent educational engineering project.

It is not affiliated with, endorsed by, or representative of IBM, IBM Quantum, AMD, Xilinx, Digilent, or any commercial quantum-control platform.

All quantum-control terminology in this repository refers to simplified classical control-system concepts implemented at reduced frequency and complexity for educational and portfolio purposes.

---

## License

This project is released under the MIT License. See LICENSE for details.

---

## Author

**Joseph Squillacioti**  
Master’s Student, Electrical and Computer Engineering  
Thomas J. Watson College of Engineering and Applied Science

Areas of interest:

- FPGA development
- Embedded systems
- Digital signal processing
- Hardware/software co-design
- Quantum-control electronics
- Real-time measurement and feedback

