from process import Process
import ctypes

# PlantsVsZombies 阳光修改示例
def modify_sun():
    print("\n=== PlantsVsZombies 阳光修改示例 ===")
    
    # 获取进程 ID
    process_name = "PlantsVsZombies.exe"
    pid = Process.get_process_id_by_name(process_name)
    
    if not pid:
        print(f"未找到进程 {process_name}")
        return
    
    print(f"找到进程 {process_name}，PID: {pid}")
    
    with Process(pid) as process:
        try:
            # 获取 PlantsVsZombies.exe 模块基地址
            module_base = process.get_module_base_address("PlantsVsZombies.exe")
            if not module_base:
                print("未找到 PlantsVsZombies.exe 模块")
                return
            
            # 基地址: PlantsVsZombies.exe+2A9EC0
            base_address = module_base + 0x2A9EC0
            print(f"模块基地址: 0x{module_base:X}")
            print(f"计算后的基地址: 0x{base_address:X}")
            
            # 多级偏移: +768, +5560
            offsets = [0x768, 0x5560]
            
            # 读取最终阳光地址
            final_address = process.memory.get_pointer_address(base_address, offsets)
            print(f"最终阳光地址: 0x{final_address:X}")
            
            # 读取当前阳光值（使用多级指针方法）
            current_sun = process.memory.read_int_pointer(base_address, offsets)
            print(f"当前阳光值: {current_sun}")
            
            # 写入新的阳光值: 9876（使用多级指针方法）
            new_sun = 9876
            process.memory.write_int_pointer(base_address, offsets, new_sun)
            print(f"已将阳光值修改为: {new_sun}")
            
            # 验证修改是否成功（使用多级指针方法）
            updated_sun = process.memory.read_int_pointer(base_address, offsets)
            print(f"修改后阳光值: {updated_sun}")
            
            if updated_sun == new_sun:
                print("阳光值修改成功！")
            else:
                print("阳光值修改失败！")
                
        except Exception as e:
            print(f"操作失败: {e}")

# PlantsVsZombies 阳光增加1000点 Hook 示例（使用汇编指令）
def hook_sun_increase_asm():
    print("\n=== PlantsVsZombies 阳光增加1000点 Hook 示例（使用汇编指令） ===")
    
    # 获取进程 ID
    process_name = "PlantsVsZombies.exe"
    pid = Process.get_process_id_by_name(process_name)
    
    if not pid:
        print(f"未找到进程 {process_name}")
        return
    
    print(f"找到进程 {process_name}，PID: {pid}")
    
    with Process(pid) as process:
        try:
            # 获取 PlantsVsZombies.exe 模块基地址
            module_base = process.get_module_base_address("PlantsVsZombies.exe")
            if not module_base:
                print("未找到 PlantsVsZombies.exe 模块")
                return
            
            print(f"模块基地址: 0x{module_base:X}")
            
            # 目标地址: PlantsVsZombies.exe+30A11
            target_address = module_base + 0x30A11
            print(f"目标 Hook 地址: 0x{target_address:X}")
            
            # 直接使用汇编指令
            # 固定增加1000点阳光
            assembly_code = [
                "mov ecx, 1000"
            ]
            
            # 使用 install_hook_asm 方法
            with process.install_hook_asm(target_address, assembly_code, original_code_length=6) as hook:
                print("Hook 安装成功！")
                print("现在捡到阳光后，阳光会增加1000点！")
                
                # 等待用户输入
                input("按 Enter 键移除 Hook...")
            
            print("Hook 已移除")
            
        except Exception as e:
            print(f"操作失败: {e}")

# PlantsVsZombies 阳光增加1000点 Hook 示例（使用十六进制字符串）
def hook_sun_increase_hex():
    print("\n=== PlantsVsZombies 阳光增加1000点 Hook 示例（使用十六进制字符串） ===")
    
    # 获取进程 ID
    process_name = "PlantsVsZombies.exe"
    pid = Process.get_process_id_by_name(process_name)
    
    if not pid:
        print(f"未找到进程 {process_name}")
        return
    
    print(f"找到进程 {process_name}，PID: {pid}")
    
    with Process(pid) as process:
        try:
            # 获取 PlantsVsZombies.exe 模块基地址
            module_base = process.get_module_base_address("PlantsVsZombies.exe")
            if not module_base:
                print("未找到 PlantsVsZombies.exe 模块")
                return
            
            print(f"模块基地址: 0x{module_base:X}")
            
            # 目标地址: PlantsVsZombies.exe+30A11
            target_address = module_base + 0x30A11
            print(f"目标 Hook 地址: 0x{target_address:X}")
            
            # 定义 hook 代码：固定增加1000点阳光
            # mov ecx, 1000
            # 使用十六进制字符串，可读性更好
            hook_code = "B9 E8 03 00 00"
            
            # 使用新的 install_hook API
            with process.install_hook(target_address, hook_code, original_code_length=6) as hook:
                print("Hook 安装成功！")
                print("现在捡到阳光后，阳光会增加1000点！")
                
                # 等待用户输入
                input("按 Enter 键移除 Hook...")
            
            print("Hook 已移除")
            
        except Exception as e:
            print(f"操作失败: {e}")

# PlantsVsZombies NOP 掉扣减阳光指令的示例
def nop_sun_decrease():
    print("\n=== PlantsVsZombies NOP 掉扣减阳光指令（阳光不减少） ===")
    
    # 获取进程 ID
    process_name = "PlantsVsZombies.exe"
    pid = Process.get_process_id_by_name(process_name)
    
    if not pid:
        print(f"未找到进程 {process_name}")
        return
    
    print(f"找到进程 {process_name}，PID: {pid}")
    
    with Process(pid) as process:
        try:
            # 获取 PlantsVsZombies.exe 模块基地址
            module_base = process.get_module_base_address("PlantsVsZombies.exe")
            if not module_base:
                print("未找到 PlantsVsZombies.exe 模块")
                return
            
            print(f"模块基地址: 0x{module_base:X}")
            
            # 目标地址: PlantsVsZombies.exe+1BA74
            target_address = module_base + 0x1BA74
            print(f"目标 NOP 地址: 0x{target_address:X}")
            
            # 使用新的 nop_instruction 方法
            original_bytes = process.nop_instruction(target_address, 2)
            print(f"原始指令: {original_bytes.hex()} (sub esi,ebx)")
            print("NOP 指令写入成功！")
            print("现在购买植物时，阳光不会减少！")
            
            # 等待用户输入
            input("按 Enter 键恢复原始指令...")
            
            # 恢复原始指令
            process.inject_assembly(target_address, original_bytes)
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
    while True:
        show_menu()
        choice = input("请输入您的选择: ")
        
        if choice == "1":
            modify_sun()
        elif choice == "2":
            hook_sun_increase_asm()
        elif choice == "3":
            hook_sun_increase_hex()
        elif choice == "4":
            nop_sun_decrease()
        elif choice == "0":
            print("谢谢使用，再见！")
            break
        else:
            print("无效的选择，请重新输入！")
        
        input("\n按 Enter 键返回菜单...")

if __name__ == "__main__":
    main()
