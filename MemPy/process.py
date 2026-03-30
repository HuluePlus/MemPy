import ctypes
import os
from ctypes import wintypes
from .memory import Memory

# 尝试导入 keystone-engine 用于汇编转换
try:
    from keystone import Ks, KS_ARCH_X86, KS_MODE_32
    has_keystone = True
except ImportError:
    has_keystone = False
    print("警告: keystone-engine 未安装，无法使用汇编指令直接 hook")
    print("请安装: pip install keystone-engine")

# 定义 Windows API 常量
PROCESS_ALL_ACCESS = 0x1F0FFF
PROCESS_VM_READ = 0x0010
PROCESS_VM_WRITE = 0x0020
PROCESS_VM_OPERATION = 0x0008
PROCESS_CREATE_THREAD = 0x0002
PROCESS_QUERY_INFORMATION = 0x0400

VIRTUAL_MEMORY = 0x1000 | 0x2000  # MEM_COMMIT | MEM_RESERVE
PAGE_EXECUTE_READWRITE = 0x40
PAGE_READWRITE = 0x04
MEM_RELEASE = 0x8000

# 加载 Windows DLL
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
user32 = ctypes.WinDLL('user32', use_last_error=True)

class Process:
    def __init__(self, pid):
        self.pid = pid
        self.handle = None
        self.memory = None
    
    def open(self):
        """打开进程"""
        self.handle = kernel32.OpenProcess(
            PROCESS_ALL_ACCESS,
            False,
            self.pid
        )
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())
        self.memory = Memory(self.handle)
        return self
    
    def close(self):
        """关闭进程句柄"""
        if self.handle:
            kernel32.CloseHandle(self.handle)
            self.handle = None
            self.memory = None
    
    def read_memory(self, address, size):
        """读取内存"""
        return self.memory.read_memory(address, size)
    
    def write_memory(self, address, data):
        """写入内存"""
        return self.memory.write_memory(address, data)
    
    def inject_dll(self, dll_path):
        """注入 DLL"""
        if not os.path.exists(dll_path):
            raise FileNotFoundError(f"DLL 文件不存在: {dll_path}")
        
        # 获取 LoadLibraryA 函数地址
        load_library = kernel32.GetProcAddress(
            kernel32.GetModuleHandleA(b"kernel32.dll"),
            b"LoadLibraryA"
        )
        
        # 分配内存存储 DLL 路径
        dll_path_bytes = dll_path.encode('utf-8') + b'\x00'
        dll_path_address = self.memory.virtual_alloc_ex(
            None,
            len(dll_path_bytes),
            VIRTUAL_MEMORY,
            PAGE_READWRITE
        )
        
        try:
            # 写入 DLL 路径
            self.memory.write_memory(dll_path_address, dll_path_bytes)
            
            # 创建远程线程执行 LoadLibraryA
            thread_id = ctypes.c_ulong()
            thread_handle = kernel32.CreateRemoteThread(
                self.handle,
                None,
                0,
                ctypes.c_void_p(load_library),
                ctypes.c_void_p(dll_path_address),
                0,
                ctypes.byref(thread_id)
            )
            
            if not thread_handle:
                raise ctypes.WinError(ctypes.get_last_error())
            
            # 等待线程执行完成
            kernel32.WaitForSingleObject(thread_handle, -1)
            kernel32.CloseHandle(thread_handle)
            
        finally:
            # 释放内存
            self.memory.virtual_free_ex(dll_path_address, 0, MEM_RELEASE)
    
    def inject_assembly(self, address, assembly_bytes):
        """注入汇编指令"""
        # 修改内存保护属性
        old_protect = self.memory.change_protection(
            address,
            len(assembly_bytes),
            PAGE_EXECUTE_READWRITE
        )
        
        try:
            # 写入汇编指令
            self.memory.write_memory(address, assembly_bytes)
        finally:
            # 恢复内存保护属性
            self.memory.change_protection(
                address,
                len(assembly_bytes),
                old_protect
            )
    
    def find_pattern(self, pattern, mask, start_address=0, end_address=0x7FFFFFFFFFFF):
        """特征码查询"""
        current_address = start_address
        pattern_length = len(pattern)
        
        while current_address < end_address:
            try:
                # 查询内存区域信息
                mbi = self.memory.virtual_query(current_address)
                
                # 跳过不可读的内存区域
                if not (mbi.Protect & 0x01):  # PAGE_NOACCESS
                    current_address += mbi.RegionSize
                    continue
                
                # 读取内存数据
                memory_data = self.memory.read_memory(
                    mbi.BaseAddress,
                    mbi.RegionSize
                )
                
                # 在内存数据中查找模式
                for i in range(len(memory_data) - pattern_length + 1):
                    match = True
                    for j in range(pattern_length):
                        if mask[j] != '?' and memory_data[i + j] != pattern[j]:
                            match = False
                            break
                    if match:
                        return mbi.BaseAddress + i
                
                current_address += mbi.RegionSize
            except Exception:
                current_address += 4096  # 跳过无法访问的内存
        
        return None
    
    def hook_function(self, target_address, hook_address, hook_length=5):
        """Hook 函数"""
        # 保存原始指令
        original_bytes = self.memory.read_memory(target_address, hook_length)
        
        # 构建 JMP 指令
        jmp_instruction = b'\xE9'  # JMP 操作码
        relative_address = hook_address - (target_address + 5)
        jmp_instruction += relative_address.to_bytes(4, byteorder='little', signed=True)
        
        # 填充 NOP 指令
        if len(jmp_instruction) < hook_length:
            jmp_instruction += b'\x90' * (hook_length - len(jmp_instruction))
        
        # 写入 Hook 代码
        self.inject_assembly(target_address, jmp_instruction[:hook_length])
        
        return original_bytes
    
    def unhook_function(self, target_address, original_bytes):
        """移除 Hook"""
        self.inject_assembly(target_address, original_bytes)
    
    def nop_instruction(self, target_address, instruction_length):
        """
        NOP 掉指定地址的指令
        
        参数:
            target_address: 目标地址
            instruction_length: 指令长度（字节）
        
        返回:
            原始指令的字节数组，用于后续恢复
        """
        # 保存原始指令
        original_bytes = self.memory.read_memory(target_address, instruction_length)
        
        # 生成 NOP 指令
        nop_bytes = b'\x90' * instruction_length
        
        # 写入 NOP 指令
        self.inject_assembly(target_address, nop_bytes)
        
        return original_bytes
    
    def install_hook(self, target_address, hook_code, original_code_length=5):
        """
        安装 Hook，自动处理内存分配、保护属性和跳转
        
        参数:
            target_address: 目标地址
            hook_code: hook 代码（可以是字节数组、十六进制字符串或汇编指令列表）
            original_code_length: 原始代码长度（默认5字节）
        
        返回:
            Hook 对象，用于后续卸载
        """
        # 处理不同类型的 hook_code
        if isinstance(hook_code, list):
            # 汇编指令列表
            if not has_keystone:
                raise ImportError("需要安装 keystone-engine 来使用汇编指令: pip install keystone-engine")
            
            # 转换汇编指令为机器码
            ks = Ks(KS_ARCH_X86, KS_MODE_32)
            assembly_code = '\n'.join(hook_code)
            try:
                encoding, count = ks.asm(assembly_code)
                hook_code_bytes = bytes(encoding)
            except Exception as e:
                raise ValueError(f"汇编指令错误: {e}")
        elif isinstance(hook_code, str):
            # 十六进制字符串
            # 移除空格和0x前缀
            hook_code = hook_code.replace(' ', '').replace('0x', '')
            # 转换为字节数组
            hook_code_bytes = bytes.fromhex(hook_code)
        else:
            # 字节数组
            hook_code_bytes = hook_code
        
        return Hook(self, target_address, hook_code_bytes, original_code_length)
    
    def install_hook_asm(self, target_address, assembly_code, original_code_length=5):
        """
        直接使用汇编指令安装 Hook
        
        参数:
            target_address: 目标地址
            assembly_code: 汇编指令（可以是字符串或列表）
            original_code_length: 原始代码长度（默认5字节）
        
        返回:
            Hook 对象，用于后续卸载
        """
        if isinstance(assembly_code, str):
            # 单个汇编指令字符串，按换行分割
            assembly_code = assembly_code.strip().split('\n')
        
        return self.install_hook(target_address, assembly_code, original_code_length)
    
    @staticmethod
    def get_process_id_by_name(process_name):
        """根据进程名获取进程 ID"""
        class PROCESSENTRY32(ctypes.Structure):
            _fields_ = [
                ('dwSize', ctypes.c_ulong),
                ('cntUsage', ctypes.c_ulong),
                ('th32ProcessID', ctypes.c_ulong),
                ('th32DefaultHeapID', ctypes.c_void_p),
                ('th32ModuleID', ctypes.c_ulong),
                ('cntThreads', ctypes.c_ulong),
                ('th32ParentProcessID', ctypes.c_ulong),
                ('pcPriClassBase', ctypes.c_long),
                ('dwFlags', ctypes.c_ulong),
                ('szExeFile', ctypes.c_char * 260),
            ]
        
        snapshot = kernel32.CreateToolhelp32Snapshot(0x00000002, 0)
        if snapshot == -1:
            raise ctypes.WinError(ctypes.get_last_error())
        
        try:
            pe32 = PROCESSENTRY32()
            pe32.dwSize = ctypes.sizeof(PROCESSENTRY32)
            
            if kernel32.Process32First(snapshot, ctypes.byref(pe32)):
                while True:
                    if pe32.szExeFile.decode('utf-8') == process_name:
                        return pe32.th32ProcessID
                    if not kernel32.Process32Next(snapshot, ctypes.byref(pe32)):
                        break
            return None
        finally:
            kernel32.CloseHandle(snapshot)
    
    def get_module_base_address(self, module_name):
        """获取模块基地址"""
        class MODULEENTRY32(ctypes.Structure):
            _fields_ = [
                ('dwSize', ctypes.c_ulong),
                ('th32ModuleID', ctypes.c_ulong),
                ('th32ProcessID', ctypes.c_ulong),
                ('GlblcntUsage', ctypes.c_ulong),
                ('ProccntUsage', ctypes.c_ulong),
                ('modBaseAddr', ctypes.c_void_p),
                ('modBaseSize', ctypes.c_ulong),
                ('hModule', ctypes.c_void_p),
                ('szModule', ctypes.c_char * 256),
                ('szExePath', ctypes.c_char * 260),
            ]
        
        snapshot = kernel32.CreateToolhelp32Snapshot(0x00000008, self.pid)
        if snapshot == -1:
            raise ctypes.WinError(ctypes.get_last_error())
        
        try:
            me32 = MODULEENTRY32()
            me32.dwSize = ctypes.sizeof(MODULEENTRY32)
            
            if kernel32.Module32First(snapshot, ctypes.byref(me32)):
                while True:
                    if me32.szModule.decode('utf-8').lower() == module_name.lower():
                        return me32.modBaseAddr
                    if not kernel32.Module32Next(snapshot, ctypes.byref(me32)):
                        break
            return None
        finally:
            kernel32.CloseHandle(snapshot)
    
    def __enter__(self):
        return self.open()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class Hook:
    """Hook 类，封装 hook 的完整生命周期管理"""
    
    def __init__(self, process, target_address, hook_code_bytes, original_code_length=5):
        self.process = process
        self.target_address = target_address
        self.hook_code_bytes = hook_code_bytes
        self.original_code_length = original_code_length
        self.hook_address = None
        self.original_bytes = None
        self._installed = False
    
    def install(self):
        """安装 Hook"""
        if self._installed:
            return self
        
        # 1. 保存原始指令
        self.original_bytes = self.process.memory.read_memory(self.target_address, self.original_code_length)
        
        # 2. 分配内存用于存放 hook 代码
        hook_code_size = 512
        self.hook_address = self.process.memory.virtual_alloc_ex(
            None,
            hook_code_size,
            VIRTUAL_MEMORY,
            PAGE_EXECUTE_READWRITE
        )
        
        if not self.hook_address or self.hook_address == 0:
            raise RuntimeError("申请内存失败")
        
        # 3. 构建完整的 hook 代码
        # hook 代码 + 原始指令 + 跳回
        return_address = self.target_address + self.original_code_length
        
        # 构建跳回指令
        jmp_back_code = b'\xE9'
        relative_address = return_address - (self.hook_address + len(self.hook_code_bytes) + len(self.original_bytes) + 5)
        jmp_back_code += relative_address.to_bytes(4, byteorder='little', signed=True)
        
        # 组合完整代码
        full_hook_code = self.hook_code_bytes + self.original_bytes + jmp_back_code
        
        # 4. 写入 hook 代码
        self.process.memory.write_memory(self.hook_address, full_hook_code)
        
        # 5. 在目标地址设置跳转
        jmp_instruction = b'\xE9' + (self.hook_address - (self.target_address + 5)).to_bytes(4, byteorder='little', signed=True)
        
        # 填充 NOP
        if len(jmp_instruction) < self.original_code_length:
            jmp_instruction += b'\x90' * (self.original_code_length - len(jmp_instruction))
        
        # 修改内存保护并写入
        old_protect = self.process.memory.change_protection(self.target_address, self.original_code_length, PAGE_EXECUTE_READWRITE)
        try:
            self.process.memory.write_memory(self.target_address, jmp_instruction)
        finally:
            self.process.memory.change_protection(self.target_address, self.original_code_length, old_protect)
        
        self._installed = True
        return self
    
    def uninstall(self):
        """卸载 Hook"""
        if not self._installed:
            return
        
        # 恢复原始指令
        old_protect = self.process.memory.change_protection(self.target_address, self.original_code_length, PAGE_EXECUTE_READWRITE)
        try:
            self.process.memory.write_memory(self.target_address, self.original_bytes)
        finally:
            self.process.memory.change_protection(self.target_address, self.original_code_length, old_protect)
        
        # 释放内存
        if self.hook_address:
            self.process.memory.virtual_free_ex(self.hook_address, 0, MEM_RELEASE)
        
        self._installed = False
    
    def __enter__(self):
        return self.install()
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.uninstall()
