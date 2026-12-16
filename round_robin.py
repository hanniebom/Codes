from collections import deque
import pandas as pd                
import matplotlib.pyplot as plt

# INPUT: Default test data or validated custom user input
def fetch_user_input():
    """Fetches user input by giving the user 3 choices to input the data,
     Choice 1: using the code's stored data,
     Choice 2: inputting data manually one by one by hand
     choice 3: loading the data from a text file"""
    while True:
        choice = input("Press 1 for default data, 2 for custom input, or 3 to load from a file (or to quit press Ctrl + C/Z/D):")
        if choice == "1":
            processes = [
                ["P1", 0, 7],
                ["P2", 2, 4],
                ["P3", 2, 5],
                ["P4", 3, 10],
                ["P5", 20, 3]
            ]
            time_quantum = 2
            return processes, time_quantum, len(processes)

        elif choice == "2":
            return input_by_hand()

        elif choice == "3":
            return load_from_file()
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

def get_number(question, minimum):
    """Helper function to validate whole number inputs"""
    while True:
        try:
            num = int(input(question))
            if num >= minimum:
                return num
            print(f"Please enter a number of at least {minimum}.")
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def input_by_hand():
    """Lets the user enter time quantum and processes by hand"""
    num_of_procs = get_number("Enter the number of processes: ", 1)
    processes = []

    for proc_count in range(1, num_of_procs + 1):
        print(f"\nEnter data for Process {proc_count}:")
        arrival_time = get_number("Arrival Time: ", 0)
        burst_time = get_number("Burst Time: ", 1)
        processes.append([f"P{proc_count}", arrival_time, burst_time])

    time_quantum = get_number("\nEnter the Time Quantum: ", 1)

    return processes, time_quantum, num_of_procs


def load_from_file():
    """Loads data from a file"""
    while True:
        path = input("Enter the file path: ").strip().strip('"')
        try:
            with open(path) as file:
                # Drop comments and blank lines
                lines = [line.split("#")[0].strip() for line in file]
                lines = [line for line in lines if line]

            if not lines:
                raise ValueError("The file is empty.")

            time_quantum = int(lines[0])
            if time_quantum < 1:
                raise ValueError("Time quantum must be at least 1.")

            processes = []
            for line in lines[1:]:
                parts = line.split()
                if len(parts) == 2:
                    name = f"P{len(processes) + 1}"
                    arrival_time, burst_time = parts
                elif len(parts) == 3:
                    name, arrival_time, burst_time = parts
                else:
                    raise ValueError(f"'{line}' should have 2 or 3 values.")

                arrival_time, burst_time = int(arrival_time), int(burst_time)
                if arrival_time < 0 or burst_time < 1:
                    raise ValueError(f"'{line}' needs arrival >= 0 and burst >= 1.")
                if any(proc[0] == name for proc in processes):
                    raise ValueError(f"Duplicate process name '{name}'")

                processes.append([name, arrival_time, burst_time])

            if not processes:
                raise ValueError("No processes found after the time quantum.")

            return processes, time_quantum, len(processes)

        except FileNotFoundError:
            print("File not found. Please check the path and try again.")
        except ValueError as error:
            print(f"Invalid file: {error}. Please fix it and try again.")



#Algorithm: Scheduling logic and calculations
def round_robin_alg(processes, time_quantum, num_of_procs):
    """The CPU scheduling algorithm for the Round robin, in addition to calculations"""

    arrival_order = sorted(range(num_of_procs), key= lambda i: processes[i][1])
    next_to_arrive = 0
    ready_procs_queue = deque()
    num_of_completed_procs = 0

    # Store each process's remaining burst time
    remaining_time = [proc[2] for proc in processes]

    # Store completion times
    completion_time = [0] * num_of_procs
    current_time = 0

    timeline = []
    
    while num_of_completed_procs < num_of_procs:

        while next_to_arrive < num_of_procs and processes[arrival_order[next_to_arrive]][1]<= current_time:
            ready_procs_queue.append(arrival_order[next_to_arrive])
            next_to_arrive += 1

        #if the CPU is idle, skip the clock to the next process to arrive
        if not ready_procs_queue:
            current_time = processes[arrival_order[next_to_arrive]][1]
            continue

        #Take the process at the front of the queue
        next_proc_to_run = ready_procs_queue.popleft()

        #run it for one quantum time, or less if it finishes sooner
        run_time = min(time_quantum, remaining_time[next_proc_to_run])
        start_time = current_time
        current_time += run_time
        remaining_time[next_proc_to_run] -= run_time
        timeline.append([processes[next_proc_to_run][0], start_time, current_time])

        # Processes that arrived while next_proc_to_run was running go in before next_proc_to_run is re-queued into ready_procs_queue
        while next_to_arrive < num_of_procs and processes[arrival_order[next_to_arrive]][1] <= current_time:
            ready_procs_queue.append(arrival_order[next_to_arrive])
            next_to_arrive += 1

        #if not finished, put the proceess back of the queue
        if remaining_time[next_proc_to_run] > 0:
            ready_procs_queue.append(next_proc_to_run)
        else:
            completion_time[next_proc_to_run] = current_time
            num_of_completed_procs += 1

    #Calculations: Waiting time and turnaround time
    results = []
    total_waiting_time = 0
    total_turnaround_time = 0

    for proc_num in range(num_of_procs):
        name = processes[proc_num][0]
        arrival_time = processes[proc_num][1]
        burst = processes[proc_num][2]

        turnaround_time = completion_time[proc_num] - arrival_time
        waiting_time = turnaround_time - burst

        total_waiting_time += waiting_time
        total_turnaround_time += turnaround_time
        results.append([name, arrival_time, burst, completion_time[proc_num], turnaround_time, waiting_time])

    #Averages: Average waiting time, average turnaround time
    avg_waiting_time = total_waiting_time / num_of_procs
    avg_turnaround_time = total_turnaround_time / num_of_procs
    return results, avg_waiting_time, avg_turnaround_time, timeline


#Output: Print formatted results table
def print_results_table(results, avg_waiting_time, avg_turnaround_time):
    """Prints the calculations and processes in a presentable way"""
    print("RR".center(84))
    print("*" * 84)
    print(f"{'Process':<12} {'Arrival':<12} {'Burst':<12} {'Completion':<12} {'Turnaround':<12} {'Waiting':<12}")
    print("*" * 84)

    for ProcessName, arrival_time, burst, completion_time, turnaround_time, waiting_time in results:
        print(f"{ProcessName:<12} {arrival_time:<12} {burst:<12} {completion_time:<12} {turnaround_time:<12} {waiting_time:<12}")

    print("*" * 84)
    print(f"Average waiting time: {avg_waiting_time:.2f}")
    print(f"Average turnaround time: {avg_turnaround_time:.2f}")
    print("*" * 84, "\n")


def visual_gantt_chart(timeline, processes):
    """Prints out a gantt chart to see the process visually"""
    df = pd.DataFrame(timeline, columns=["Process", "Start", "End"])
    df["Duration"] = df["End"] - df["Start"]

    names = [proc[0] for proc in processes]
    row_of = {name: i for i, name in enumerate(names)}
    colors = plt.get_cmap("tab10")

    fig, ax = plt.subplots(figsize=(10, 1.2 + 0.6 * len(names)))
    ax.barh(
        y=df["Process"].map(row_of),
        width=df["Duration"],
        left=df["Start"],
        color=[colors(row_of[name] % 10) for name in df["Process"]],
        edgecolor="black",
    )

    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()                     
    ax.set_xticks(range(0, int(df["End"].max()) + 1))
    ax.set_xlabel("Time")
    ax.set_title("Round Robin Gantt Chart")
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    fig.tight_layout()
    plt.show()

try:
    processes, time_quantum, num_of_procs = fetch_user_input()
    results, avg_waiting_time, avg_turnaround_time, timeline = round_robin_alg(processes, time_quantum, num_of_procs)
    print_results_table(results, avg_waiting_time, avg_turnaround_time)
    visual_gantt_chart(timeline, processes)
except (KeyboardInterrupt, EOFError):
    print("\nQuitting program early...")