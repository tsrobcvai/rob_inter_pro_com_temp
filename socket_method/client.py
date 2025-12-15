import time
import numpy as np
from multiprocessing.connection import Client

def run_client(address=('localhost', 6000), authkey=b'secret', iterations=10):
    print(f"Connecting to Socket Server at {address}...")
    try:
        with Client(address, authkey=authkey) as conn:
            # Create a dummy image (1080p float32 = ~25MB)
            img = np.random.rand(1080, 1920, 3).astype(np.float32)
            
            print(f"Sending {iterations} frames of shape {img.shape}...")
            
            latencies = []
            for i in range(iterations):
                start_time = time.time()
                
                # Send dictionary with data (pickling happens here)
                msg = {
                    'data': img,
                    'timestamp': start_time
                }
                conn.send(msg)
                
                # Wait for response
                response = conn.recv()
                
                end_time = time.time()
                latencies.append(end_time - start_time)
                print(f"Frame {i+1}: Round-trip time = {(end_time - start_time)*1000:.2f} ms")
            
            print(f"\nAverage Latency: {np.mean(latencies)*1000:.2f} ms")
            
    except ConnectionRefusedError:
        print("Could not connect to server. Is it running?")

if __name__ == "__main__":
    run_client()

