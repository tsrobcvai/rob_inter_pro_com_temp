import numpy as np
from multiprocessing import shared_memory
import uuid

class SharedMemoryManager:
    """
    Helper class to manage shared memory for numpy arrays.
    """
    def __init__(self, name=None, size=None, create=False):
        self.shm = None
        self.name = name
        self.size = size
        self.create = create
        self._initialize()

    def _initialize(self):
        if self.create:
            if self.name is None:
                self.name = str(uuid.uuid4())
            try:
                self.shm = shared_memory.SharedMemory(create=True, size=self.size, name=self.name)
            except FileExistsError:
                 self.shm = shared_memory.SharedMemory(create=False, name=self.name)
        else:
            self.shm = shared_memory.SharedMemory(name=self.name)

    def write(self, data: np.ndarray):
        """Writes numpy array to shared memory."""
        if data.nbytes > self.shm.size:
            raise ValueError(f"Data size {data.nbytes} exceeds shared memory size {self.shm.size}")
        
        # Create a numpy array backed by shared memory
        shm_array = np.ndarray(data.shape, dtype=data.dtype, buffer=self.shm.buf)
        shm_array[:] = data[:] # Copy data into shared buffer
        
    def read(self, shape, dtype):
        """Reads numpy array from shared memory (Zero-Copy view)."""
        return np.ndarray(shape, dtype=dtype, buffer=self.shm.buf)

    def close(self):
        if self.shm:
            self.shm.close()

    def unlink(self):
        """Only call this from the creator process when done."""
        if self.shm:
            self.shm.unlink()
            
    def __del__(self):
        self.close()

