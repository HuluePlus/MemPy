import sys
import ctypes
import signal

# 尝试导入 win32gui，如果失败则提示用户安装
try:
    import win32gui
    import win32api
    import win32con
except ImportError:
    print("错误：缺少 win32gui 模块，请安装 pywin32 库")
    print("安装命令：pip install pywin32")
    sys.exit(1)

# 尝试导入 PyQt5，如果失败则提示用户安装
try:
    from PyQt5.QtWidgets import QApplication, QWidget
    from PyQt5.QtCore import Qt, QTimer, QEvent, QObject, pyqtSignal
    from PyQt5.QtGui import QPainter, QColor, QFont
except ImportError:
    print("错误：缺少 PyQt5 模块，请安装 PyQt5 库")
    print("安装命令：pip install PyQt5")
    sys.exit(1)

# Windows API 常量
WS_EX_TRANSPARENT = 0x20
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x80
GWL_EXSTYLE = -20
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020

user32 = ctypes.windll.user32

# 全局键盘钩子类
class KeyboardHook(QObject):
    key_pressed = pyqtSignal(int)  # 发送按键码
    
    def __init__(self):
        super().__init__()
        self.hook_id = None
        # 定义回调函数类型
        self.HOOKPROC = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))
        # 创建回调函数
        self.callback = self.HOOKPROC(self._keyboard_callback)
    
    def _keyboard_callback(self, nCode, wParam, lParam):
        if nCode >= 0 and wParam == win32con.WM_KEYDOWN:
            # 定义 KBDLLHOOKSTRUCT 结构体
            class KBDLLHOOKSTRUCT(ctypes.Structure):
                _fields_ = [
                    ('vkCode', ctypes.c_int),
                    ('scanCode', ctypes.c_int),
                    ('flags', ctypes.c_int),
                    ('time', ctypes.c_int),
                    ('dwExtraInfo', ctypes.c_void_p)
                ]
            # 解析 lParam 指向的结构体
            kbd_struct = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            vk_code = kbd_struct.vkCode
            self.key_pressed.emit(vk_code)
        return ctypes.windll.user32.CallNextHookEx(self.hook_id, nCode, wParam, lParam)
    
    def start(self):
        # 设置全局键盘钩子
        hModule = win32api.GetModuleHandle(None)
        self.hook_id = ctypes.windll.user32.SetWindowsHookExA(
            win32con.WH_KEYBOARD_LL,
            self.callback,
            ctypes.c_void_p(hModule),
            0
        )
    
    def stop(self):
        # 移除键盘钩子
        if self.hook_id:
            ctypes.windll.user32.UnhookWindowsHookEx(self.hook_id)
            self.hook_id = None

# 全局鼠标钩子类
class MouseHook(QObject):
    mouse_event = pyqtSignal(int, int, int)  # 发送事件类型, x, y
    
    def __init__(self):
        super().__init__()
        self.hook_id = None
        # 定义回调函数类型
        self.HOOKPROC = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))
        # 创建回调函数
        self.callback = self.HOOKPROC(self._mouse_callback)
    
    def _mouse_callback(self, nCode, wParam, lParam):
        if nCode >= 0:
            # 定义 MSLLHOOKSTRUCT 结构体
            class MSLLHOOKSTRUCT(ctypes.Structure):
                _fields_ = [
                    ('pt', ctypes.wintypes.POINT),
                    ('mouseData', ctypes.c_uint32),
                    ('flags', ctypes.c_uint32),
                    ('time', ctypes.c_uint32),
                    ('dwExtraInfo', ctypes.c_void_p)
                ]
            # 解析 lParam 指向的结构体
            ms_struct = ctypes.cast(lParam, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
            x = ms_struct.pt.x
            y = ms_struct.pt.y
            self.mouse_event.emit(wParam, x, y)
        return ctypes.windll.user32.CallNextHookEx(self.hook_id, nCode, wParam, lParam)
    
    def start(self):
        # 设置全局鼠标钩子
        hModule = win32api.GetModuleHandle(None)
        self.hook_id = ctypes.windll.user32.SetWindowsHookExA(
            win32con.WH_MOUSE_LL,
            self.callback,
            ctypes.c_void_p(hModule),
            0
        )
    
    def stop(self):
        # 移除鼠标钩子
        if self.hook_id:
            ctypes.windll.user32.UnhookWindowsHookEx(self.hook_id)
            self.hook_id = None

class Vector2D:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class RgbaColor:
    def __init__(self, r, g, b, a=255):
        self.r = r
        self.g = g
        self.b = b
        self.a = a

class DrawText:
    def __init__(self, position: Vector2D, text: str, color: RgbaColor, font_size: int):
        self.position = position
        self.text = text
        self.color = color
        self.font_size = font_size

class MenuItem:
    def __init__(self, name, hotkey, enabled=False, callback=None, is_trigger=False):
        self.name = name
        self.hotkey = hotkey
        self.enabled = enabled
        self.callback = callback
        self.is_trigger = is_trigger  # 是否为触发式功能（非开关）
        self.trigger_active = False   # 触发状态（用于视觉反馈）
        self.trigger_timer = None     # 触发计时器

class GameMenu:
    def __init__(self):
        self.items = []
    
    def add_item(self, name, hotkey, enabled=False, callback=None, is_trigger=False):
        """添加菜单项"""
        item = MenuItem(name, hotkey, enabled, callback, is_trigger)
        self.items.append(item)
        return item
    
    def toggle_item(self, index):
        """切换菜单项状态或触发功能"""
        if 0 <= index < len(self.items):
            item = self.items[index]
            
            # 如果是触发式功能，执行触发逻辑
            if item.is_trigger:
                self._trigger_item(item)
            else:
                # 开关式功能，切换状态
                item.enabled = not item.enabled
                if item.callback:
                    item.callback(item.enabled)
    
    def _trigger_item(self, item):
        """触发菜单项功能"""
        # 设置触发状态为激活（变红）
        item.trigger_active = True
        
        # 执行回调函数
        if item.callback:
            item.callback()
        
        # 使用 QTimer 在 300ms 后恢复状态
        from PyQt5.QtCore import QTimer
        if item.trigger_timer:
            item.trigger_timer.stop()
        item.trigger_timer = QTimer()
        item.trigger_timer.setSingleShot(True)
        item.trigger_timer.timeout.connect(lambda: setattr(item, 'trigger_active', False))
        item.trigger_timer.start(300)  # 300ms 后恢复
    
    def get_draw_objects(self, x=20, y=100, font_size=12, line_height=18, padding=5):
        """获取绘制对象列表"""
        objects = []
        current_y = y + padding  # 添加顶部padding
        for i, item in enumerate(self.items):
            # 触发式功能显示不同的标记
            if item.is_trigger:
                text = f"[{item.hotkey}] {item.name}"
            else:
                text = f"[{item.hotkey}] {item.name} {'✓' if item.enabled else '✗'}"
            
            # 颜色逻辑：触发式功能在触发时变红，开关式功能在启用时变红
            if item.is_trigger:
                color = RgbaColor(255, 0, 0, 255) if item.trigger_active else RgbaColor(255, 255, 255, 255)
            else:
                color = RgbaColor(255, 0, 0, 255) if item.enabled else RgbaColor(255, 255, 255, 255)
            
            # 调整位置，使其与背景对齐
            adjusted_y = int(current_y + font_size * 0.8)  # 调整垂直位置，使其在背景中垂直居中，并转换为整数
            objects.append(DrawText(Vector2D(x + padding, adjusted_y), text, color, font_size))  # 添加左侧padding
            current_y += line_height
        return objects
    
    def get_hotkey_map(self):
        """获取快捷键映射"""
        hotkey_map = {}
        for i, item in enumerate(self.items):
            hotkey_map[item.hotkey] = i
        return hotkey_map

class OverlayWindow(QWidget):
    def __init__(self, target_hwnd, drawlist_callback, refresh_timeout=16, hide_when_invisible=True):
        super().__init__()
        self.target_hwnd = target_hwnd
        self.drawlist_callback = drawlist_callback
        self.refresh_timeout = refresh_timeout
        self.hide_when_invisible = hide_when_invisible
        self.menu = GameMenu()
        self.menu_visible = False  # 菜单显示状态
        # MOD 图标相关变量
        self.mod_icon_pos = (10, 10)  # MOD 图标位置
        self.mod_icon_radius = 20  # MOD 图标半径
        self.is_dragging = False  # 是否正在拖动
        self.drag_start_pos = (0, 0)  # 拖动起始位置
        self.click_pos = (0, 0)  # 点击位置，用于判断是否为点击还是拖动
        self.has_moved = False  # 是否有移动

        # Qt 窗口标志：无边框、置顶、工具窗口
        # 移除 Qt.Tool 标志，因为它可能会影响鼠标事件的捕获
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint
        )
        # 透明背景（Qt 内部通过 DWM 实现，不需要手动分层）
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

        # 显示窗口以获取 HWND
        self.show()
        self.hwnd = int(self.winId())

        # 设置 Windows 扩展样式：穿透 + 禁止激活 + 工具窗口（不设置分层，避免冲突）
        self._set_window_style()

        # 初始位置跟随
        self.update_geometry()

        # 刷新绘制定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(refresh_timeout)

        # 位置跟随定时器
        self.pos_timer = QTimer()
        self.pos_timer.timeout.connect(self.update_geometry)
        self.pos_timer.start(50)
        
        # 初始化全局键盘钩子
        self.keyboard_hook = KeyboardHook()
        self.keyboard_hook.key_pressed.connect(self.on_key_pressed)
        self.keyboard_hook.start()
        
        # 初始化全局鼠标钩子
        self.mouse_hook = MouseHook()
        self.mouse_hook.mouse_event.connect(self.on_mouse_event)
        self.mouse_hook.start()
    
    def on_key_pressed(self, vk_code):
        """处理全局键盘事件"""
        # Insert 键（虚拟键码 45），用于切换菜单显示/隐藏
        if vk_code == 45:
            self.menu_visible = not self.menu_visible
            print(f"菜单 {'已显示' if self.menu_visible else '已隐藏'}")
            return
        
        # F1-F12 键的虚拟键码范围
        if 112 <= vk_code <= 123:
            # 只有当菜单可见时，才处理 F1-F12 键
            if self.menu_visible:
                index = vk_code - 112  # F1=112, F2=113, ..., F12=123
                self.menu.toggle_item(index)
    
    def closeEvent(self, event):
        """窗口关闭时清理"""
        self.keyboard_hook.stop()
        self.mouse_hook.stop()
        super().closeEvent(event)
    
    def on_mouse_event(self, event_type, x, y):
        """处理全局鼠标事件"""
        # 转换屏幕坐标为窗口坐标
        window_rect = win32gui.GetWindowRect(self.hwnd)
        window_x, window_y, _, _ = window_rect
        local_x = x - window_x
        local_y = y - window_y
        
        # 处理鼠标事件
        if event_type == win32con.WM_LBUTTONDOWN:
            # 鼠标左键按下，检查是否在MOD图标区域内
            if self._is_point_in_mod_icon(local_x, local_y):
                # 点击了MOD图标
                self.click_pos = (local_x, local_y)
                self.has_moved = False
                self.is_dragging = True
                self.drag_start_pos = (local_x - self.mod_icon_pos[0], local_y - self.mod_icon_pos[1])
        elif event_type == win32con.WM_MOUSEMOVE:
            # 鼠标移动，只要在拖动状态就处理
            if self.is_dragging:
                new_x = local_x - self.drag_start_pos[0]
                new_y = local_y - self.drag_start_pos[1]
                
                # 检查是否有移动
                if abs(local_x - self.click_pos[0]) > 5 or abs(local_y - self.click_pos[1]) > 5:
                    self.has_moved = True
                
                # 确保图标不会移出窗口
                window_width = self.width()
                window_height = self.height()
                icon_width = self.mod_icon_radius * 2
                
                new_x = max(0, min(new_x, window_width - icon_width))
                new_y = max(0, min(new_y, window_height - icon_width - 20))  # 减去 20 是为了给提示文字留空间
                
                # 更新图标位置
                self.mod_icon_pos = (new_x, new_y)
                # 触发重绘
                self.update()
        elif event_type == win32con.WM_LBUTTONUP:
            # 鼠标左键释放，只要在拖动状态就处理
            if self.is_dragging:
                # 如果没有移动，则认为是点击
                if not self.has_moved:
                    # 切换菜单显示/隐藏
                    self.menu_visible = not self.menu_visible
                    print(f"菜单 {'已显示' if self.menu_visible else '已隐藏'}")
                    # 触发重绘
                    self.update()
                
                # 重置状态
                self.is_dragging = False
                self.has_moved = False
    
    def get_menu(self):
        """获取菜单对象"""
        return self.menu

    def _set_window_style(self):
        """设置 Windows 扩展样式：穿透 + 禁止激活 + 工具窗口
        保持 WS_EX_TRANSPARENT 样式，让鼠标事件能够透传
        """
        current_style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
        # 保持 WS_EX_TRANSPARENT，确保鼠标事件能够透传
        new_style = current_style | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
        user32.SetWindowLongW(self.hwnd, GWL_EXSTYLE, new_style)
        user32.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED)

    def update_geometry(self):
        """跟随目标窗口位置和大小，并检查窗口是否在最前面"""
        if not self.target_hwnd:
            return
        
        # 检查目标窗口是否被其他窗口遮挡
        is_visible = self._is_target_window_visible()
        
        # 如果设置了 hide_when_invisible 且窗口不可见，则隐藏覆盖层
        if self.hide_when_invisible and not is_visible:
            self.hide()
            return
        
        rect = win32gui.GetWindowRect(self.target_hwnd)
        x, y, right, bottom = rect
        w, h = right - x, bottom - y
        # 防止无效尺寸
        if w > 0 and h > 0:
            self.setGeometry(x, y, w, h)
            self.show()
    
    def _is_target_window_visible(self):
        """检查目标窗口是否在最前面且可见"""
        if not self.target_hwnd:
            return False
        
        # 检查窗口是否可见
        if not win32gui.IsWindowVisible(self.target_hwnd):
            return False
        
        # 检查窗口是否被最小化
        if win32gui.IsIconic(self.target_hwnd):
            return False
        
        # 获取当前最前面的窗口
        foreground_hwnd = win32gui.GetForegroundWindow()
        
        # 如果目标窗口不是最前面的窗口，检查它是否被其他窗口遮挡
        if foreground_hwnd != self.target_hwnd:
            # 获取目标窗口的矩形区域
            target_rect = win32gui.GetWindowRect(self.target_hwnd)
            
            # 检查是否有其他窗口遮挡目标窗口
            # 通过枚举所有窗口来检查
            def callback(hwnd, extra):
                if hwnd == self.target_hwnd:
                    return True
                if not win32gui.IsWindowVisible(hwnd):
                    return True
                if win32gui.IsIconic(hwnd):
                    return True
                
                # 获取窗口矩形
                try:
                    rect = win32gui.GetWindowRect(hwnd)
                    # 如果这个窗口与目标窗口重叠且在最前面
                    if self._rects_overlap(target_rect, rect):
                        # 检查z-order，如果这个窗口在目标窗口上面
                        if self._is_window_above(hwnd, self.target_hwnd):
                            extra[0] = True
                            return False
                except:
                    pass
                return True
            
            is_covered = [False]
            try:
                win32gui.EnumWindows(callback, is_covered)
            except:
                pass
            
            if is_covered[0]:
                return False
        
        return True
    
    def _rects_overlap(self, rect1, rect2):
        """检查两个矩形是否重叠"""
        x1, y1, x2, y2 = rect1
        x3, y3, x4, y4 = rect2
        
        # 检查是否重叠
        return not (x2 <= x3 or x4 <= x1 or y2 <= y3 or y4 <= y1)
    
    def _is_window_above(self, hwnd1, hwnd2):
        """检查hwnd1是否在hwnd2的上面（z-order更高）"""
        # 使用GetWindow函数来检查z-order
        current = win32gui.GetTopWindow(None)
        found_hwnd2 = False
        
        while current:
            if current == hwnd2:
                found_hwnd2 = True
            if current == hwnd1:
                return not found_hwnd2
            current = win32gui.GetWindow(current, win32con.GW_HWNDNEXT)
        
        return False

    def paintEvent(self, event):
        """绘制文字（透明背景）"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制自定义内容
        if self.drawlist_callback:
            objects = self.drawlist_callback()
            for obj in objects:
                if isinstance(obj, DrawText):
                    painter.setPen(QColor(obj.color.r, obj.color.g, obj.color.b, obj.color.a))
                    font = QFont("Arial", obj.font_size)
                    painter.setFont(font)
                    painter.drawText(obj.position.x, obj.position.y, obj.text)
        
        # 绘制悬浮的 MOD 圆形图标（左上角）
        self._draw_mod_icon(painter)
        
        # 只有当菜单可见时，才绘制功能菜单
        if self.menu_visible:
            # 计算菜单位置，在 MOD 图标的正下方
            mod_x, mod_y = self.mod_icon_pos
            menu_x = mod_x
            menu_y = mod_y + self.mod_icon_radius * 2 + 10  # 10 是间距
            
            # 设置padding值
            padding = 5
            
            # 获取菜单对象
            menu_objects = self.menu.get_draw_objects(x=menu_x, y=menu_y, padding=padding)
            
            if menu_objects:
                # 计算菜单背景大小
                max_width = 200  # 固定宽度
                line_height = 18  # 行高
                height = len(menu_objects) * line_height + padding * 2  # 计算总高度，包括上下padding
                
                # 绘制半透明背景
                painter.setBrush(QColor(0, 0, 0, 180))  # 黑色半透明背景
                painter.setPen(QColor(255, 255, 255, 200))  # 白色边框
                painter.drawRect(menu_x - 5, menu_y - 5, max_width + 10, height + 10)
            
            # 绘制菜单项
            for obj in menu_objects:
                if isinstance(obj, DrawText):
                    painter.setPen(QColor(obj.color.r, obj.color.g, obj.color.b, obj.color.a))
                    font = QFont("Arial", obj.font_size)
                    painter.setFont(font)
                    painter.drawText(obj.position.x, obj.position.y, obj.text)
        
        painter.end()
    
    def _draw_mod_icon(self, painter):
        """绘制悬浮的 MOD 圆形图标"""
        # 使用可拖动的位置
        x, y = self.mod_icon_pos
        radius = self.mod_icon_radius
        
        # 绘制圆形背景
        painter.setBrush(QColor(0, 100, 255, 200))
        painter.setPen(QColor(255, 255, 255, 255))
        painter.drawEllipse(x, y, radius * 2, radius * 2)
        
        # 绘制文字
        painter.setPen(QColor(255, 255, 255, 255))
        font = QFont("Arial", 12, QFont.Bold)
        painter.setFont(font)
        painter.drawText(x, y, radius * 2, radius * 2, Qt.AlignCenter, "MOD")
        
        # 绘制提示文字
        painter.setFont(QFont("Arial", 10))
        painter.drawText(x, y + radius * 2 + 5, "按 Insert 显示菜单")
    
    def _is_point_in_menu_area(self, x, y):
        """检查点是否在菜单区域内"""
        if not self.menu_visible:
            return False
        
        mod_x, mod_y = self.mod_icon_pos
        menu_x = mod_x
        menu_y = mod_y + self.mod_icon_radius * 2 + 10
        
        # 菜单区域大小
        menu_width = 210  # 200 + 左右padding
        menu_height = len(self.menu.items) * 18 + 10 * 2 + 10  # 选项高度 + 上下padding + 额外间距
        
        # 检查点是否在菜单矩形区域内
        return (menu_x - 5 <= x <= menu_x - 5 + menu_width and 
                menu_y - 5 <= y <= menu_y - 5 + menu_height)
    
    def _is_point_in_mod_icon(self, x, y):
        """检查点是否在MOD图标区域内"""
        mod_x, mod_y = self.mod_icon_pos
        radius = self.mod_icon_radius
        center_x = mod_x + radius
        center_y = mod_y + radius
        
        # 计算鼠标到图标中心的距离
        distance = ((x - center_x) ** 2 + (y - center_y) ** 2) ** 0.5
        return distance <= radius
    
    def mousePressEvent(self, event):
        """处理鼠标按下事件"""
        mouse_x = event.x()
        mouse_y = event.y()
        
        # 检查是否点击了 MOD 图标
        if self._is_point_in_mod_icon(mouse_x, mouse_y):
            # 点击了 MOD 图标
            # 记录点击位置
            self.click_pos = (mouse_x, mouse_y)
            self.has_moved = False
            
            # 准备拖动
            self.is_dragging = True
            self.drag_start_pos = (mouse_x - self.mod_icon_pos[0], mouse_y - self.mod_icon_pos[1])
            # 处理事件，阻止透传
            event.accept()
        else:
            # 点击了其他区域，透传事件
            event.ignore()
    
    def mouseMoveEvent(self, event):
        """处理鼠标移动事件"""
        if self.is_dragging:
            # 计算新位置
            mouse_x = event.x()
            mouse_y = event.y()
            new_x = mouse_x - self.drag_start_pos[0]
            new_y = mouse_y - self.drag_start_pos[1]
            
            # 检查是否有移动
            if abs(mouse_x - self.click_pos[0]) > 5 or abs(mouse_y - self.click_pos[1]) > 5:
                self.has_moved = True
            
            # 确保图标不会移出窗口
            window_width = self.width()
            window_height = self.height()
            icon_width = self.mod_icon_radius * 2
            
            new_x = max(0, min(new_x, window_width - icon_width))
            new_y = max(0, min(new_y, window_height - icon_width - 20))  # 减去 20 是为了给提示文字留空间
            
            # 更新图标位置
            self.mod_icon_pos = (new_x, new_y)
            # 触发重绘
            self.update()
            # 处理事件，阻止透传
            event.accept()
        else:
            # 没有在拖动，透传事件
            event.ignore()
    
    def mouseReleaseEvent(self, event):
        """处理鼠标释放事件"""
        if self.is_dragging:
            # 如果没有移动，则认为是点击
            if not self.has_moved:
                # 切换菜单显示/隐藏
                self.menu_visible = not self.menu_visible
                print(f"菜单 {'已显示' if self.menu_visible else '已隐藏'}")
                # 触发重绘
                self.update()
            
            # 重置状态
            self.is_dragging = False
            self.has_moved = False
            # 处理事件，阻止透传
            event.accept()
        else:
            # 没有在拖动，透传事件
            event.ignore()

class OverlayApp:
    def __init__(self, target_window_title, drawlist_callback, refresh_timeout=16, hide_when_invisible=True):
        self.target_title = target_window_title
        self.drawlist_callback = drawlist_callback
        self.refresh_timeout = refresh_timeout
        self.hide_when_invisible = hide_when_invisible
        self.target_hwnd = None
        self.window = None
        self.menu = GameMenu()  # 预先创建菜单对象
        self.app = None

    def find_target_window(self):
        self.target_hwnd = win32gui.FindWindow(None, self.target_title)
        if not self.target_hwnd:
            print(f"错误：未找到窗口 '{self.target_title}'")
            return False
        print(f"找到目标窗口，句柄: {self.target_hwnd}")
        return True

    def get_menu(self):
        """获取菜单对象"""
        return self.menu

    def signal_handler(self, sig, frame):
        """处理 Ctrl+C 信号"""
        print("\n正在退出...")
        if self.window:
            self.window.keyboard_hook.stop()
        if self.app:
            self.app.quit()
        sys.exit(0)

    def run(self):
        if not self.find_target_window():
            return
        
        # 注册信号处理函数
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        self.app = QApplication(sys.argv)
        self.window = OverlayWindow(self.target_hwnd, self.drawlist_callback, self.refresh_timeout, self.hide_when_invisible)
        # 将预创建的菜单对象传递给窗口
        self.window.menu = self.menu
        print("覆盖层已启动，鼠标完全穿透，游戏焦点永不丢失。按 Ctrl+C 退出。")
        sys.exit(self.app.exec_())

# ---------- 使用示例 ----------
def pvz_drawing_callback():
    text = DrawText(
        position=Vector2D(50, 50),
        text="植物大战僵尸 - 辅助工具",
        color=RgbaColor(255, 255, 255, 255),
        font_size=24
    )
    return [text]

def create_pvz_overlay():
    """创建植物大战僵尸覆盖层"""
    app = OverlayApp(
        target_window_title="植物大战僵尸中文版",
        drawlist_callback=pvz_drawing_callback,
        refresh_timeout=16
    )
    
    # 启动应用
    app.run()

def create_example_overlay():
    """创建示例游戏覆盖层"""
    def example_callback():
        text = DrawText(
            position=Vector2D(50, 50),
            text="示例游戏 - 辅助工具",
            color=RgbaColor(255, 255, 255, 255),
            font_size=24
        )
        return [text]
    
    app = OverlayApp(
        target_window_title="示例游戏",
        drawlist_callback=example_callback,
        refresh_timeout=16
    )
    
    # 启动应用
    app.run()

if __name__ == "__main__":
    # 示例：如何使用框架创建覆盖层
    print("=== 覆盖层框架使用示例 ===")
    print("1. 为植物大战僵尸创建覆盖层")
    print("2. 为示例游戏创建覆盖层")
    
    # 这里只是展示框架用法，实际使用时需要根据游戏窗口标题进行修改
    # 并在创建 OverlayApp 后，通过 get_menu() 获取菜单对象，添加菜单项
    
    # 示例代码：如何添加菜单项
    """
    app = OverlayApp(
        target_window_title="游戏窗口标题",
        drawlist_callback=my_callback
    )
    
    # 获取菜单对象
    menu = app.get_menu()
    
    # 添加菜单项
    def on_infinite_sun(enabled):
        print(f"无限阳光功能 {'已启用' if enabled else '已禁用'}")
    
    menu.add_item("无限阳光", "F1", False, on_infinite_sun)
    menu.add_item("无限金钱", "F2", False)
    menu.add_item("无冷却时间", "F3", False)
    
    # 启动应用
    app.run()
    """
    
    # 运行植物大战僵尸覆盖层示例
    create_pvz_overlay()