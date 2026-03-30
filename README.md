# MemPy

## 项目概览

MemPy 是一款功能强大的 Windows 进程内存操作框架，专为高级内存操作、逆向工程和系统调试而设计。通过简洁而强大的 API，MemPy 提供了全面的内存读写、DLL 注入、汇编注入、函数 Hook 等核心功能，为开发者和研究人员提供了一套完整的内存操作解决方案。

## 核心特性

- **高性能内存读写**：支持多种数据类型的高效读取与写入，包括整数、浮点数、字符串等
- **多级指针解析**：轻松处理复杂的指针链，实现深层内存访问
- **灵活的 DLL 注入**：支持向目标进程注入动态链接库，扩展进程功能
- **汇编指令注入**：直接向目标进程注入汇编代码，实现精细的内存操作
- **智能特征码搜索**：在内存中快速定位特定字节模式，支持复杂的掩码匹配
- **高级 Hook 系统**：提供多种 Hook 方式，支持汇编指令、十六进制字符串或字节数组
- **安全的资源管理**：使用上下文管理器确保资源正确释放，避免内存泄漏
- **跨进程内存管理**：支持在目标进程中分配和释放内存，修改内存保护属性

## 技术架构

MemPy 采用模块化设计，核心组件包括：

- **Process**：进程管理核心，负责进程句柄获取与管理
- **Memory**：内存操作引擎，提供丰富的内存读写方法
- **Hook**：函数 Hook 系统，支持多种 Hook 实现方式

## 安装指南

### 基础安装

```bash
pip install MemPy
```

### 可选依赖

若需使用汇编指令直接 Hook，建议安装 keystone-engine：

```bash
pip install keystone-engine
```

## 快速开始

### 基本内存操作

```python
from MemPy import Process

# 通过进程名获取进程 ID
pid = Process.get_process_id_by_name("notepad.exe")

with Process(pid) as process:
    # 读取内存中的整数值
    value = process.memory.read_int(0x12345678)
    print(f"读取值: {value}")
    
    # 写入新值到内存
    process.memory.write_int(0x12345678, 9999)
    print("写入成功")
```

### 多级指针操作

```python
# 定义基地址和偏移量
base_address = 0x12345678
offsets = [0x10, 0x20, 0x30]

# 读取多级指针指向的值
value = process.memory.read_int_pointer(base_address, offsets)
print(f"指针指向值: {value}")

# 写入值到多级指针指向的地址
process.memory.write_int_pointer(base_address, offsets, 9999)
print("写入成功")
```

### DLL 注入

```python
# 注入 DLL 到目标进程
process.inject_dll("C:\path\to\your\dll.dll")
print("DLL 注入成功")
```

### 高级 Hook 操作

#### 使用十六进制字符串

```python
# 定义 Hook 代码（十六进制字符串）
hook_code = "B9 E8 03 00 00"  # mov ecx, 1000

# 安装 Hook
with process.install_hook(target_address, hook_code, original_code_length=6) as hook:
    print("Hook 安装成功！")
    # 执行需要 Hook 的操作...

print("Hook 已自动移除")
```

#### 使用汇编指令（需要 keystone-engine）

```python
# 定义 Hook 代码（汇编指令）
assembly_code = ["mov ecx, 1000"]

# 安装 Hook
with process.install_hook_asm(target_address, assembly_code, original_code_length=6) as hook:
    print("Hook 安装成功！")
    # 执行需要 Hook 的操作...
```

## 应用示例

### Plants vs. Zombies 内存操作示例

项目中包含完整的 Plants vs. Zombies 内存操作示例 `pvz_menu.py`，演示了：

- 阳光值修改
- 阳光增加 Hook（固定 1000 点）
- 阳光消耗 NOP（阳光不减少）

运行示例：

```bash
python pvz_menu.py
```

### 游戏内存修改框架

MemPy 可作为游戏内存修改的基础框架，通过以下步骤实现游戏修改：

1. 定位游戏关键内存地址
2. 使用多级指针解析找到动态值
3. 应用 Hook 技术实现功能增强
4. 结合 GUI 框架构建完整的修改工具

## API 参考

### Process 类

- `Process(pid)`: 创建进程操作对象
- `process.open()`: 打开进程并获取句柄
- `process.close()`: 关闭进程句柄
- `process.read_memory(address, size)`: 原始内存读取
- `process.write_memory(address, data)`: 原始内存写入
- `process.inject_dll(dll_path)`: 注入 DLL 到目标进程
- `process.inject_assembly(address, assembly_bytes)`: 注入汇编指令
- `process.find_pattern(pattern, mask, start_address=0, end_address=0x7FFFFFFFFFFF)`: 特征码搜索
- `process.nop_instruction(target_address, instruction_length)`: NOP 指令替换
- `Process.get_process_id_by_name(process_name)`: 通过进程名获取 PID
- `process.get_module_base_address(module_name)`: 获取模块基地址

### Memory 类

- `memory.read_int(address, size=4)`: 读取整数值
- `memory.write_int(address, value, size=4)`: 写入整数值
- `memory.read_float(address)`: 读取浮点数
- `memory.write_float(address, value)`: 写入浮点数
- `memory.read_string(address, max_length=256)`: 读取字符串
- `memory.write_string(address, string)`: 写入字符串
- `memory.get_pointer_address(base_address, offsets)`: 获取多级指针最终地址
- `memory.read_int_pointer(base_address, offsets, size=4)`: 读取指针指向的整数
- `memory.write_int_pointer(base_address, offsets, value, size=4)`: 写入值到指针指向地址
- `memory.virtual_alloc_ex(address, size, allocation_type, protect)`: 在目标进程分配内存
- `memory.virtual_free_ex(address, size, free_type)`: 在目标进程释放内存
- `memory.change_protection(address, size, new_protect)`: 修改内存保护属性

### Hook 类

- `Hook(process, target_address, hook_code_bytes, original_code_length=5)`: 创建 Hook 对象
- `hook.install()`: 安装 Hook
- `hook.uninstall()`: 卸载 Hook
- 支持上下文管理器：`with hook: ...`

## 技术优势

- **简洁易用**：API 设计符合 Python 风格，易于理解和使用
- **性能优化**：底层使用 Windows API 直接操作，确保高效执行
- **安全可靠**：内置错误处理和资源管理机制
- **扩展性强**：模块化设计便于功能扩展和定制
- **跨版本兼容**：支持多个 Windows 版本

## 适用场景

- **游戏开发与调试**：内存数据监控与修改
- **逆向工程**：程序行为分析与修改
- **系统调试**：进程内存状态监控
- **安全研究**：漏洞分析与利用
- **教育学习**：操作系统与内存管理教学

## 许可证

MemPy 使用 MIT 许可证，详见 LICENSE 文件。

## 使用须知

- **仅用于学习和研究目的**
- **使用时请遵守相关法律法规**
- **某些功能可能需要管理员权限**
- **不同 Windows 版本可能存在差异**

## 贡献指南

我们欢迎社区贡献！如果您有任何问题或建议，请：

1. 提交 Issue 报告问题或提出新功能建议
2. 提交 Pull Request 贡献代码
3. 参与项目讨论和文档改进

## 联系方式

- **项目主页**：[GitHub 仓库链接]()
- **文档**：[详细文档链接]()
- **问题反馈**：[Issue 页面]()

---

**MemPy** - 释放内存操作的无限可能