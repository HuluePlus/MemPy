# 测试安装是否成功
from MemPy import Process, Memory, Hook

print("MemPy 安装测试")
print(f"版本: {__import__('MemPy').__version__}")
print("✓ 成功导入 MemPy 模块")
print("✓ 成功导入 Process 类")
print("✓ 成功导入 Memory 类")
print("✓ 成功导入 Hook 类")
print("\n测试完成，安装成功！")
