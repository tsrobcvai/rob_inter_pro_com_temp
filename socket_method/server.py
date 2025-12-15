import time
from multiprocessing.connection import Listener
import numpy as np

def run_server(address=('localhost', 6000), authkey=b'secret'):
    print(f"Socket Server listening on {address}...")
    with Listener(address, authkey=authkey) as listener:
        while True:
            try:
                conn = listener.accept()
                print(f"Client connected: {listener.last_accepted}")
                while True:
                    # distinct step: Receive pickled data directly
                    # This involves reading the full bytestream and deserializing it
                    msg = conn.recv()
                    
                    if msg == 'close':
                        break
                        
                    data = msg['data']
                    timestamp = msg['timestamp']
                    
                    # Simulate processing
                    process_time = time.time() - timestamp
                    print(f"Received {data.shape} array. Latency: {process_time*1000:.2f} ms")
                    
                    # Send back a simple response
                    conn.send("ACK")
            except EOFError:
                print("Client disconnected.")
            except Exception as e:
                print(f"Error: {e}")
            finally:
                conn.close()

if __name__ == "__main__":
    run_server()

