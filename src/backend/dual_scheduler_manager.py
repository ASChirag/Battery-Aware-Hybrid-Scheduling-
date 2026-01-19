from .scheduler_manager import SchedulerManager
from .process_model import Process
import copy

class DualSchedulerManager:
    def __init__(self):
        # Primary is our Hybrid Smart Scheduler
        self.hybrid = SchedulerManager()
        
        # Baseline is Standard Round Robin (Fixed Quantum)
        self.standard = SchedulerManager()
        self.standard.mode = "Standard"
        self.standard.algorithm_name = "Standard RR"
        # Force Standard to always stick to RR logic in tick
        self.force_standard_scheduler(self.standard)

    def force_standard_scheduler(self, mgr):
        """Monkey patch or override the tick/update logic of standard manager"""
        # Disable auto-switching for standard
        # We can just override the algorithm name property effectively or control it in tick
        mgr.algorithm_name = "Round Robin (Fixed)"
        mgr.time_quantum = 4 # Fixed
        mgr.calculate_adaptive_quantum = lambda: 4 # Override adaptive logic
        
        # Override update_system_state to NOT switch modes
        def dummy_update():
            mgr.monitor.update()
            return mgr.monitor.get_status()
        mgr.update_system_state = dummy_update

    def tick(self):
        # 1. Hybrid Manager generates a process (Single Source of Truth)
        # We allow hybrid to generate
        new_proc = self.hybrid.tick(generate_processes=True)
        
        # 2. Inject same process into Standard
        if new_proc:
            # Create a deep copy to ensure independent execution state
            clone_proc = copy.deepcopy(new_proc)
            self.standard.inject_process(clone_proc)
            
        # 3. Tick Standard (without generating new processes)
        self.standard.tick(generate_processes=False)
        # Ensure it stays on RR
        self.standard.algorithm_name = "Standard RR"
        self.standard.run_adaptive_rr() # Use RR method but with fixed quantum logic we patched

    # Relay controls
    def set_paused(self, paused):
        self.hybrid.paused = paused
        self.standard.paused = paused
        
    def set_manual_override(self, enabled, level):
        self.hybrid.manual_mode = enabled
        self.hybrid.manual_battery_level = level
        # Standard doesn't care about battery, purely RR

    def get_state(self):
        return {
            "hybrid": self.hybrid.get_state(),
            "standard": self.standard.get_state()
        }
