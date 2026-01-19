from .process_model import Process

class SchedulingAlgorithms:
    @staticmethod
    def hrrn(ready_queue, current_time):
        """
        Highest Response Ratio Next.
        Non-preemptive. Returns the process with highest Response Ratio.
        """
        if not ready_queue:
            return None
            
        # Update response ratios
        for p in ready_queue:
            p.update_metrics(current_time)
            
        # Select process with highest RR
        # If there are ties, FCFS is usually the tie breaker (implicit by sort stability or list order)
        best_process = max(ready_queue, key=lambda p: p.response_ratio)
        return best_process

    @staticmethod
    def adaptive_round_robin(ready_queue, time_quantum_metrics):
        """
        Adaptive Round Robin.
        Returns the next process in queue.
        Note: The Manager handles the preemption and queue rotation.
        This function might just calculate the Dynamic Time Quantum or return the next valid process.
        
        For simplicity in this function, we just return the first in list (FIFO for RR select),
        but the Manager will check if the current process exceeded Quantum.
        """
        if not ready_queue:
            return None
        return ready_queue[0]

    @staticmethod
    def sjf(ready_queue):
        """
        Shortest Job First (Non-preemptive usually, or Preemptive SRTF).
        User req: SJF (Mode 3). Let's assume Non-Premptive SJF for stability, or SRTF if they want preemption.
        Given Battery < 20%, strict SJF (Non-preemptive) helps minimize context switching overhead.
        """
        if not ready_queue:
            return None
        # Select process with shortest burst time (or remaining time if we want SRTF)
        # Standard SJF uses total burst time.
        best_process = min(ready_queue, key=lambda p: p.burst_time)
        return best_process
