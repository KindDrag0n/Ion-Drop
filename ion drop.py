import pygame as pg
import random
# 导入chemistry_data里的字典和函数
from chemistry_data import (
    ION_TYPES,
    get_z,
    is_precip,
    get_random_template,
    build_slots
)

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
BG_COLOR = (24, 28, 38)
GRID_COLOR = (48, 56, 70)
TEXT_COLOR = (38, 46, 58)
HUD_COLOR = (220, 226, 235)
DEAD_ROW_COLOR = (45, 38, 42)
PRECIP_BG = (78, 86, 98)
PRECIP_BORDER = (235, 240, 245)

# 字体
font_small = pg.font.Font(None, 14)
font_mid = pg.font.Font(None, 18)
font_cell = pg.font.Font(None, 15)  
font_big = pg.font.Font(None, 28)

# 下落时间间隔(ms)
FALL_SPEED = 500

# 创建窗口
window = pg.display.set_mode((WIDTH, HEIGHT))
pg.display.set_caption("Ion Drop")

# 创建时钟对象
clock = pg.time.Clock()

# 初始化
grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
ions = {}           # 元素形如 1: {"type": 101,  "cells": [...]}
dead_rows = set()
next_id = 1
isRunning = True
state = "playing"
fall_time = 0
score = 0
current_piece = None

# 函数_生成new_id(防止id重复)
def new_id():
    global next_id
    i = next_id
    next_id += 1
    return i

# 函数_画网格
def draw_grid():
    # 填充背景色
    window.fill(BG_COLOR)

    # 画网格线
    for x in range(0, COLS * CELL_SIZE + 1, CELL_SIZE):
        pg.draw.line(window, GRID_COLOR, (x, 0), (x, ROWS * CELL_SIZE))
    for y in range(0, ROWS * CELL_SIZE + 1, CELL_SIZE):
        pg.draw.line(window, GRID_COLOR, (0, y), (COLS * CELL_SIZE, y))

# 函数_画方块
def draw_block(x, y, ion_id):
    
    # 计算这个方块在屏幕上的像素坐标
    px = x * CELL_SIZE
    py = y * CELL_SIZE
    label, color = ION_TYPES[ion_id]
    pg.draw.rect(window, color, (px, py, CELL_SIZE, CELL_SIZE))
    pg.draw.rect(window, TEXT_COLOR, (px, py, CELL_SIZE, CELL_SIZE), 2)
    surf = font_cell.render(label, True, TEXT_COLOR)
    rect = surf.get_rect(center=(px + CELL_SIZE // 2, py + CELL_SIZE // 2))
    window.blit(surf, rect)

# 函数_生成新形状
def spawn_piece():
    
    # 随机选一种形状, 得到字典
    tpl = get_random_template()
    
    # 返回带初始坐标的字典
    return {
        "substance": tpl["substance"],
        "shape": tpl["shape"],
        "slots": tpl["slots"],
        "x": COLS // 2 - len(tpl["shape"][0]) // 2,
        "y": 0,
    }

# 函数_在有方块的地方调用draw_block()
def draw_board():
    for y in range(ROWS):
        for x in range(COLS):
            # 如果这一格有离子
            if grid[y][x] != 0:
                ion = ions[grid[y][x]]
                draw_block(x, y, ion["type"])

# 函数_计算当前方块坐标然后画出来
def draw_current_piece(piece):
    for r, row in enumerate(piece["shape"]):
        for c, slot in enumerate(row):
            if slot != 0:
                type_id = piece["slots"][slot]
                draw_block(piece["x"] + c, piece["y"] + r, type_id)

# 函数_碰撞检测
def check_collision(piece, dx=0, dy=0):
    for r, row in enumerate(piece["shape"]):
        for c, val in enumerate(row):
            if val != 0:
                nx = piece["x"] + c + dx
                ny = piece["y"] + r + dy
                
                # 撞左墙、右墙、底边
                if nx < 0 or nx >= COLS or ny >= ROWS:
                    return True
                
                # 撞到了已经固定的方块
                if ny >= 0 and grid[ny][nx] != 0:
                    return True
    return False

# 函数_清除离子
def remove_ion(id):
    ion = ions[id]
    # 把离子占据的所有cell清零
    for (x, y) in ion["cells"]:
        grid[y][x] = 0
    # 从ions列表中删掉待清除离子
    del ions[id]

# 函数_寻找沉淀对
def find_precip():
    pairs = []
    for y in range(ROWS):
        for x in range(COLS):
            id1 = grid[y][x]
            # 如果这一格是空的, 跳过
            if id1 == 0:
                continue
            for dx, dy in ((1, 0), (0, 1)):
                # 如果超出范围, 跳过
                if not(0 <= x + dx < COLS and 0 <= y + dy < ROWS):
                    continue
                id2 = grid[y + dy][x + dx]
                # 如果两格一样或者第二格为空, 跳过
                if id2 == id1 or id2 == 0:
                    continue
                # 如果是沉淀对
                if is_precip(ions[id1]["type"], ions[id2]["type"]):
                    pairs.append((id1, id2))
    return pairs

# 函数_消除沉淀对
def clear_precip():
    global score
    changed = False
    while True:
        pairs = find_precip()
        # 如果没有沉淀, 退出
        if not pairs:
            break
        for id1, id2 in pairs:
            # 如果离子已经不存在, 跳过
            if not(id1 in ions and id2 in ions):
                continue
            # 删除两个离子
            remove_ion(id1)
            remove_ion(id2)
            score += 100
            changed = True
    return changed

# 函数_合并相邻满行
def group_full_rows(full_rows):
    groups = []
    used = set()
    for y in full_rows:
        # 如果这一行已经合并过, 跳过
        if y in used:
            continue

        group = {y}
        used.add(y)
        changed = True

        while changed:
            changed = False
            group_iids = set()
            for gy in group:
                for x in range(COLS):
                    if grid[gy][x] != 0:
                        group_iids.add(grid[gy][x])

            for other in full_rows:
                if other in used:
                    continue
                other_iids = set()
                for x in range(COLS):
                    if grid[other][x] != 0:
                        other_iids.add(grid[other][x])

                if group_iids & other_iids:
                    group.add(other)
                    used.add(other)
                    changed = True

        groups.append(list(group))

    return groups

# 函数_满行检测和消除
def clear_rows_step():
    global score

    full_rows = [
        y for y in range(ROWS)
        if all(grid[y][x] != 0 for x in range(COLS))
    ]
    if not full_rows:
        return False

    cleared = False

    for rows in group_full_rows(full_rows):
        involved = set()
        for y in rows:
            for x in range(COLS):
                involved.add(grid[y][x])

        total_z = sum(get_z(ions[iid]["type"]) for iid in involved)

        if total_z == 0:
            for iid in involved:
                remove_ion(iid)
            score += 300 * len(rows)
            cleared = True

    return cleared

# 函数_方块锁定
def lock_piece():
    global current_piece, state

    piece = current_piece
    if piece is None:
        return

    slot_to_iid = {}

    for r, row in enumerate(piece["shape"]):
        for c, slot in enumerate(row):
            if slot == 0:
                continue

            if slot not in slot_to_iid:
                iid = new_id()
                slot_to_iid[slot] = iid
                ions[iid] = {
                    "type": piece["slots"][slot],
                    "cells": [],
                }

            iid = slot_to_iid[slot]
            x = piece["x"] + c
            y = piece["y"] + r
            ions[iid]["cells"].append((x, y))
            grid[y][x] = iid

    resolve_reactions()

    current_piece = spawn_piece()
    if current_piece is None:
        state = "gameover"
    resolve_reactions()

# 函数_下落
def ion_gravity():
    moved = True
    while moved:
        moved = False

        sorted_iids = sorted(
            ions.keys(),
            key=lambda iid: max(y for (_, y) in ions[iid]["cells"]),
            reverse=True
        )

        for iid in sorted_iids:
            if iid not in ions:
                continue

            cells = ions[iid]["cells"]
            can_down = True

            for (x, y) in cells:
                if y + 1 >= ROWS:
                    can_down = False
                    break
                below = grid[y + 1][x]
                if below != 0 and below != iid:
                    can_down = False
                    break

            if not can_down:
                continue

            for (x, y) in cells:
                grid[y][x] = 0

            new_cells = [(x, y + 1) for (x, y) in cells]
            ions[iid]["cells"] = new_cells

            for (x, y) in new_cells:
                grid[y][x] = iid

            moved = True

# 函数_执行反应
def resolve_reactions():
    while True:
        changed = False
        if clear_precip():
            changed = True
        if clear_rows_step():
            changed = True
        if changed:
            ion_gravity()
        else:
            break

# 函数_绘制信息栏
def draw_overlay():
    if state == "paused":
        surf = font_big.render("PAUSED", True, (255, 220, 120))
        window.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    elif state == "gameover":
        surf = font_big.render("GAME OVER", True, (255, 120, 120))
        window.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

# 初始化下落计时器
fall_time = 0

# 设置按键重复
pg.key.set_repeat(150, 80)

# 主循环
current_piece = spawn_piece()
if current_piece is None:
    state = "gameover"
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
            # 暂停和继续
            if ev.key == pg.K_p and state in ("playing", "paused"):
                if state == "playing":
                    state = "paused"
                else:
                    state = "playing"
            if state != "playing":
                continue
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
                old_shape = current_piece["shape"]
                rotated_shape = [list(row) for row in zip(*old_shape[::-1])]
                current_piece["shape"] = rotated_shape
            
                # 如果旋转后撞墙了，需要恢复原来的形状（防止卡墙里）
                if check_collision(current_piece):
                    current_piece["shape"] = old_shape
    
    dt = clock.tick(60) # 获取两帧之间的时间间隔
    if state == "playing":
        fall_time += dt
        # 到了设置的间隔就下落
        if fall_time >= FALL_SPEED:
            fall_time = 0
            if not check_collision(current_piece, dy=1):
                current_piece["y"] += 1
            else:
                lock_piece()



    window.fill(BG_COLOR)
    draw_grid()                             # 画网格
    draw_board()                            # 画固定好的方块
    draw_current_piece(current_piece) # 画正在下落的方块
    # 窗口更新
    pg.display.update()

# 退出pygame
pg.quit()


