import pygame as pg
import random

# 初始化pygame
pg.init()

# 游戏画面
CELL_SIZE = 40      # 方块边长（像素）
COLS = 10           # 列数
ROWS = 20           # 行数
SIDEBAR_WIDTH = 200 # 边栏宽度（像素）

# 窗口总宽度和高度
WIDTH = COLS*CELL_SIZE + SIDEBAR_WIDTH
HEIGHT = ROWS*CELL_SIZE

# 颜色
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
WHITE = (255, 255, 255)

# 定义SHAPES（形状矩阵）和对应的COLORS
SHAPES = [
    [[1, 1, 1, 1]], # 长条形
    [[1, 1], 
     [1, 1]],       # 正方形
    [[1, 1, 1], 
     [0, 1, 0]],    # T形
    [[1, 0, 0],
     [1, 1, 1]],    # L形
    [[0, 0, 1],
     [1, 1, 1]],    # J形    
    [[1, 1, 0],
     [0, 1, 1]],    # Z形
    [[0, 1, 1],
     [1, 1, 0]]     # S形
]
COLORS = [
    (232, 168, 156),   # 淡珊瑚粉 
    (238, 193, 150),   # 杏桃橙   
    (174, 196, 186),   # 青瓷灰绿
    (196, 218, 168),   # 嫩芽黄绿
    (220, 170, 186),   # 豆沙玫瑰
    (154, 207, 214),   # 湖水青
    (206, 172, 210)    # 淡丁香紫
]

# 下落时间间隔(ms)
fall_speed = 500

# 函数_画网格
def draw_grid():
    
    # 填充背景色
    window.fill(BLACK)

    # 竖线
    for x in range(0, COLS * CELL_SIZE + 1, CELL_SIZE):
        pg.draw.line(window, GRAY, (x, 0), (x, ROWS * CELL_SIZE))
    
    # 横线
    for y in range(0, ROWS * CELL_SIZE + 1, CELL_SIZE):
        pg.draw.line(window, GRAY, (0, y), (COLS * CELL_SIZE, y))

# 函数_生成新形状
def spawn_piece():
    
    # 随机选一种形状
    idx = random.randint(0, len(SHAPES) - 1)
    
    # 返回形状的字典
    return {
        "shape": SHAPES[idx],  # 形状矩阵
        "color": COLORS[idx],  # 颜色
        "x": COLS // 2 - 1,    # 初始 X 坐标（居中）
        "y": 0                 # 初始 Y 坐标（顶部）
    }

# 函数_画方块
def draw_block(x, y, color):
    
    # 计算这个方块在屏幕上的像素坐标
    px = x * CELL_SIZE
    py = y * CELL_SIZE
    
    # 画实心方块
    pg.draw.rect(window, color, (px, py, CELL_SIZE, CELL_SIZE))
    
    # 画黑色边框
    pg.draw.rect(window, BLACK, (px, py, CELL_SIZE, CELL_SIZE), 2)

# 函数_在有方块的地方调用draw_block()
def draw_board():
    for y in range(ROWS):
        for x in range(COLS):
            if grid[y][x] != 0: 
                draw_block(x, y, grid[y][x])

# 计算当前方块坐标然后画出来
def draw_current_piece(piece):
    for r, row in enumerate(piece["shape"]):# r, c是方块在SHAPE内部的相对坐标
        for c, val in enumerate(row):
            if val == 1:
                # 方块的实际坐标 = 方块整体坐标 + 形状内部的相对坐标
                draw_block(piece["x"] + c, piece["y"] + r, piece["color"])

# 函数_碰撞检测
def check_collision(piece, dx=0, dy=0):
    for r, row in enumerate(piece["shape"]):
        for c, val in enumerate(row):
            if val == 1:
                nx = piece["x"] + c + dx
                ny = piece["y"] + r + dy
                
                # 撞左墙、右墙、底边
                if nx < 0 or nx >= COLS or ny >= ROWS:
                    return True
                
                # 撞到了已经固定的方块
                if ny >= 0 and grid[ny][nx] != 0:
                    return True
    return False

# 函数_满行检测和消除
def clear_rows():
    # 初始化待清除列表
    clearing_rows = []
    
    # 遍历网格寻找满行
    for y in range(ROWS):
        for cell in grid[y]:
            if cell == 0:
                break
        else:
            # 添加到待清除的列表中
            clearing_rows.append(y)    
    
    # 清除
    for rows in clearing_rows:
        del grid[rows]
        grid.insert(0, [0 for _ in range(COLS)])

# 函数_方块锁定
def lock_piece():
    global current_piece, grid
    
    # 把当前方块的所有格子，写入到 grid 网格中
    for r, row in enumerate(current_piece["shape"]):
        for c, val in enumerate(row):
            if val == 1:
                grid[current_piece["y"] + r][current_piece["x"] + c] = current_piece["color"]
    #查找清除满行
    clear_rows()
    # 再生成一个新方块
    current_piece = spawn_piece()

# 初始化grid（网格）
grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]

# 创建当前方块
current_piece = spawn_piece()

# 创建窗口
window = pg.display.set_mode((WIDTH, HEIGHT))
pg.display.set_caption("经典俄罗斯方块")

# 创建时钟对象
clock = pg.time.Clock()

# 初始化下落计时器
fall_time = 0

# 设置按键重复
pg.key.set_repeat(150, 80)
# 主循环
isRunning = True
while isRunning:

    # 设置帧率
    clock.tick(60)

    # 处理事件
    for ev in pg.event.get():
        # 退出事件
        if ev.type == pg.QUIT:
            isRunning = False
            break
        # 小键盘操控
        elif ev.type == pg.KEYDOWN:
            # 下移
            if ev.key == pg.K_DOWN:
                if not check_collision(current_piece, dy = 1):
                    current_piece["y"] += 1
            # 左移
            if ev.key == pg.K_LEFT:
                if not check_collision(current_piece, dx = -1):
                    current_piece["x"] -= 1
            # 右移
            if ev.key == pg.K_RIGHT:
                if not check_collision(current_piece, dx = 1):
                    current_piece["x"] += 1
            # 旋转 (顺时针旋转矩阵)
            if ev.key == pg.K_UP:
                # zip(*shape[::-1]) 是 Python 里顺时针旋转矩阵的骚操作
                # 比如 [[1, 0], [1, 1]] 会变成 [[1, 1], [1, 0]]
                old_shape = current_piece["shape"]
                rotated_shape = [list(row) for row in zip(*old_shape[::-1])]
                current_piece["shape"] = rotated_shape
            
                # 如果旋转后撞墙了，需要恢复原来的形状（防止卡墙里）
                if check_collision(current_piece):
                    current_piece["shape"] = old_shape
    
    # 如果计时器达到了设定的时间间隔
    if fall_time > fall_speed:
        fall_time = 0
        # 检查往下移一格会不会撞
        if not check_collision(current_piece, dy = 1):
            current_piece["y"] += 1 # 没撞就下落一格
        else:
            lock_piece()            # 撞了就固定到网格里

    dt = clock.tick(60) # 获取两帧之间的时间间隔
    fall_time += dt               # 累加到计时器上

    window.fill(BLACK)
    draw_grid()                             # 画网格
    draw_board()                            # 画固定好的方块
    draw_current_piece(current_piece) # 画正在下落的方块

    # 窗口更新
    pg.display.update()

# 退出pygame
pg.quit()