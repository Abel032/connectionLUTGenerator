def count_connected_components(pattern):
    """计算3x3模式中的8连通区域数量"""
    grid = [[0 for _ in range(3)] for _ in range(3)]
    
    # 重新定义位顺序映射 - 确保与C++完全一致
    # C++: dx = {-1, 0, 1, 1, 1, 0, -1, -1}, dy = {-1, -1, -1, 0, 1, 1, 1, 0}
    # 对应: 左上, 上, 右上, 右, 右下, 下, 左下, 左
    positions = [
        (0, 0),  # 位0: 左上 (-1,-1)
        (0, 1),  # 位1: 上   (0,-1)
        (0, 2),  # 位2: 右上 (1,-1)
        (1, 2),  # 位3: 右   (1,0)
        (2, 2),  # 位4: 右下 (1,1)
        (2, 1),  # 位5: 下   (0,1)
        (2, 0),  # 位6: 左下 (-1,1)
        (1, 0)   # 位7: 左   (-1,0)
    ]
    
    # 填充网格
    for i, (r, c) in enumerate(positions):
        grid[r][c] = pattern[i]
    
    # 中心固定为0
    grid[1][1] = 0
    
    # 8连通方向
    directions = [(-1, -1), (-1, 0), (-1, 1),
                 (0, -1),         (0, 1),
                 (1, -1),  (1, 0),  (1, 1)]
    
    visited = [[False for _ in range(3)] for _ in range(3)]
    
    def dfs(r, c):
        """迭代DFS"""
        stack = [(r, c)]
        while stack:
            curr_r, curr_c = stack.pop()
            if (curr_r < 0 or curr_r >= 3 or curr_c < 0 or curr_c >= 3 or 
                visited[curr_r][curr_c] or grid[curr_r][curr_c] == 0):
                continue
            visited[curr_r][curr_c] = True
            for dr, dc in directions:
                stack.append((curr_r + dr, curr_c + dc))
    
    components = 0
    for r in range(3):
        for c in range(3):
            if grid[r][c] == 1 and not visited[r][c]:
                components += 1
                dfs(r, c)
    
    return components

def int_to_binary_list(n):
    """将0-255的整数转换为8位二进制列表（高位在前，与C++的(1<<7-i)匹配）"""
    binary_list = []
    for i in range(8):
        # C++使用 (1 << 7-i)，所以我们需要将位7映射到positions[0]，位6映射到positions[1]，依此类推
        # 即：binary_list[0]对应位7, binary_list[1]对应位6, ..., binary_list[7]对应位0
        binary_list.append((n >> (7 - i)) & 1)
    return binary_list

def generate_lut():
    """生成8位LUT"""
    lut = []
    
    for i in range(256):
        pattern = int_to_binary_list(i)
        components = count_connected_components(pattern)
        result = 1 if components <= 1 else 0
        lut.append(result)
    
    return lut

# 生成LUT
lut = generate_lut()

# 输出C++数组
print("const unsigned char connectivity_lut[256] = {")
for i in range(0, 256, 16):
    line = "    " + ", ".join(str(x) for x in lut[i:i+16]) + ","
    print(line)
print("};")
test_cases = [
    # 0个连通区域
    (0, "00000000", "全0"),
    
    # 1个连通区域
    (1, "00000001", "单个1-左下"),
    (2, "00000010", "单个1-下"),
    (4, "00000100", "单个1-右下"),
    (8, "00001000", "单个1-右"),
    (16, "00010000", "单个1-右上"),
    (32, "00100000", "单个1-上"),
    (64, "01000000", "单个1-左上"),
    (128, "10000000", "单个1-左"),
    
    # 相邻的1个连通区域
    (3, "00000011", "相邻2-左下+下"),
    (192, "11000000", "相邻2-左上+左"),
    (224, "11100000", "相邻3-左上+上+左"),
    (135, "10000111", "相邻3-左+左下+下"),
    
    # 2个连通区域
    (5, "00000101", "分离2-左下+右下"),
    (160, "10100000", "分离2-左上+右上"),
    (68, "01000100", "分离2-上+右下"),
    (130, "10000010", "分离2-左+下"),
    (72, "01001000", "分离2-上+下"),

    
    # 3个连通区域
    (85, "01010101", "棋盘3-间隔1"),
    (90, "01011010", "分散3"),
    (165, "10100101", "对角3"),
    
    # 4个连通区域
    (170, "10101010", "棋盘4-全间隔"),
    (81, "01010001", "四角"),
    
    # 复杂模式
    (255, "11111111", "全1"),
    (231, "11100111", "U形"),
    (126, "01111110", "O形"),
    (189, "10111101", "C形"),
    (219, "11011011", "H形"),
    (76,  "01001100","L形")
]

print("测试用例验证结果:")
print("=" * 60)

for pattern_val, expected_bin, desc in test_cases:
    pattern_bits = int_to_binary_list(pattern_val)
    actual_bin = ''.join(str(b) for b in pattern_bits)
    components = count_connected_components(pattern_bits)
    result = 1 if components <= 1 else 0
    
    # 构建网格
    grid = [['0' for _ in range(3)] for _ in range(3)]
    positions = [(0,0), (0,1), (0,2), (1,2), (2,2), (2,1), (2,0), (1,0)]
    
    for i, (r, c) in enumerate(positions):
        grid[r][c] = str(pattern_bits[i])
    grid[1][1] = 'x'
    
    # 格式化输出
    status = "✓" if actual_bin == expected_bin else "✗"
    print(f"值{pattern_val:3d} {desc:15} {status}")
    print(f"  二进制: {actual_bin} (期望: {expected_bin})")
    print(f"  网格:  {grid[0][0]}{grid[0][1]}{grid[0][2]}   连通区域: {components}")
    print(f"         {grid[1][0]}{grid[1][1]}{grid[1][2]}   输出: {result}")
    print(f"         {grid[2][0]}{grid[2][1]}{grid[2][2]}")
    
    # 分组分隔线
    if pattern_val in [0, 128, 5, 85, 170, 255]:
        print("-" * 60)
    else:
        print()