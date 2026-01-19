import random
import time

class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0, is_manual=False):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority # For priority based, if needed. HRRN uses dynamic priority.
        self.is_manual = is_manual
        
        self.start_time = None
        self.completion_time = None
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_ratio = 0.0

    def update_metrics(self, current_time):
        """Updates waiting time and response ratio for HRRN."""
        if self.remaining_time > 0 and self.completion_time is None:
             self.waiting_time = current_time - self.arrival_time - (self.burst_time - self.remaining_time)
             # HRRN Formula: (W + S) / S
             if self.remaining_time > 0: # Avoid division by zero if something weird happens, though usually S is constant burst_time, but here we use initial burst time? 
                 # HRRN usually is (Waiting + Service) / Service. Service = Burst Time.
                 self.response_ratio = (self.waiting_time + self.burst_time) / self.burst_time
    
    def to_dict(self):
        return {
            "pid": self.pid,
            "arrival_time": self.arrival_time,
            "burst_time": self.burst_time,
            "remaining_time": self.remaining_time,
            "status": "Running" if self.remaining_time < self.burst_time and self.remaining_time > 0 else "Ready", # Simplified
            "priority": f"{self.priority:.2f}" if isinstance(self.priority, float) else self.priority,
            "response_ratio": f"{self.response_ratio:.2f}",
            "is_manual": self.is_manual
        }

class ProcessGenerator:
    def __init__(self):
        self.pid_counter = 1

    def generate_random_process(self, current_time):
        """Generates a random process."""
        burst_time = random.randint(2, 10)
        priority = random.randint(1, 10)
        p = Process(self.pid_counter, current_time, burst_time, priority)
        self.pid_counter += 1
        return p
