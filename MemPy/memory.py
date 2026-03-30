import ctypes
import struct
from ctypes import wintypes

# 定义 Windows API 常量
PROCESS_ALL_ACCESS = 0x1F0FFF
PROCESS_VM_READ = 0x0010
PROCESS_VM_WRITE = 0x0020
PROCESS_VM_OPERATION = 0x0008

# 加载 Windows DLL
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

# 定义结构体
class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ('BaseAddress', ctypes.c_void_p),
        ('AllocationBase', ctypes.c_void_p),
        ('AllocationProtect', wintypes.DWORD),
        ('RegionSize', ctypes.c_size_t),
        ('State', wintypes.DWORD),
        ('Protect', wintypes.DWORD),
        ('Type', wintypes.DWORD),
    ]

class Memory:
    def __init__(self, process_handle):
        self.process_handle = process_handle
    
    def read_memory(self, address, size):
        """读取指定地址的内存"""
        buffer = ctypes.create_string_buffer(size)
        bytes_read = ctypes.c_size_t()
        success = kernel32.ReadProcessMemory(
            self.process_handle,
            ctypes.c_void_p(address),
            buffer,
            size,
            ctypes.byref(bytes_read)
        )
        if not success:
            raise ctypes.WinError(ctypes.get_last_error())
        return buffer.raw
    
    def write_memory(self, address, data):
        """写入数据到指定地址"""
        bytes_written = ctypes.c_size_t()
        success = kernel32.WriteProcessMemory(
            self.process_handle,
            ctypes.c_void_p(address),
            data,
            len(data),
            ctypes.byref(bytes_written)
        )
        if not success:
            raise ctypes.WinError(ctypes.get_last_error())
        return bytes_written.value
    
    def read_int(self, address, size=4):
        """读取整数"""
        data = self.read_memory(address, size)
        return int.from_bytes(data, byteorder='little', signed=True)
    
    def write_int(self, address, value, size=4):
        """写入整数"""
        data = value.to_bytes(size, byteorder='little', signed=True)
        return self.write_memory(address, data)
    
    def read_float(self, address):
        """读取浮点数"""
        data = self.read_memory(address, 4)
        return struct.unpack('f', data)[0]
    
    def write_float(self, address, value):
        """写入浮点数"""
        data = struct.pack('f', value)
        return self.write_memory(address, data)
    
    def read_double(self, address):
        """读取双精度浮点数"""
        data = self.read_memory(address, 8)
        return struct.unpack('d', data)[0]
    
    def write_double(self, address, value):
        """写入双精度浮点数"""
        data = struct.pack('d', value)
        return self.write_memory(address, data)
    
    def read_string(self, address, max_length=256):
        """读取字符串"""
        buffer = ctypes.create_string_buffer(max_length)
        bytes_read = ctypes.c_size_t()
        success = kernel32.ReadProcessMemory(
            self.process_handle,
            ctypes.c_void_p(address),
            buffer,
            max_length,
            ctypes.byref(bytes_read)
        )
        if not success:
            raise ctypes.WinError(ctypes.get_last_error())
        # 找到 null 终止符
        null_pos = buffer.raw.find(b'\x00')
        if null_pos != -1:
            return buffer.raw[:null_pos].decode('utf-8', errors='replace')
        return buffer.raw.decode('utf-8', errors='replace')
    
    def write_string(self, address, string):
        """写入字符串"""
        data = string.encode('utf-8') + b'\x00'
        return self.write_memory(address, data)
    
    def virtual_query(self, address):
        """查询内存区域信息"""
        mbi = MEMORY_BASIC_INFORMATION()
        size = ctypes.sizeof(mbi)
        result = kernel32.VirtualQueryEx(
            self.process_handle,
            ctypes.c_void_p(address),
            ctypes.byref(mbi),
            size
        )
        if result == 0:
            raise ctypes.WinError(ctypes.get_last_error())
        return mbi
    
    def virtual_alloc_ex(self, address, size, allocation_type, protect):
        """在目标进程中分配内存"""
        result = kernel32.VirtualAllocEx(
            self.process_handle,
            ctypes.c_void_p(address),
            size,
            allocation_type,
            protect
        )
        if not result:
            raise ctypes.WinError(ctypes.get_last_error())
        return result
    
    def virtual_free_ex(self, address, size, free_type):
        """在目标进程中释放内存"""
        success = kernel32.VirtualFreeEx(
            self.process_handle,
            ctypes.c_void_p(address),
            size,
            free_type
        )
        if not success:
            raise ctypes.WinError(ctypes.get_last_error())
        return success
    
    def change_protection(self, address, size, new_protect):
        """修改内存保护属性"""
        old_protect = ctypes.c_ulong()
        success = kernel32.VirtualProtectEx(
            self.process_handle,
            ctypes.c_void_p(address),
            size,
            new_protect,
            ctypes.byref(old_protect)
        )
        if not success:
            raise ctypes.WinError(ctypes.get_last_error())
        return old_protect.value
    
    def get_pointer_address(self, base_address, offsets):
        """获取多级指针的最终地址"""
        address = base_address
        for offset in offsets:
            address = self.read_int(address)
            address += offset
        return address
    
    def read_pointer(self, base_address, offsets, size=4):
        """读取多级指针指向的值"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.read_memory(final_address, size)
    
    def write_pointer(self, base_address, offsets, data):
        """写入数据到多级指针指向的地址"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.write_memory(final_address, data)
    
    def read_int_pointer(self, base_address, offsets, size=4):
        """读取多级指针指向的整数"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.read_int(final_address, size)
    
    def write_int_pointer(self, base_address, offsets, value, size=4):
        """写入整数到多级指针指向的地址"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.write_int(final_address, value, size)
    
    def read_float_pointer(self, base_address, offsets):
        """读取多级指针指向的浮点数"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.read_float(final_address)
    
    def write_float_pointer(self, base_address, offsets, value):
        """写入浮点数到多级指针指向的地址"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.write_float(final_address, value)
    
    def read_double_pointer(self, base_address, offsets):
        """读取多级指针指向的双精度浮点数"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.read_double(final_address)
    
    def write_double_pointer(self, base_address, offsets, value):
        """写入双精度浮点数到多级指针指向的地址"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.write_double(final_address, value)
    
    def read_string_pointer(self, base_address, offsets, max_length=256):
        """读取多级指针指向的字符串"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.read_string(final_address, max_length)
    
    def write_string_pointer(self, base_address, offsets, string):
        """写入字符串到多级指针指向的地址"""
        final_address = self.get_pointer_address(base_address, offsets)
        return self.write_string(final_address, string)