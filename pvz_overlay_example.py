#!/usr/bin/env python3
"""
植物大战僵尸覆盖层示例

这个示例展示了如何使用 overlay.py 框架创建一个植物大战僵尸的游戏覆盖层
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from overlay import OverlayApp, RgbaColor, Vector2D, DrawText
from process import Process

def pvz_drawing_callback():
    """绘制回调函数"""
    objects = []
    
    # 绘制标题
    title = DrawText(
        position=Vector2D(200, 21),
        text="植物大战僵尸 - 辅助工具",
        color=RgbaColor(255, 0, 0, 255),
        font_size=20
    )
    objects.append(title)
    
    # # 绘制版本信息
    # version = DrawText(
    #     position=Vector2D(50, 80),
    #     text="版本: 1.0.0",
    #     color=RgbaColor(200, 200, 200, 200),
    #     font_size=14
    # )
    # objects.append(version)
    
    return objects

def add_sun_1000():
    """增加1000阳光"""
    try:
        # 获取进程 ID
        process_name = "PlantsVsZombies.exe"
        pid = Process.get_process_id_by_name(process_name)
        
        if not pid:
            print(f"未找到进程 {process_name}")
            return
        
        with Process(pid) as process:
            # 获取 PlantsVsZombies.exe 模块基地址
            module_base = process.get_module_base_address("PlantsVsZombies.exe")
            if not module_base:
                print("未找到 PlantsVsZombies.exe 模块")
                return
            
            # 基地址: PlantsVsZombies.exe+2A9EC0
            base_address = module_base + 0x2A9EC0
            # 多级偏移: +768, +5560
            offsets = [0x768, 0x5560]
            
            # 读取当前阳光值
            current_sun = process.memory.read_int_pointer(base_address, offsets)
            print(f"当前阳光值: {current_sun}")
            
            # 增加1000阳光
            new_sun = current_sun + 1000
            process.memory.write_int_pointer(base_address, offsets, new_sun)
            print(f"已增加1000阳光，新的阳光值: {new_sun}")
            
    except Exception as e:
        print(f"增加阳光失败: {e}")

def on_add_sun():
    """增加1000阳光功能回调（触发式）"""
    print("触发增加1000阳光功能")
    # 执行增加阳光
    add_sun_1000()

def on_infinite_money(enabled):
    """无限金钱功能回调"""
    print(f"无限金钱功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def on_no_cooldown(enabled):
    """无冷却时间功能回调"""
    print(f"无冷却时间功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def on_auto_collect_sun(enabled):
    """自动收集阳光功能回调"""
    print(f"自动收集阳光功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def on_one_click_plant(enabled):
    """一键种植功能回调"""
    print(f"一键种植功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def on_kill_zombies(enabled):
    """秒杀僵尸功能回调"""
    print(f"秒杀僵尸功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def on_unlock_plants(enabled):
    """解锁所有植物功能回调"""
    print(f"解锁所有植物功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def on_auto_water(enabled):
    """自动浇水功能回调"""
    print(f"自动浇水功能 {'已启用' if enabled else '已禁用'}")
    # 这里可以添加实际的游戏修改代码

def create_pvz_overlay():
    """创建植物大战僵尸覆盖层"""
    # 创建覆盖层应用
    app = OverlayApp(
        target_window_title="植物大战僵尸中文版",
        drawlist_callback=pvz_drawing_callback,
        refresh_timeout=16
    )
    
    # 获取菜单对象并添加菜单项
    menu = app.get_menu()
    # 增加1000阳光是触发式功能（不是开关），is_trigger=True
    menu.add_item("增加1000阳光", "F1", False, on_add_sun, is_trigger=True)
    menu.add_item("无限金钱", "F2", False, on_infinite_money)
    menu.add_item("无冷却时间", "F3", False, on_no_cooldown)
    menu.add_item("自动收集阳光", "F4", False, on_auto_collect_sun)
    menu.add_item("一键种植", "F5", False, on_one_click_plant)
    menu.add_item("秒杀僵尸", "F6", False, on_kill_zombies)
    menu.add_item("解锁所有植物", "F7", False, on_unlock_plants)
    menu.add_item("自动浇水", "F8", False, on_auto_water)
    
    # 启动应用
    app.run()

if __name__ == "__main__":
    print("植物大战僵尸覆盖层启动中...")
    print("请确保游戏窗口已打开（标题：植物大战僵尸中文版）")
    print("按 F1-F8 键切换对应功能")
    print("按 Ctrl+C 退出")
    print()
    
    create_pvz_overlay()
