# MemPy

Windows 进程内存操作工具，支持内存读写、DLL注入、汇编注入、Hook等功能。

## 功能特点

- **内存读写**：支持读取和写入各种数据类型
- **多级指针**：支持复杂的指针链解析
- **DLL注入**：向目标进程注入 DLL 文件
- **汇编注入**：注入汇编指令到目标进程
- **特征码查询**：在内存中搜索特定的字节模式
- **Hook功能**：支持函数 Hook，可使用汇编指令、十六进制字符串或字节数组
- **简洁易用**：API 设计清晰，使用简单
- **安全可靠**：使用上下文管理器确保资源正确释放

## 安装

### 基本安装

```bash
pip install MemPy
```

### 可选依赖

如果需要使用汇编指令直接 Hook，需要安装 keystone-engine：

```bash
pip install keystone-engine
```

## 使用示例

### 基本内存读写

```python
from MemPy import Process

# 获取进程 ID
pid = Process.get_process_id_by_name("notepad.exe")

with Process(pid) as process:
    # 读取内存
    value = process.memory.read_int(0x12345678)
    print(f"读取到的值: {value}")
    
    # 写入内存
    process.memory.write_int(0x12345678, 9999)
    print("写入成功")
```

### 多级指针操作

```python
# 读取多级指针
base_address = 0x12345678
offsets = [0x10, 0x20, 0x30]
value = process.memory.read_int_pointer(base_address, offsets)
print(f"读取到的值: {value}")

# 写入多级指针
process.memory.write_int_pointer(base_address, offsets, 9999)
print("写入成功")
```

### DLL 注入

```python
process.inject_dll("C:\\path\\to\\your\\dll.dll")
print("DLL 注入成功")
```

### Hook 功能

#### 使用十六进制字符串

```python
# 定义 hook 代码（十六进制字符串）
hook_code = "B9 E8 03 00 00"  # mov ecx, 1000

# 安装 hook
with process.install_hook(target_address, hook_code, original_code_length=6) as hook:
    print("Hook 安装成功！")
    # 在这里执行操作...

print("Hook 已移除")
```

#### 使用字节数组

```python
# 定义 hook 代码（字节数组）
hook_code = b'\xB9\xE8\x03\x00\x00'  # mov ecx, 1000

# 安装 hook
with process.install_hook(target_address, hook_code, original_code_length=6) as hook:
    print("Hook 安装成功！")
    # 在这里执行操作...
```

#### 使用汇编指令（需要 keystone-engine）

```python
# 定义 hook 代码（汇编指令）
assembly_code = ["mov ecx, 1000"]

# 安装 hook
with process.install_hook_asm(target_address, assembly_code, original_code_length=6) as hook:
    print("Hook 安装成功！")
    # 在这里执行操作...
```

### NOP 指令功能

```python
from MemPy import Process

# 获取进程 ID
pid = Process.get_process_id_by_name("example.exe")

with Process(pid) as process:
    # NOP 掉指定地址的指令
    target_address = 0x12345678
    instruction_length = 2
    original_bytes = process.nop_instruction(target_address, instruction_length)
    print(f"已 NOP 掉指令，原始指令: {original_bytes.hex()}")
    
    # 恢复原始指令
    process.inject_assembly(target_address, original_bytes)
    print("已恢复原始指令")
```

### PlantsVsZombies 示例

项目中包含一个整合的示例文件 `pvz_menu.py`，提供了以下功能：

1. 修改阳光值
2. 使用汇编指令 Hook 阳光增加（固定1000点）
3. 使用十六进制字符串 Hook 阳光增加（固定1000点）
4. NOP 掉扣减阳光的指令（阳光不减少）

直接运行示例：

```bash
python pvz_menu.py
```

## API 文档

### Process 类

- `Process(pid)`: 创建进程对象
- `process.open()`: 打开进程
- `process.close()`: 关闭进程
- `process.read_memory(address, size)`: 读取内存
- `process.write_memory(address, data)`: 写入内存
- `process.inject_dll(dll_path)`: 注入 DLL
- `process.inject_assembly(address, assembly_bytes)`: 注入汇编指令
- `process.find_pattern(pattern, mask, start_address=0, end_address=0x7FFFFFFFFFFF)`: 特征码查询
- `process.hook_function(target_address, hook_address, hook_length=5)`: Hook 函数
- `process.unhook_function(target_address, original_bytes)`: 移除 Hook
- `process.install_hook(target_address, hook_code, original_code_length=5)`: 安装 Hook（支持多种格式）
- `process.install_hook_asm(target_address, assembly_code, original_code_length=5)`: 使用汇编指令安装 Hook
- `process.nop_instruction(target_address, instruction_length)`: NOP 掉指定地址的指令
- `Process.get_process_id_by_name(process_name)`: 根据进程名获取进程 ID
- `process.get_module_base_address(module_name)`: 获取模块基地址

### Memory 类

- `Memory(process_handle)`: 创建内存对象
- `memory.read_memory(address, size)`: 读取内存
- `memory.write_memory(address, data)`: 写入内存
- `memory.read_int(address, size=4)`: 读取整数
- `memory.write_int(address, value, size=4)`: 写入整数
- `memory.read_float(address)`: 读取浮点数
- `memory.write_float(address, value)`: 写入浮点数
- `memory.read_double(address)`: 读取双精度浮点数
- `memory.write_double(address, value)`: 写入双精度浮点数
- `memory.read_string(address, max_length=256)`: 读取字符串
- `memory.write_string(address, string)`: 写入字符串
- `memory.get_pointer_address(base_address, offsets)`: 获取多级指针的最终地址
- `memory.read_int_pointer(base_address, offsets, size=4)`: 读取多级指针指向的整数
- `memory.write_int_pointer(base_address, offsets, value, size=4)`: 写入整数到多级指针指向的地址
- `memory.read_float_pointer(base_address, offsets)`: 读取多级指针指向的浮点数
- `memory.write_float_pointer(base_address, offsets, value)`: 写入浮点数到多级指针指向的地址
- `memory.read_double_pointer(base_address, offsets)`: 读取多级指针指向的双精度浮点数
- `memory.write_double_pointer(base_address, offsets, value)`: 写入双精度浮点数到多级指针指向的地址
- `memory.read_string_pointer(base_address, offsets, max_length=256)`: 读取多级指针指向的字符串
- `memory.write_string_pointer(base_address, offsets, string)`: 写入字符串到多级指针指向的地址
- `memory.virtual_alloc_ex(address, size, allocation_type, protect)`: 在目标进程中分配内存
- `memory.virtual_free_ex(address, size, free_type)`: 在目标进程中释放内存
- `memory.change_protection(address, size, new_protect)`: 修改内存保护属性

### Hook 类

- `Hook(process, target_address, hook_code_bytes, original_code_length=5)`: 创建 Hook 对象
- `hook.install()`: 安装 Hook
- `hook.uninstall()`: 卸载 Hook
- 支持上下文管理器：`with hook: ...`

## 许可证

MIT License

## 注意事项

- 此工具仅用于学习和研究目的
- 使用时请遵守相关法律法规
- 某些功能可能需要管理员权限
- 不同版本的 Windows 可能会有差异

## 贡献

欢迎提交 Issue 和 Pull Request！
