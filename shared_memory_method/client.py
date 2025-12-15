import time
import numpy as np
from multiprocessing.connection import Client
from shared_memory_utils import SharedMemoryManager

def run_client(address=('localhost', 6001), authkey=b'secret', iterations=10):
    print(f"Connecting to Shared Memory Server at {address}...")
    
    # 1. Setup Shared Memory
    # Create a dummy image (1080p float32 = ~25MB)
    img_shape = (1080, 1920, 3)
    dtype = np.float32
    dummy_img = np.zeros(img_shape, dtype=dtype)
    
    # Initialize Shared Memory ONCE (allocate buffer)
    shm_manager = SharedMemoryManager(create=True, size=dummy_img.nbytes)
    print(f"Allocated Shared Memory block: {shm_manager.name} ({dummy_img.nbytes / 1024**2:.2f} MB)")
    
    try:
        with Client(address, authkey=authkey) as conn:
            print(f"Sending {iterations} frames of shape {img_shape}...")
            
            latencies = []
            for i in range(iterations):
                # Generate new data
                img = np.random.rand(*img_shape).astype(dtype)
                
                start_time = time.time()
                
                # 2. Write to Shared Memory (Fast local memory copy)
                shm_manager.write(img)
                
                # 3. Send Metadata via Socket (Tiny payload)
                msg = {
                    'shm_name': shm_manager.name,
                    'shape': img.shape,
                    'dtype': img.dtype,
                    'timestamp': start_time
                }
                conn.send(msg)
                
                # Wait for response
                response = conn.recv()
                
                end_time = time.time()
                latencies.append(end_time - start_time)
                print(f"Frame {i+1}: Round-trip time = {(end_time - start_time)*1000:.4f} ms")
            
            print(f"\nAverage Latency: {np.mean(latencies)*1000:.4f} ms")
            
    except ConnectionRefusedError:
        print("Could not connect to server. Is it running?")
    finally:
        # Clean up shared memory
        shm_manager.close()
        shm_manager.unlink()
        print("Shared Memory released.")

if __name__ == "__main__":
    run_client()

