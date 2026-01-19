import sys
import os

# Adjust path to find src
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.backend.scheduler_manager import SchedulerManager
import time

def test_manual_flag():
    print("Initializing Scheduler...")
    manager = SchedulerManager()
    
    # 1. Test Auto Process
    print("Testing Auto Process...")
    # Manually trigger the generation internal logic if needed or just use generator directly
    auto_proc = manager.process_gen.generate_random_process(time.time())
    if hasattr(auto_proc, 'is_manual'):
        print(f"Auto Process has is_manual: {auto_proc.is_manual}")
        assert auto_proc.is_manual == False, "Auto process should have is_manual=False"
    else:
        print("Auto Process MISSING is_manual attribute!")
        
    # 2. Test Manual Injection
    print("Testing Manual Injection...")
    manager.inject_manual_process(burst_time=5, priority=1)
    
    if not manager.ready_queue:
        print("Error: Queue empty after injection")
        return

    manual_proc = manager.ready_queue[0]
    print(f"Injected Process: {manual_proc.to_dict()}")
    
    assert manual_proc.is_manual == True, "Manual process must have is_manual=True"
    
    # 3. Test State Dictionary
    state = manager.get_state()
    queue_item = state['queue'][0]
    print(f"State Queue Item: {queue_item}")
    assert queue_item['is_manual'] == True, "State dictionary must include is_manual=True"
    
    print("SUCCESS: is_manual flag is correctly tracking.")

if __name__ == "__main__":
    test_manual_flag()
