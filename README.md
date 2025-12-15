# IPC Templates for Robotics
This codebase contains templates for two common Inter-Process Communication (IPC) patterns used in robotics for Python.

## Installation

### Prerequisites
*   Python 3.8 or higher (Required for `multiprocessing.shared_memory`)
```bash
pip install -r requirements.txt
```

## 1. Socket Method (Distributed system)
**Path:** `socket_method/`

Standard TCP sockets using Python's `multiprocessing.connection`.
*   **Mechanism**: Data is serialized (pickled), sent over a socket, and deserialized.
*   **Pros**: Simple to implement, works across networks (e.g., Robot <-> Server).
*   **Cons**: High latency for large data (images, point clouds) due to serialization/copying overhead.

**Usage:**
 
```
# Run server:
python socket_method/server.py
# Run client: 
python socket_method/client.py
```

---

## 2. Shared Memory Method (Local)
**Path:** `shared_memory_method/`

Hybrid approach using Shared Memory for data and Sockets for signaling. This is similar to how ROS 2 (Iceoryx) or NVIDIA Isaac works internally.
*   **Mechanism**: 
    1.  Allocate a block of RAM visible to both processes.
    2.  Writer copies data to this RAM block.
    3.  Writer sends a small signal (metadata) via socket: "Read data at address X".
    4.  Reader accesses data directly from RAM (Zero-Copy).
*   **Pros**: **Ultra-low latency** (1.5ms for a 1080p rgb image), high throughput.
*   **Cons**: More complex management (memory allocation, cleanup), works only on the same machine.

**Usage:**

```
# Run server:
python shared_memory_method/server.py
# Run client:
python shared_memory_method/client.py
```

## Comparison (720p Image Transfer, 2025 modern CPU)
| Method | Latency (approx) | CPU Load | Best For |
| :--- | :--- | :--- | :--- |
| **Socket** | ~30 - 50 ms | High | Distributed system |
| **Shared Memory** | **< 1 ms** | Low | Local |

**Author:** tsrobcvai
