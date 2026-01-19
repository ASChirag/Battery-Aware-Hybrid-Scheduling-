from .monitor import SystemMonitor
from .process_model import ProcessGenerator
from .algorithms import SchedulingAlgorithms
import time

class SchedulerManager:
    def __init__(self):
        self.monitor = SystemMonitor()
        self.process_gen = ProcessGenerator()
        
        self.ready_queue = []
        self.running_process = None
        self.completed_processes = []
        self.event_log = [] # List of strings
        
        self.current_time = 0
        self.time_quantum = 4 # Default initial quantum for RR
        self.current_quantum_usage = 0
        
        self.mode = "Mode 1"
        self.algorithm_name = "HRRN"
        
        # Simulation controls
        self.paused = False
        self.manual_mode = False
        self.manual_battery_level = None # Override value
        
        # Metrics
        self.metrics = {
            "total_turnaround_time": 0,
            "total_waiting_time": 0,
            "context_switches": 0,
            "processes_completed": 0,
            "cpu_time": 0
        }
        
    def log(self, message):
        """Adds a message to the event log with timestamp."""
        timestamp = time.strftime("%H:%M:%S")
        self.event_log.append(f"[{timestamp}] T={self.current_time}: {message}")
        if len(self.event_log) > 50: # Keep last 50
            self.event_log.pop(0)

    def inject_process(self, process):
        """Injects a process directly (for Dual Mode)."""
        self.ready_queue.append(process)
        self.log(f"Process {process.pid} arrived (Burst: {process.burst_time}, Prio: {process.priority})")

    def inject_manual_process(self, burst_time, priority):
        p = self.process_gen.generate_random_process(time.time()) # Use to get ID
        # Override with manual values
        p.burst_time = burst_time
        p.remaining_time = burst_time
        p.priority = priority
        p.is_manual = True
        self.inject_process(p)

    def update_system_state(self):
        """Updates battery stats and decides mode."""
        self.monitor.update()
        stats = self.monitor.get_status()
        
        battery = stats["battery_percent"]
        if self.manual_mode and self.manual_battery_level is not None:
            battery = self.manual_battery_level
            
            
        # Decision Logic
        new_mode = self.mode
        new_algo = self.algorithm_name
        
        if battery >= 60:
            new_mode = "Mode 1"
            new_algo = "HRRN"
        elif 20 <= battery < 60:
            new_mode = "Mode 2"
            new_algo = "Adaptive RR"
        else:
            new_mode = "Mode 3"
            new_algo = "SJF"
            
        if new_mode != self.mode:
            self.log(f"Switched to {new_mode} ({new_algo}) - Battery: {battery}%")
            self.mode = new_mode
            self.algorithm_name = new_algo
            
        return stats

    def calculate_adaptive_quantum(self):
        """
        Calculates a dynamic time quantum based on ready queue.
        Simple heuristic: Average burst time / 2, or median.
        Let's use mean burst time of queue.
        """
        if not self.ready_queue:
            return 4
        
        total_burst = sum(p.burst_time for p in self.ready_queue)
        count = len(self.ready_queue)
        avg = total_burst / count
        # Keep it within reasonable bounds
        return max(2, min(int(avg), 10))

    def tick(self, generate_processes=True):
        if self.paused:
            return

        self.current_time += 1
        
        # 1. Update Mode
        stats = self.update_system_state()
        
        # 2. Generate new processes (randomly)
        # Higher chance if queue is empty
        if generate_processes:
            import random
            chance = 10 if self.ready_queue else 40
            if random.randint(1, 100) <= chance: # 10% or 40% chance per tick
                new_proc = self.process_gen.generate_random_process(self.current_time)
                self.ready_queue.append(new_proc)
                return new_proc # Return generated process to be used by DualManager
            
        # 3. Scheduling Decision
        # Just run the methods, they handle the logic
        if self.algorithm_name == "HRRN":
            self.run_hrrn()
        elif self.algorithm_name == "Adaptive RR":
            self.run_adaptive_rr()
        else: # SJF
            self.run_sjf()
            
        return None

            
    def run_hrrn(self):
        """Non-preemptive HRRN"""
        # If no process running, pick one
        if not self.running_process:
            new_proc = SchedulingAlgorithms.hrrn(self.ready_queue, self.current_time)
            if new_proc:
                self.switch_process(new_proc)
        
        self.execute_current_process()

    def run_sjf(self):
        """Non-preemptive SJF"""
        if not self.running_process:
            new_proc = SchedulingAlgorithms.sjf(self.ready_queue)
            if new_proc:
                self.switch_process(new_proc)
                
        self.execute_current_process()

    def run_adaptive_rr(self):
        """Preemptive Adaptive Round Robin"""
        # Update Quantum dynamically
        self.time_quantum = self.calculate_adaptive_quantum()
        
        # If no process, pick head of queue
        if not self.running_process:
            if self.ready_queue:
                self.switch_process(self.ready_queue.pop(0))
                self.current_quantum_usage = 0
                
        self.execute_current_process()
        
        # Check Quantum
        if self.running_process and self.running_process.remaining_time > 0:
            self.current_quantum_usage += 1
            if self.current_quantum_usage >= self.time_quantum:
                # Preempt
                self.metrics["context_switches"] += 1
                self.running_process.status = "Ready"
                self.ready_queue.append(self.running_process)
                self.running_process = None
                self.current_quantum_usage = 0
                
    def switch_process(self, process):
        if process in self.ready_queue:
            self.ready_queue.remove(process)
        self.running_process = process
        self.metrics["context_switches"] += 1
        # Start time set only once
        if self.running_process.start_time is None:
             self.running_process.start_time = self.current_time

    def execute_current_process(self):
        if self.running_process:
            self.running_process.remaining_time -= 1
            self.metrics["cpu_time"] += 1
            
            if self.running_process.remaining_time <= 0:
                self.running_process.completion_time = self.current_time
                # Discrete Simulation Correction: Process runs inclusive of current tick.
                # If Arrived at T, Completed at T, Duration is 1. (T - T) is 0. So add 1.
                self.running_process.turnaround_time = (self.running_process.completion_time - self.running_process.arrival_time) + 1
                # Waiting time update (Total TAT - Burst)
                raw_wait = self.running_process.turnaround_time - self.running_process.burst_time
                self.running_process.waiting_time = max(0, raw_wait)
                
                # Update metrics
                self.metrics["total_turnaround_time"] += self.running_process.turnaround_time
                self.metrics["total_waiting_time"] += self.running_process.waiting_time
                self.metrics["processes_completed"] += 1
                
                self.completed_processes.append(self.running_process)
                self.log(f"Process {self.running_process.pid} Completed. TAT: {self.running_process.turnaround_time}s")
                self.running_process = None
                self.current_quantum_usage = 0 # Reset for next
        
        # Update waiting time for processes in queue
        # Optional: Increment waiting time counters here if needed for realtime accuracy, 
        # but calculation at end is sufficient for stats.

    def get_state(self):
        return {
            "time": self.current_time,
            "mode": self.mode,
            "algorithm": self.algorithm_name,
            "battery": self.monitor.battery_percent,
            "cpu_real": self.monitor.cpu_usage,
            "running": self.running_process.to_dict() if self.running_process else None,
            "queue": [p.to_dict() for p in self.ready_queue],
            "completed_count": len(self.completed_processes),
            "quantum": self.time_quantum,
            "logs": list(self.event_log),
            "metrics": self.metrics
        }
