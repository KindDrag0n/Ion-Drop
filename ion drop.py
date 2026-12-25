import pygame as pg
import random
# 导入chemistry_data里的字典和函数
from chemistry_data import (
    ION_TYPES,
    get_z,
    is_precip,
    get_random_template,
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
font_small = pg.font.SysFont(None, 14)
font_mid = pg.font.SysFont(None, 18)
font_cell = pg.font.Font(None, 15)  # Font(None, size) 不接收 bold 参数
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
ions = {}           # 元素形如 1: {"type": 101,  "cells": [...], "pid": 4, "precip": False}
pieces= {}          # 元素形如 4: {"substance": "Na2SO4", "ions": [1, 2, 3], "precip": False}
dead_rows = set()
next_id = 1
isRunning = True
fall_time = 0
# score = 0
current_piece = None

# 函数_生成new_id(防止id重复)oooo
def new_id():
    global next_id
    return next_id + 1

# 函数_画网格oooo
def draw_grid():
    # 填充背景色
    window.fill(BG_COLOR)

    # 画网格线
    for x in range(0, COLS * CELL_SIZE + 1, CELL_SIZE):
        pg.draw.line(window, GRID_COLOR, (x, 0), (x, ROWS * CELL_SIZE))
    for y in range(0, ROWS * CELL_SIZE + 1, CELL_SIZE):
        pg.draw.line(window, GRID_COLOR, (0, y), (COLS * CELL_SIZE, y))

# 函数_画方块oooo
def draw_block(x, y, ion_id, is_precip):
    
    # 计算这个方块在屏幕上的像素坐标
    px = x * CELL_SIZE
    py = y * CELL_SIZE
    
    # 如果这一格是沉淀，画上沉淀的颜色
    if is_precip:
        pg.draw.rect(window, PRECIP_BG, (px, py, CELL_SIZE, CELL_SIZE))
        pg.draw.rect(window, PRECIP_BORDER, (px, py, CELL_SIZE, CELL_SIZE), 2)
        surf = font_cell.render("↓", True, (245, 248, 250))
    # 如果是离子，画上相应的颜色，标上名称
    else:
        label, color = ION_TYPES[ion_id]
        pg.draw.rect(window, color, (px, py, CELL_SIZE, CELL_SIZE))
        pg.draw.rect(window, TEXT_COLOR, (px, py, CELL_SIZE, CELL_SIZE), 2)
        surf = font_cell.render(label, True, TEXT_COLOR)
    rect = surf.get_rect(center=(px + CELL_SIZE // 2, py + CELL_SIZE // 2))
    window.blit(surf, rect)

# 函数_生成新形状oooo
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

# 函数_在有方块的地方调用draw_block()oooo
def draw_board():
    for y in range(ROWS):
        for x in range(COLS):
            # 如果这一格有离子
            if grid[y][x] != 0:
                ion = ions[grid[y][x]]
                draw_block(x, y, ion["type"], ion["precip"])

# 函数_计算当前方块坐标然后画出来oooo
def draw_current_piece(piece):
    for r, row in enumerate(piece["shape"]):
        for c, slot in enumerate(row):
            if slot != 0:
                type_id = piece["slots"][slot]
                draw_block(piece["x"] + c, piece["y"] + r, type_id, False)

# 函数_碰撞检测oooo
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

# 函数_清除离子oooo
def remove_ion(iid):
    ion = ions[iid]
    # 把离子占据的所有cell清零
    for (x, y) in ion["cells"]:
        grid[y][x] = 0

    pid = ion["pid"]
    # 如果待清除离子所属piece在pieces列表里
    if pid in pieces:
        # 如果待清除离子还在所属piece的离子列表里
        if iid in pieces[pid]["ions"]:
            # 从piece的离子列表中删掉待清除离子
            pieces[pid]["ions"].remove(iid)
        # 如果原来的piece已经空了
        if not pieces[pid]["ions"]:
            # 删掉这个空piece
            del pieces[pid]
    # 从ions列表中删掉待清除离子
    del ions[iid]

# 函数_寻找沉淀对oooo
def form_precip():
    formed = False
    while True:
        formed_one = False

        for y in range(ROWS):
            # 如果形成了沉淀，从头开始重新扫描
            if formed_one:
                break

            for x in range(COLS):
                iid1 = grid[y][x]
                # 如果这格是空的或是沉淀, 跳过
                if iid1 == 0 or ions[iid1]["precip"]:
                    continue

                # 扫描这格周围的格子
                for dx, dy in ((1, 0), (0, 1)):
                    nx = x + dx
                    ny = y + dy
                    # 如果超出范围, 跳过
                    if not (0 <= nx < COLS and 0 <= ny < ROWS):
                        continue

                    iid2 = grid[ny][nx]
                    # 如果第二个格子是空的, 或是沉淀, 或和第一个一样, 跳过
                    if iid2 == 0:
                        continue
                    if iid2 == iid1:
                        continue
                    if ions[iid2]["precip"]:
                        continue
                    
                    # 如果不能形成沉淀, 跳过
                    if not is_precip(ions[iid1]["type"], ions[iid2]["type"]):
                        continue

                    # 找到一对，立即形成沉淀
                    for iid in (iid1, iid2):
                        pid = ions[iid]["pid"]
                        if pid in pieces:
                            # 从原来的piece中删除待沉淀离子
                            if iid in pieces[pid]["ions"]:
                                pieces[pid]["ions"].remove(iid)
                            
                            if not pieces[pid]["ions"]:
                                del pieces[pid]
                    # 添加新的沉淀块
                    new_pid = new_id()
                    pieces[new_pid] = {
                        "substance": "precipitate",
                        "ions": [iid1, iid2],
                        "precip": True,
                    }
                    # 更新所属块和沉淀状态
                    for iid in (iid1, iid2):
                        ions[iid]["pid"] = new_pid
                        ions[iid]["precip"] = True

                    formed = True
                    formed_one = True
                    break

                if formed_one:
                    break

        # 扫描整个网格都没沉淀, 结束扫描
        if not formed_one:
            break

    return formed

# 函数_合并相邻满行oooo
def group_full_rows(full_rows):
    groups = []
    used = set()

    for y in full_rows:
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

# 函数_满行检测和消除oooo
def clear_rows_step():
    cleared = False

    # 全沉淀满行：无条件消除
    for y in range(ROWS):
        if all(
            grid[y][x] != 0 and ions[grid[y][x]]["precip"]
            for x in range(COLS)
        ):
            involved = {grid[y][x] for x in range(COLS)}
            for iid in involved:
                remove_ion(iid)
            cleared = True

    # 普通满行：按共享离子分组，电荷中和才消除
    full_rows = []
    for y in range(ROWS):
        if all(grid[y][x] != 0 for x in range(COLS)):
            if not all(ions[grid[y][x]]["precip"] for x in range(COLS)):
                full_rows.append(y)

    if not full_rows:
        return cleared

    for rows in group_full_rows(full_rows):
        involved = set()
        for y in rows:
            for x in range(COLS):
                iid = grid[y][x]
                if not ions[iid]["precip"]:
                    involved.add(iid)

        total_z = sum(get_z(ions[iid]["type"]) for iid in involved)

        if total_z == 0:
            for iid in involved:
                remove_ion(iid)
            cleared = True

    return cleared

# 函数_方块锁定oooo
def lock_piece():
    global current_piece, state

    piece = current_piece
    if piece is None:
        return

    pid = new_id()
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
                    "pid": pid,
                    "precip": False,
                }

            iid = slot_to_iid[slot]
            x = piece["x"] + c
            y = piece["y"] + r
            ions[iid]["cells"].append((x, y))
            grid[y][x] = iid

    pieces[pid] = {
        "substance": piece["substance"],
        "ions": list(slot_to_iid.values()),
        "precip": False,
    }

    resolve_reactions()

    current_piece = spawn_piece()
    if current_piece is None:
        state = "gameover"

# 函数_执行反应0000
def resolve_reactions():
    while True:
        changed = False
        if form_precip():
            changed = True
        if clear_rows_step():
            changed = True
        if changed:
            ion_gravity()
        else:
            break

# 函数_下落
def ion_gravity():
    """按离子整体下落：多格离子不拆，同一物质的不同离子可分开落"""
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
    
    # 如果计时器达到了设定的时间间隔
    if fall_time > FALL_SPEED:
        fall_time = 0
        # 检查往下移一格会不会撞
        if not check_collision(current_piece, dy = 1):
            current_piece["y"] += 1 # 没撞就下落一格
        else:
            lock_piece()            # 撞了就固定到网格里

    dt = clock.tick(60) # 获取两帧之间的时间间隔
    fall_time += dt               # 累加到计时器上

    window.fill(BG_COLOR)
    draw_grid()                             # 画网格
    draw_board()                            # 画固定好的方块
    draw_current_piece(current_piece) # 画正在下落的方块
    # 窗口更新
    pg.display.update()

# 退出pygame
pg.quit()


