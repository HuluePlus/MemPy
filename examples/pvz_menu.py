import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from MemPy import Process
import ctypes

class PVZTool:
    """PlantsVsZombies 内存操作工具类"""
    
    PROCESS_NAME = "PlantsVsZombies.exe"
    SUN_BASE_OFFSET = 0x2A9EC0
    SUN_OFFSETS = [0x768, 0x5560]
    SUN_INCREASE_ADDRESS = 0x30A11
    SUN_DECREASE_ADDRESS = 0x1BA74
    
    def __init__(self):
        self.pid = None
        self.process = None
        self.module_base = None
    
    def _get_process(self):
        """获取进程对象"""
        # 获取进程 ID
        self.pid = Process.get_process_id_by_name(self.PROCESS_NAME)
        
        if not self.pid:
            print(f"未找到进程 {self.PROCESS_NAME}")
            return False
        
        print(f"找到进程 {self.PROCESS_NAME}，PID: {self.pid}")
        return True
    
    def _get_module_base(self):
        """获取模块基地址"""
        module_base = self.process.get_module_base_address(self.PROCESS_NAME)
        if not module_base:
            print(f"未找到 {self.PROCESS_NAME} 模块")
            return False
        
        self.module_base = module_base
        print(f"模块基地址: 0x{module_base:X}")
        return True
    
    def modify_sun(self):
        """修改阳光值"""
        print("\n=== PlantsVsZombies 阳光修改示例 ===")
        
        if not self._get_process():
            return
        
        with Process(self.pid) as self.process:
            try:
                if not self._get_module_base():
                    return
                
                # 计算阳光基地址
                base_address = self.module_base + self.SUN_BASE_OFFSET
                print(f"计算后的基地址: 0x{base_address:X}")
                
                # 读取最终阳光地址
                final_address = self.process.memory.get_pointer_address(base_address, self.SUN_OFFSETS)
                print(f"最终阳光地址: 0x{final_address:X}")
                
                # 读取当前阳光值
                current_sun = self.process.memory.read_int_pointer(base_address, self.SUN_OFFSETS)
                print(f"当前阳光值: {current_sun}")
                
                # 写入新的阳光值
                new_sun = 9876
                self.process.memory.write_int_pointer(base_address, self.SUN_OFFSETS, new_sun)
                print(f"已将阳光值修改为: {new_sun}")
                
                # 验证修改是否成功
                updated_sun = self.process.memory.read_int_pointer(base_address, self.SUN_OFFSETS)
                print(f"修改后阳光值: {updated_sun}")
                
                if updated_sun == new_sun:
                    print("阳光值修改成功！")
                else:
                    print("阳光值修改失败！")
                    
            except Exception as e:
                print(f"操作失败: {e}")
    
    def hook_sun_increase(self, use_asm=False):
        """Hook 阳光增加"""
        title = "使用汇编指令" if use_asm else "使用十六进制字符串"
        print(f"\n=== PlantsVsZombies 阳光增加1000点 Hook 示例（{title}） ===")
        
        if not self._get_process():
            return
        
        with Process(self.pid) as self.process:
            try:
                if not self._get_module_base():
                    return
                
                # 目标地址
                target_address = self.module_base + self.SUN_INCREASE_ADDRESS
                print(f"目标 Hook 地址: 0x{target_address:X}")
                
                if use_asm:
                    # 使用汇编指令
                    assembly_code = ["mov ecx, 1000"]
                    with self.process.install_hook_asm(target_address, assembly_code, original_code_length=6) as hook:
                        print("Hook 安装成功！")
                        print("现在捡到阳光后，阳光会增加1000点！")
                        input("按 Enter 键移除 Hook...")
                else:
                    # 使用十六进制字符串
                    hook_code = "B9 E8 03 00 00"  # mov ecx, 1000
                    with self.process.install_hook(target_address, hook_code, original_code_length=6) as hook:
                        print("Hook 安装成功！")
                        print("现在捡到阳光后，阳光会增加1000点！")
                        input("按 Enter 键移除 Hook...")
                
                print("Hook 已移除")
                
            except Exception as e:
                print(f"操作失败: {e}")
    
    def nop_sun_decrease(self):
        """NOP 掉扣减阳光的指令"""
        print("\n=== PlantsVsZombies NOP 掉扣减阳光指令（阳光不减少） ===")
        
        if not self._get_process():
            return
        
        with Process(self.pid) as self.process:
            try:
                if not self._get_module_base():
                    return
                
                # 目标地址
                target_address = self.module_base + self.SUN_DECREASE_ADDRESS
                print(f"目标 NOP 地址: 0x{target_address:X}")
                
                # 使用 nop_instruction 方法
                original_bytes = self.process.nop_instruction(target_address, 2)
                print(f"原始指令: {original_bytes.hex()} (sub esi,ebx)")
                print("NOP 指令写入成功！")
                print("现在购买植物时，阳光不会减少！")
                
                # 等待用户输入
                input("按 Enter 键恢复原始指令...")
                
                # 恢复原始指令
                self.process.inject_assembly(target_address, original_bytes)
                print("已恢复原始指令")
                print("现在购买植物时，阳光会正常减少！")
                
            except Exception as e:
                print(f"操作失败: {e}")

# 显示菜单
def show_menu():
    print("\n" + "=" * 50)
    print("{:^50}".format("PlantsVsZombies 内存操作工具"))
    print("=" * 50)
    print("1. 修改阳光值")
    print("2. 使用汇编指令 Hook 阳光增加（固定1000点）")
    print("3. 使用十六进制字符串 Hook 阳光增加（固定1000点）")
    print("4. NOP 掉扣减阳光的指令（阳光不减少）")
    print("0. 退出")
    print("=" * 50)

# 主函数
def main():
    pvz_tool = PVZTool()
    
    while True:
        show_menu()
        choice = input("请输入您的选择: ")
        
        if choice == "1":
            pvz_tool.modify_sun()
        elif choice == "2":
            pvz_tool.hook_sun_increase(use_asm=True)
        elif choice == "3":
            pvz_tool.hook_sun_increase(use_asm=False)
        elif choice == "4":
            pvz_tool.nop_sun_decrease()
        elif choice == "0":
            print("谢谢使用，再见！")
            break
        else:
            print("无效的选择，请重新输入！")
        
        input("\n按 Enter 键返回菜单...")

if __name__ == "__main__":
    main()
