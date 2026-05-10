#!/usr/bin/env python3
"""
紫微斗数排盘计算器
核心：命宫/身宫/十二宫/四化/大运
"""

gan_list = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
zhi_list = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
palace_zhi_order = ['寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥', '子', '丑']
palace_names = ['命宫', '兄弟', '夫妻', '子女', '财帛', '疾厄',
                '迁移', '奴仆', '官禄', '田宅', '福德', '父母']

# 生年四化
sihua_map = {
    '甲': {'禄': '廉贞', '权': '破军', '科': '武曲', '忌': '太阳'},
    '乙': {'禄': '天机', '权': '天梁', '科': '紫微', '忌': '太阴'},
    '丙': {'禄': '天同', '权': '天机', '科': '文昌', '忌': '廉贞'},
    '丁': {'禄': '太阴', '权': '天同', '科': '天机', '忌': '巨门'},
    '戊': {'禄': '贪狼', '权': '太阴', '科': '右弼', '忌': '天机'},
    '己': {'禄': '武曲', '权': '贪狼', '科': '天梁', '忌': '文曲'},
    '庚': {'禄': '太阳', '权': '武曲', '科': '太阴', '忌': '天同'},
    '辛': {'禄': '巨门', '权': '太阳', '科': '文曲', '忌': '文昌'},
    '壬': {'禄': '天梁', '权': '紫微', '科': '左辅', '忌': '武曲'},
    '癸': {'禄': '破军', '权': '巨门', '科': '太阴', '忌': '贪狼'},
}

# 纳音五行局
nayin = {
    '甲子': '金四局', '乙丑': '金四局', '丙寅': '火六局', '丁卯': '火六局',
    '戊辰': '木三局', '己巳': '木三局', '庚午': '土五局', '辛未': '土五局',
    '壬申': '金四局', '癸酉': '金四局', '甲戌': '火六局', '乙亥': '火六局',
    '丙子': '水二局', '丁丑': '水二局', '戊寅': '土五局', '己卯': '土五局',
    '庚辰': '金四局', '辛巳': '金四局', '壬午': '木三局', '癸未': '木三局',
    '甲申': '水二局', '乙酉': '水二局', '丙戌': '土五局', '丁亥': '土五局',
    '戊子': '火六局', '己丑': '火六局', '庚寅': '木三局', '辛卯': '木三局',
    '壬辰': '水二局', '癸巳': '水二局', '甲午': '金四局', '乙未': '金四局',
    '丙申': '火六局', '丁酉': '火六局', '戊戌': '木三局', '己亥': '木三局',
    '庚子': '土五局', '辛丑': '土五局', '壬寅': '金四局', '癸卯': '金四局',
    '甲辰': '火六局', '乙巳': '火六局', '丙午': '水二局', '丁未': '水二局',
    '戊申': '土五局', '己酉': '土五局', '庚戌': '金四局', '辛亥': '金四局',
    '壬子': '木三局', '癸丑': '木三局', '甲寅': '水二局', '乙卯': '水二局',
    '丙辰': '土五局', '丁巳': '土五局', '戊午': '火六局', '己未': '火六局',
    '庚申': '木三局', '辛酉': '木三局', '壬戌': '水二局', '癸亥': '水二局',
}

ju_num_map = {'水二局': 2, '木三局': 3, '金四局': 4, '土五局': 5, '火六局': 6}

# 五虎遁：年干→寅宫天干索引
yin_gan_start = [2, 4, 6, 8, 0, 2, 4, 6, 8, 0]

# 农历月份→地支索引（正月=寅=2, 二月=卯=3...）
month_to_zhi = {1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 0, 12: 1}

# 时辰→地支索引
hour_to_zhi = {
    23: 0, 0: 0,  # 子时
    1: 1, 2: 1,   # 丑时
    3: 2, 4: 2,   # 寅时
    5: 3, 6: 3,   # 卯时
    7: 4, 8: 4,   # 辰时
    9: 5, 10: 5,  # 巳时
    11: 6, 12: 6, # 午时
    13: 7, 14: 7, # 未时
    15: 8, 16: 8, # 申时
    17: 9, 18: 9, # 酉时
    19: 10, 20: 10, # 戌时
    21: 11, 22: 11, # 亥时
}

def calculate_chart(year, lunar_month, hour, gender, year_gan):
    """
    排盘核心函数

    Args:
        year: 出生年份
        lunar_month: 农历月份（1-12）
        hour: 出生时辰（0-23）
        gender: 'male' or 'female'
        year_gan: 年干（甲乙丙丁...）

    Returns:
        dict: 完整排盘结果
    """
    # 命宫：从寅宫起正月顺数到生月，再逆数到生时
    month_zhi_idx = month_to_zhi[lunar_month]
    hour_zhi_idx = hour_to_zhi[hour]
    ming_idx = (month_zhi_idx - hour_zhi_idx) % 12

    # 身宫：从寅宫起正月顺数到生月，再顺数到生时
    shen_idx = (month_zhi_idx + hour_zhi_idx) % 12

    # 命宫天干（五虎遁）
    yin_gan_idx = yin_gan_start[gan_list.index(year_gan)]
    yin_zhi_idx = 2  # 寅在zhi_list中的索引
    offset = (ming_idx - yin_zhi_idx) % 12
    ming_gan_idx = (yin_gan_idx + offset) % 10
    ming_gan_zhi = f"{gan_list[ming_gan_idx]}{zhi_list[ming_idx]}"

    # 五行局
    ju = nayin.get(ming_gan_zhi, '未知')
    ju_shu = ju_num_map.get(ju, 0)

    # 十二宫（从命宫地支起，顺时针排列）
    # 命宫地支 = zhi_list[ming_idx]
    # 十二宫按逆时钟排列：命宫→兄弟→夫妻→...→父母
    # 地支按逆时钟：从命宫地支开始，逆推12个地支
    palaces = []
    for i, p_name in enumerate(palace_names):
        # 逆时钟排列：命宫在ming_idx位置，兄弟在(ming_idx-1)%12, 夫妻在(ming_idx-2)%12...
        zhi_idx = (ming_idx - i) % 12
        palaces.append({
            'name': p_name,
            'zhi': zhi_list[zhi_idx],
            'zhi_idx': zhi_idx,
        })

    # 生年四化
    sihua = sihua_map.get(year_gan, {})

    # 大运（阳男阴女顺排，阴男阳女逆排）
    is_yang = gan_list.index(year_gan) % 2 == 0
    forward = (gender == 'male' and is_yang) or (gender == 'female' and not is_yang)

    # 先建立地支→宫职的映射
    zhi_to_palace = {}
    for p in palaces:
        zhi_to_palace[p['zhi']] = p['name']

    dayun = []
    for i in range(8):
        if forward:
            # 顺排：从命宫地支开始，按地支顺序前进
            zhi_idx = (ming_idx + i) % 12
        else:
            zhi_idx = (ming_idx - i) % 12

        zhi_name = zhi_list[zhi_idx]
        palace_name = zhi_to_palace.get(zhi_name, '未知')
        age_start = ju_shu + i * 10
        age_end = age_start + 9
        year_start = year + age_start
        year_end = year + age_end

        dayun.append({
            'num': i + 1,
            'zhi': zhi_name,
            'zhi_idx': zhi_idx,
            'palace': palace_name,
            'age_start': age_start,
            'age_end': age_end,
            'year_start': year_start,
            'year_end': year_end,
        })

    # 宫位二分统计
    yang_palaces = {'命宫', '夫妻', '财帛', '迁移', '官禄', '福德'}
    inner_palaces = {'命宫', '财帛', '疾厄', '官禄', '田宅', '福德'}
    ti_palaces = {'命宫', '夫妻', '疾厄', '田宅', '福德', '父母'}

    my_palace_names = set(p['name'] for p in palaces)

    return {
        'ming_gan_zhi': ming_gan_zhi,
        'ming_zhi': palace_zhi_order[ming_idx],
        'ming_idx': ming_idx,
        'shen_zhi': palace_zhi_order[shen_idx],
        'shen_idx': shen_idx,
        'ju': ju,
        'ju_shu': ju_shu,
        'palaces': palaces,
        'sihua': sihua,
        'dayun': dayun,
        'year_gan': year_gan,
        'gender': gender,
    }


if __name__ == '__main__':
    result = calculate_chart(2002, 3, 14, 'male', '壬')
    print(f"命宫干支: {result['ming_gan_zhi']}")
    print(f"五行局: {result['ju']}")
    print(f"命宫: {result['ming_zhi']}")
    print(f"身宫: {result['shen_zhi']}")
    print(f"起运: {result['ju_shu']}岁")
    print(f"生年四化: {result['sihua']}")
    print(f"\n十二宫:")
    for p in result['palaces']:
        print(f"  {p['name']}: {p['zhi']}")
    print(f"\n大运:")
    for dy in result['dayun']:
        print(f"  第{dy['num']}运: {dy['palace']}({dy['zhi']}) {dy['age_start']}-{dy['age_end']}岁 {dy['year_start']}-{dy['year_end']}年")
