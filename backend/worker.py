import time
import os

def run_worker():
    """
    Simulates a background worker that cleans up logs or rebuilds indices.
    """
    print("Worker started...")
    while True:
        # Simulate checking for tasks
        print("Worker: Checking for background tasks...")
        
        # Example task: Check queue size
        queue_path = 'queue/triage.json'
        if os.path.exists(queue_path):
            size = os.path.getsize(queue_path)
            print(f"Worker: Triage queue size: {size} bytes")
        
        # Sleep for a minute
        time.sleep(60)

if __name__ == "__main__":
    run_worker()
