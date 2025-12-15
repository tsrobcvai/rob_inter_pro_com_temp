import time
from multiprocessing.connection import Listener
import numpy as np
from shared_memory_utils import SharedMemoryManager

def run_server(address=('localhost', 6001), authkey=b'secret'):
    print(f"Shared Memory Server listening on {address}...")
    with Listener(address, authkey=authkey) as listener:
        while True:
            try:
                conn = listener.accept()
                print(f"Client connected: {listener.last_accepted}")
                while True:
                    # Receive ONLY metadata (very small)
                    msg = conn.recv()
                    
                    if msg == 'close':
                        break
                    
                    # Extract metadata
                    shm_name = msg['shm_name']
                    shape = msg['shape']
                    dtype = msg['dtype']
                    timestamp = msg['timestamp']
                    
                    # Access data via Shared Memory (Zero-Copy)
                    shm_manager = SharedMemoryManager(name=shm_name)
                    try:
                        data = shm_manager.read(shape, dtype)
                        
                        # Simulate processing (reading data)
                        # data is available here as a numpy array without serialization overhead
                        
                        process_time = time.time() - timestamp
                        print(f"Received {data.shape} via SHM. Latency: {process_time*1000:.4f} ms")
                        
                        conn.send("ACK")
                        
                    finally:
                        # Important: Close the handle to shared memory after use
                        shm_manager.close()
                        
            except EOFError:
                print("Client disconnected.")
            except Exception as e:
                print(f"Error: {e}")
            finally:
                conn.close()

if __name__ == "__main__":
    run_server()

