import random
# 所有离子
## ion_id第一位表示电荷数
ION_TYPES = {
# ion_type=label========RGB       
## 阳离子
### +1    
    101: ("Na+",  (232, 168, 156)),
    102: ("Ag+",  (238, 193, 150)),
### +2
    201: ("Ca2+", (206, 172, 210)),
    202: ("Mg2+", (182, 176, 218)),
## 阴离子
### -1
    -101: ("Cl-",  (162, 212, 194)),
    -102: ("NO3-", (196, 218, 168)),
### -2
    -201: ("SO42-",  (156, 188, 218)),
    -202: ("CO32-",  (154, 207, 214))
}

# 所有非沉淀物质(可以用spwan_piece()生成在顶端的)
SUBSTANCES = {
    # 物质=======阳=====阴
    "Na2SO4":   (101, -201),
    "Na2CO3":   (101, -202),
    "NaCl":     (101, -101),
    "CaCl2":    (201, -101), 
    "Ca(NO3)2": (201, -102),   
    "MgCl2":    (202, -101),
    "MgSO4":    (202, -201),
    "Mg(NO3)2": (202, -102),
    "AgNO3":    (102, -102)
}
# 函数_得到离子的电荷数
def get_z(ion_type):
    if ion_type > 0:
        return ion_type//100
    else:
        return -(abs(ion_type)//100)

# 形状和离子分布
SHAPES = {
    # 形如Na2SO4
    "211": [
        # 长条形
        [[1, 1, 2, 3]],
        [[2, 1, 1, 3]],
        [[2, 3, 1, 1]],
        # 正方形
        [[1, 1], 
         [2, 3]],
        [[2, 3], 
         [1, 1]],
        [[1, 2], 
         [1, 3]],
        [[2, 1], 
         [3, 1]],
        # T形
        [[1, 1, 2], 
         [0, 3, 0]],
        [[2, 1, 1], 
         [0, 3, 0]],
        [[2, 1, 3], 
         [0, 1, 0]],
        # L形
        [[1, 0, 0], 
         [1, 2, 3]],
        [[2, 0, 0],
         [1, 1, 3]],
        [[2, 0, 0], 
         [3, 1, 1]],
        # J形
        [[0, 0, 1], 
         [2, 3, 1]],
        [[0, 0, 2], 
         [1, 1, 3]],
        [[0, 0, 2], 
         [3, 1, 1]],
        # S形
        [[0, 1, 1], 
         [2, 3, 0]],
        [[0, 1, 2], 
         [3, 1, 0]],
        [[0, 2, 3], 
         [1, 1, 0]],
        # Z形
        [[1, 1, 0], 
         [0, 2, 3]],
        [[2, 1, 0], 
         [0, 1, 3]],
        [[2, 3, 0], 
         [0, 1, 1]]
    ],
    # 形如MgSO4
    "22": [
        # 长条形
        [[1, 1, 2, 2]],
        # 正方形
        [[1, 1], 
         [2, 2]],
        [[1, 2], 
         [1, 2]],
        # L形
        [[1, 0, 0], 
         [1, 2, 2]],
        [[2, 0, 0], 
         [2, 1, 1]],
        # J形
        [[0, 1, 1], 
         [2, 2, 0]],
        [[1, 1, 0], 
         [0, 2, 2]],
        # S形
        [[0, 1, 1], 
         [2, 2, 0]],
        # Z形
        [[1, 1, 0], 
         [0, 2, 2]]
    ],
    # 形如NaCl
    "1111": [
        # 长条形
        [[1, 2, 3, 4]],
        [[1, 3, 2, 4]],
        [[4, 2, 3, 1]],
        [[3, 4, 1, 2]],
        # 正方形
        [[1, 2], 
         [4, 3]],
        [[4, 3], 
         [1, 2]],
        [[1, 3], 
         [2, 4]],
        [[3, 2], 
         [4, 1]],
        [[1, 3], 
         [4, 2]],
        [[3, 2], 
         [1, 4]],
        # L形
        [[1, 0, 0], 
         [2, 3, 4]],
        [[1, 0, 0], 
         [3, 2, 4]],
        [[1, 0, 0], 
         [4, 3, 2]],
        [[4, 0, 0], 
         [2, 3, 1]],
        [[4, 0, 0], 
         [3, 1, 2]],
        # J形
        [[0, 0, 1], 
         [2, 3, 4]],
        [[0, 0, 1], 
         [3, 2, 4]],
        [[0, 0, 1], 
         [4, 3, 2]],
        [[0, 0, 4], 
         [2, 3, 1]],
        [[0, 0, 4], 
         [3, 1, 2]],
        # S形
        [[0, 2, 1], 
         [4, 3, 0]],
        [[0, 4, 1], 
         [4, 2, 0]],
        [[0, 4, 1], 
         [2, 3, 0]],
        [[0, 4, 3], 
         [2, 1, 0]],
        # Z形
        [[1, 2, 0], 
         [0, 3, 4]],
        [[1, 4, 0], 
         [0, 2, 4]],
        [[1, 4, 0], 
         [0, 3, 2]],
        [[3, 4, 0], 
         [0, 1, 2]],
    ]
}

# 可以形成沉淀的离子对
PRECIP_PAIRS = {
    (201, -201),# CaSO4
    (202, -202),# MgCO3
    (102, -101),# AgCl
    (201, -202) # CaCO3
}

# 函数_判断是否形成沉淀
def is_precip(type_A, type_B):
    # 如果都是阴离子/都是阳离子，返回False
    if type_A * type_B > 0:
        return False
    # 如果不在沉淀列表中，返回False
    if (not (type_A, type_B) in PRECIP_PAIRS) and (not (type_B, type_A) in PRECIP_PAIRS):
        return False
    return True
# print(is_precip(201, -201))

# 函数_
def build_slots(cation_type, anion_type):
    zc = abs(get_z(cation_type))
    za = abs(get_z(anion_type))
    if (zc, za) == (1, 2):
        return "211", {1: anion_type, 2: cation_type, 3: cation_type}
    if (zc, za) == (2, 1):
        return "211", {1: cation_type, 2: anion_type, 3: anion_type}
    if (zc, za) == (2, 2):
        return "22", {1: cation_type, 2: anion_type}
    if (zc, za) == (1, 1):
        return "1111", {1: cation_type, 2: cation_type, 3: anion_type, 4: anion_type}

# 函数_(1)随机选物质;(2)随机选形状;(3)
def get_random_template():
    # 随机选一个物质
    substance = random.choice(list(SUBSTANCES.keys()))
    # 分离出阴阳离子
    cation, anion = SUBSTANCES[substance]
    geom, slots = build_slots(cation, anion)
    base_shape = random.choice(SHAPES[geom])
    # 把选出来的形状复制一份，不然后续操作会改到SHAPES表里
    shape = [row.copy() for row in base_shape]
    # 返回字典{物质, 形状, 排布}
    
    return {
        "substance": substance,
        "shape": shape,
        "slots": slots,
    }
    # 比如:
    # {
    #     "substance": "Na2SO4",
    #     "shape": "211",
    #     "slots": {1: cation_type, 2: anion_type, 3: anion_type},
    # }