"""Small interactive terminal menu for the OS resource simulations."""

import json
import logging
import subprocess
from pathlib import Path
from pprint import pprint

from engine import bankers, disk, memory, paging, scheduling

BASE = Path(__file__).resolve().parent
logging.basicConfig(
    filename=str(BASE / "activity.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

MODULES = {
    "1": ("CPU scheduling", "scheduling", scheduling, ["FCFS", "SJF", "SRTF", "RR", "PRIORITY"]),
    "2": ("Memory allocation", "memory", memory, ["FIRST", "BEST", "WORST"]),
    "3": ("Page replacement", "paging", paging, ["FIFO", "LRU", "OPTIMAL"]),
    "4": ("Deadlock safety (Banker's algorithm)", "bankers", bankers, []),
    "5": ("Disk scheduling", "disk", disk, ["FCFS", "SSTF", "SCAN", "CSCAN"]),
}


def show_system_info():
    script = BASE / "system_info.sh"
    try:
        result = subprocess.run(
            ["bash", str(script)], capture_output=True, text=True, timeout=5, check=True
        )
        info = json.loads(result.stdout)
        print("System information")
        for key, value in info.items():
            print(f"  {key.replace('_', ' ')}: {value}")
        print()
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        print(f"System information is unavailable: {exc}\n")


def choose_algorithm(algorithms, default):
    if not algorithms:
        return None
    print("Algorithms: " + ", ".join(algorithms))
    answer = input(f"Choose an algorithm [{default}]: ").strip().upper()
    algorithm = answer or default
    if algorithm not in algorithms:
        raise ValueError("That algorithm is not in the list.")
    return algorithm


def run_module(name, key, function, algorithms, inputs):
    args = dict(inputs[key])
    default = args.get("algorithm", "")
    if algorithms:
        args["algorithm"] = choose_algorithm(algorithms, default)
    result = function(**args)
    logging.info("TERMINAL RUN module=%s algorithm=%s", key, args.get("algorithm", "Safety Check"))
    print(f"\n{name} results")
    pprint(result, sort_dicts=False, width=100)
    print()


def main():
    inputs = json.loads((BASE / "sample_inputs.json").read_text(encoding="utf-8"))
    show_system_info()
    while True:
        print("OS Resource Simulator")
        for number, (name, _, _, _) in MODULES.items():
            print(f"{number}. {name}")
        print("0. Exit")
        choice = input("Select a module: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        module = MODULES.get(choice)
        if module is None:
            print("Please choose a number from 0 to 5.\n")
            continue
        try:
            run_module(*module, inputs)
        except (ValueError, TypeError, KeyError) as exc:
            print(f"Could not run the simulation: {exc}\n")


if __name__ == "__main__":
    main()
