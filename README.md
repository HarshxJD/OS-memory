# OS Resource Simulator

This project demonstrates common operating-system resource management algorithms through a Bash launcher and Python simulations in the terminal.

## Requirements

- Ubuntu or WSL Ubuntu
- Python 3.9 or newer
- Bash
- No extra Python packages

## Run in the terminal

From the project folder in WSL Ubuntu:

```bash
chmod +x run.sh system_info.sh
./run.sh
```

Choose a module from the menu. The program uses the examples in `sample_inputs.json`; for modules with several algorithms, enter an algorithm name or press Enter to use the default. Type `0` to exit.

## Modules

- CPU scheduling: FCFS, SJF, SRTF, Round Robin and Priority
- Memory allocation: First Fit, Best Fit and Worst Fit
- Page replacement: FIFO, LRU and Optimal
- Deadlock safety: Banker's algorithm
- Disk scheduling: FCFS, SSTF, SCAN and C-SCAN

The Bash script `system_info.sh` reads basic Linux system information. Terminal runs are recorded in `activity.log`.

## Tests and sample output

Run the tests with:

```bash
python3 -m unittest tests.py -v
```

Regenerate the sample result traces with:

```bash
python3 generate_evidence.py
```
