"""One static input and one static output through TensorRT 10 or 11 + CUDA Torch."""
from pathlib import Path

import numpy as np


class Engine:
    def __init__(self, path):
        import tensorrt as trt
        import torch

        if not torch.cuda.is_available():
            raise RuntimeError("Use a Jetson-compatible PyTorch build with CUDA enabled")
        self.torch = torch
        self.logger = trt.Logger(trt.Logger.WARNING)
        self.runtime = trt.Runtime(self.logger)
        self.engine = self.runtime.deserialize_cuda_engine(Path(path).read_bytes())
        if self.engine is None:
            raise RuntimeError("Cannot load engine built for this hardware/runtime")
        self.context = self.engine.create_execution_context()
        if self.context is None:
            raise RuntimeError("Cannot allocate TensorRT execution context")
        names = [self.engine.get_tensor_name(i) for i in range(self.engine.num_io_tensors)]
        inputs = [name for name in names if self.engine.get_tensor_mode(name) == trt.TensorIOMode.INPUT]
        outputs = [name for name in names if name not in inputs]
        if len(inputs) != 1 or len(outputs) != 1:
            raise ValueError("This exercise supports one input and one output")
        self.input_name, self.output_name = inputs[0], outputs[0]
        self.buffers = {}
        for name in names:
            shape = tuple(self.engine.get_tensor_shape(name))
            if any(dimension <= 0 for dimension in shape):
                raise ValueError(f"{name}: expected a static shape, found {shape}")
            dtype = np.dtype(trt.nptype(self.engine.get_tensor_dtype(name)))
            if dtype not in (np.float32, np.float16):
                raise ValueError(f"{name}: unsupported I/O type {dtype}")
            torch_type = torch.from_numpy(np.empty(0, dtype=dtype)).dtype
            buffer = torch.empty(shape, dtype=torch_type, device="cuda")
            if not self.context.set_tensor_address(name, buffer.data_ptr()):
                raise RuntimeError(f"Cannot bind {name}")
            self.buffers[name] = buffer

    def run(self, tensor):
        buffer = self.buffers[self.input_name]
        if tuple(tensor.shape) != tuple(buffer.shape):
            raise ValueError(f"Expected {tuple(buffer.shape)}, got {tensor.shape}")
        buffer.copy_(self.torch.from_numpy(tensor))
        stream = self.torch.cuda.current_stream()
        if not self.context.execute_async_v3(stream.cuda_stream):
            raise RuntimeError("TensorRT execution failed")
        return self.buffers[self.output_name].cpu().float().numpy()
