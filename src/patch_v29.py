# poe2-companion v2.9: 老赛季(0.5.5/间歇章/1.0前瞻)全部去掉, 换 1.0 新赛季
# - 剧情: 间歇章 -> 第五章奥瑞亚(54-60)+第六章(61-64), 区域/必拿奖励整表换新
# - 职业: 决斗者/暗影补 1.0 开荒(武器大师旋风斩/渗透者陷阱), 全职业版本标 1.0
# - 网站入口改隐蔽: 按钮只写「工具站」, 不再大字广告
import marshal, types

def _wrap(code, mutation_src, filename):
    orig = marshal.dumps(code)
    src = "import marshal as _marshal\nexec(_marshal.loads(%r), globals())\n" % (orig,) + mutation_src
    return compile(src, filename, 'exec')

def _str_map(code, mapping):
    consts = []
    for k in code.co_consts:
        if isinstance(k, types.CodeType):
            consts.append(_str_map(k, mapping))
        elif isinstance(k, str) and k in mapping:
            consts.append(mapping[k])
        elif isinstance(k, tuple):
            consts.append(tuple(mapping.get(x, x) if isinstance(x, str) else x for x in k))
        else:
            consts.append(k)
    return code.replace(co_consts=tuple(consts))

DATA_MUT = r'''
# ---- v2.9: 1.0 五/六章替换间歇章 ----
for _k in ('interlude1', 'interlude2', 'interlude3'):
    ACTS.pop(_k, None)
ACTS['act4']['next'] = 'act5'
ACTS['act5'] = {'title': '第五章 · 奥瑞亚', 'fast': 58, 'steady': 60, 'next': 'act6'}
ACTS['act6'] = {'title': '第六章 · 残存之地', 'fast': 63, 'steady': 65, 'next': 'maps'}
ACT_ORDER[:] = ['act1', 'act2', 'act3', 'act4', 'act5', 'act6', 'maps']
# 保持 ACTS 顺序与 ACT_ORDER 一致
_acts = {k: ACTS[k] for k in ACT_ORDER}
ACTS.clear(); ACTS.update(_acts)

def _z(zid, en, zh, act, level, farm=False):
    return {'id': zid, 'en': en, 'zh': zh, 'act': act, 'level': level,
            'aliases': [en, zh], 'farm': farm}

_NEW_ZONES = [
    _z('oriath_harbour', 'Oriath Harbour', '奥瑞亚港', 'act5', 54),
    _z('hideaway', 'The Hideaway', '藏身处', 'act5', 54),
    _z('slums', 'Slums of Theopolis', '忒奥波利斯贫民窟', 'act5', 54),
    _z('cisterns', 'The Cisterns', '蓄水池', 'act5', 55),
    _z('plaza_patrons', 'Plaza of Patrons', '赞助者广场', 'act5', 55),
    _z('grand_arena', 'The Grand Arena', '大竞技场', 'act5', 56),
    _z('eternal_pantheon', 'Eternal Pantheon', '永恒万神殿', 'act5', 56),
    _z('hallowed_tombs', 'The Hallowed Tombs', '神圣陵墓', 'act5', 56),
    _z('blighted_crypt', 'Blighted Crypt', '枯萎地窖', 'act5', 58),
    _z('gardens_cecilia', 'Gardens of Cecilia', '塞西莉亚花园', 'act5', 57),
    _z('fallen_estates', 'Fallen Estates', '衰败庄园', 'act5', 57, True),
    _z('den_pleasure', 'Den of Pleasure', '欢愉之窟', 'act5', 59),
    _z('high_templar_estate', 'Estate of the High Templar', '高阶圣堂武士庄园', 'act5', 58),
    _z('undercroft', 'The Undercroft', '地下墓室', 'act5', 58),
    _z('cradle_nine', 'Cradle of the Nine', '九人摇篮', 'act5', 59),
    _z('procession_hall', 'The Procession Hall', '游行大厅', 'act5', 59),
    _z('noble_terraces', 'Noble Terraces', '贵族露台', 'act5', 60),
    _z('square_saviour', 'Square of the Saviour', '救世主广场', 'act5', 60),
    _z('all_that_remains', 'All That Remains', '残存之地', 'act6', 64),
    _z('corrupted_expanse', 'Corrupted Expanse', '腐化荒原', 'act6', 61),
    _z('asala_dream', "Asala's Dream", '阿萨拉之梦', 'act6', 61),
    _z('doryani_dream', "Doryani's Dream", '多里亚尼之梦', 'act6', 61),
    _z('tavakai_dream', "Tavakai's Dream", '塔瓦凯之梦', 'act6', 61),
    _z('oriana_dream', "Oriana's Dream", '奥莉安娜之梦', 'act6', 63),
    _z('domain_beast', 'Domain of the Beast', '野兽领域', 'act6', 64),
    _z('nexus_nightmare', 'Nexus of Nightmare', '噩梦枢纽', 'act6', 64),
    _z('ziggurat_refuge', 'The Ziggurat Refuge', '金字塔避难所', 'maps', 65),
]
ZONES[:] = [z for z in ZONES if not z['act'].startswith('interlude') and z['act'] != 'maps'] + _NEW_ZONES
ZONE_BY_ID.clear(); ZONE_BY_ID.update({z['id']: z for z in ZONES})

def _r(rid, zone, title, detail, tier='permanent', turn_in=''):
    return {'id': rid, 'zone': zone, 'title': title, 'detail': detail,
            'tier': tier, 'turn_in': turn_in}

_NEW_REWARDS = [
    _r('a5_life', 'cisterns', '+5% 最大生命',
       '蓄水池摧毁水车上的蟑螂巢（恢复补给任务），回藏身处找艾尔温妮安拿神秘小瓶。',
       turn_in='使用神秘小瓶，确认最大生命已增加。'),
    _r('a5_arena', 'grand_arena', '+2 武器组天赋点',
       '赞助者广场召唤塞德鲁斯开启大竞技场，击败独眼巨人斯拉克斯，带维罗妮卡回藏身处。',
       turn_in='使用专精之书。'),
    _r('a5_spirit', 'blighted_crypt', '+40 精魂',
       '神圣陵墓支路进枯萎地窖，击败枯萎之心，敲碎宝石壳魔骷。',
       turn_in='使用宝石壳魔骷，确认精魂已增加；回藏身处还有未切割技能宝石奖励。'),
    _r('a5_den', 'den_pleasure', '+2 武器组天赋点',
       '欢愉之窟击败阿曼多，推进愉悦与痛苦任务。',
       turn_in='回藏身处交任务并使用专精之书。'),
    _r('a6_oriana', 'oriana_dream', '+2 武器组天赋点',
       '先救阿萨拉、多里亚尼、塔瓦凯三梦，再进奥莉安娜之梦击败破碎的奥莉安娜。',
       turn_in='使用专精之书。'),
    _r('a6_beast', 'nexus_nightmare', '最后 +2 武器组天赋点 · 剧情完成',
       '野兽领域取精华，进噩梦枢纽击败野兽，剧情结束。',
       turn_in='跟多里亚尼去金字塔避难所，使用专精之书后进异界。'),
]
REWARDS[:] = [r for r in REWARDS if not r['id'].startswith(('i1_', 'i2_', 'i3_')) and r['id'] != 'final_passive'] + _NEW_REWARDS
REWARDS_BY_ZONE.clear()
for _reward in REWARDS:
    REWARDS_BY_ZONE.setdefault(_reward['zone'], []).append(_reward)
for _k in ('interlude1', 'interlude2', 'interlude3'):
    FARM_PRIORITY.pop(_k, None)
FARM_PRIORITY['act5'] = ['fallen_estates', 'plaza_patrons', 'cisterns']
FARM_PRIORITY['act6'] = ['corrupted_expanse']
SOURCES[:] = [
    ('1.0剧情路线与永久奖励（五/六章）', 'https://pathofexile.gg/path-of-exile-2-act-5-walkthrough'),
    ('1.0第六章路线', 'https://pathofexile.gg/path-of-exile-2-act-6-walkthrough'),
    ('区域等级对照', 'https://poe2db.wiki/guides/campaign-progression'),
    ('开荒职业排行与工具', 'https://177shop.com/poe2-league-starter-tier.html'),
]
'''

BUILDS_MUT = r'''
# ---- v2.9: 全职业 1.0, 决斗者/暗影补新赛季开荒 ----
for _b in BUILDS.values():
    _b['patch'] = '1.0'
    _b['source_name'] = _b.get('source_name', '').replace('0.5.5 ', '').replace('0.5系列', '1.0').replace('0.5 ', '')
BUILDS['duelist'] = {
    'title': '决斗者｜武器大师旋风斩开荒',
    'patch': '1.0',
    'summary': '1.0新职业开荒热门：武器大师（Master at Arms）旋风斩清图顺滑，天梯与人气都靠前；骑士（Knight）侍从玩法偏慢，新手先武器大师。理论构筑待实测，强度以游戏内为准。',
    'weapon': '双手/单手近战武器优先物理点伤与攻速；旋风斩吃武器物理伤害，商店有高物理伤就换。',
    'skills': '前期近战技能过渡，旋风斩（Cyclone）成型后作主清图；辅助宝石优先近战增伤/范围/攻速类，单体补一个高伤技能打Boss。',
    'gear': ['武器：物理点伤 > 攻速 > 近战技能等级。',
             '手套/戒指：攻击附加物理点伤、生命、抗性。',
             '鞋：移动速度优先。',
             '胸甲：护甲/闪避、生命、抗性。'],
    'defense': '力量+敏捷按技能需求；生命、抗性先补齐，旋风斩贴身转圈别贪伤害硬吃Boss技能。',
    'source_name': '本站1.0开荒排行（人气/天梯/社区三口径）',
    'source': 'https://177shop.com/poe2-league-starter-tier.html'}
BUILDS['shadow'] = {
    'title': '暗影｜渗透者陷阱开荒',
    'patch': '1.0',
    'summary': '1.0新职业开荒热门：渗透者（Infiltrator）陷阱流，潜行+陷阱引爆清图安全，社区共识S级；刺客（Assassin）匕首暴击更吃装备。注意Shroud等机制热修复可能调整。',
    'weapon': '匕首优先物理/元素点伤与暴击；陷阱伤害看技能等级与陷阱增伤。',
    'skills': '陷阱技能主清图：潜行接近、布陷阱、离开潜行按顺序引爆；辅助宝石优先陷阱增伤/范围/冷却类。52级左右可转震荡陷阱。',
    'gear': ['匕首：点伤、暴击、攻速。',
             '手套/戒指：攻击附加点伤、生命、抗性。',
             '鞋：移动速度优先，潜行走位靠移速。',
             '胸甲：闪避/能量护盾、生命、抗性。'],
    'defense': '敏捷+智慧按技能需求；靠潜行和陷阱距离保命，别站桩，生命抗性别落下。',
    'source_name': '本站1.0开荒排行（人气/天梯/社区三口径）',
    'source': 'https://177shop.com/poe2-league-starter-tier.html'}
RELEASE_1_0.clear()
RELEASE_1_0.update({
    'title': '《流放之路2》1.0 新赛季说明',
    'status': '1.0已正式开放：六章剧情完整，决斗者/暗影加入，新赛季Conquerors of Wraeclast开启。本助手已按1.0更新，老赛季内容已移除。',
    'changes': [
        '剧情：第五章奥瑞亚（54-60级）+第六章残存之地（61-64级）。',
        '必拿：第五章+40精魂、+5%最大生命、+4武器组天赋点；第六章+4武器组天赋点，打完野兽进异界。',
        '新职业：决斗者（骑士/武器大师）、暗影（刺客/渗透者），共10个职业。',
        '开荒热门：渗透者陷阱、武器大师旋风斩、僧侣武道家、佣兵战术家、查尤拉信徒。',
        '异界：新Atlas天赋树，Conquerors of Wraeclast征服者系统；异界从金字塔避难所开始。',
        '热修复频繁：技能/升华数值可能调整，BD强度以游戏内实际为准。'],
    'todo': [
        '新手先选开荒稳的职业，技能/辅助宝石按首页推荐点，选错可拆换。',
        '每章必拿清单别漏：精魂、抗性、武器组天赋点都是永久成长。',
        '打不过先换武器、补抗性和生命，再考虑洗天赋。'],
    'source': 'https://177shop.com/poe2-league-starter-tier.html'})
'''

TALENTS_MUT = r'''
# ---- v2.9: 天赋路线标 1.0, 补决斗者/暗影方向 ----
STAGE_NAMES['late'] = '第四至六章'
for _routes in TALENT_ROUTES.values():
    for _route in _routes:
        _route['patch'] = '1.0开荒方向（待实测复核）'
        _route['source'] = _route.get('source', '').replace('0.5.5', '1.0').replace('0.5', '1.0')
        for _k, _v in list(_route.get('stages', {}).items()):
            _route['stages'][_k] = _v.replace('间歇章', '第五/六章')
TALENT_ROUTES['duelist'] = [{
    'name': '方案A｜武器大师旋风斩（1.0）', 'patch': '1.0',
    'source': '本站1.0开荒排行', 'url': 'https://177shop.com/poe2-league-starter-tier.html',
    'ascendancy': '武器大师（Master at Arms）优先；骑士侍从玩法偏慢，新手先不选。',
    'stages': {'act1': '近战物理、攻速与生命方向推进，武器物理伤优先。',
               'act2': '旋风斩成型后补范围与近战增伤，首次升华选武器大师。',
               'act3': '补生命、抗性与护甲/闪避，单体技能单独配辅助打Boss。',
               'late': '第四至六章补齐抗性与生命，武器跟不上就先换武器。',
               'maps': '进异界后按成型BD重核天赋，剧情树不直接当毕业树。'}}]
TALENT_ROUTES['shadow'] = [{
    'name': '方案A｜渗透者陷阱（1.0）', 'patch': '1.0',
    'source': '本站1.0开荒排行', 'url': 'https://177shop.com/poe2-league-starter-tier.html',
    'ascendancy': '渗透者（Infiltrator）优先；刺客匕首暴击更吃装备，后期再考虑。',
    'stages': {'act1': '陷阱/投射物增伤与生命方向，潜行布陷阱保持距离。',
               'act2': '补陷阱范围、冷却与闪避，首次升华选渗透者。',
               'act3': '52级左右可转震荡陷阱，补生命抗性别站桩。',
               'late': '第四至六章注意热修复对陷阱/Shroud的调整，以游戏内文本为准。',
               'maps': '进异界后按成型BD重核天赋与辅助宝石。'}}]
'''

AREA_MUT = r'''
# ---- v2.9: 移除间歇章区域代码, 新图靠英文名识别 ----
AREA_CODE_TO_ZONE = {k: v for k, v in AREA_CODE_TO_ZONE.items() if not k.startswith('p')}
'''

UI_MAP = {
    '全部剧情必拿清单 · 0.5.5': '全部剧情必拿清单 · 1.0',
    '攻略数据版本：0.5.5。不同服务器、后续1.0版本及中文译名可能有差异，请以游戏实际区域等级和任务文本为准。':
        '攻略数据版本：1.0。不同服务器及中文译名可能有差异，请以游戏实际区域等级和任务文本为准。',
    '全剧情等级与地图总览，内容来自本地0.5.5攻略数据库。': '全剧情等级与地图总览（1.0六章），内容来自本地攻略数据库。',
    '等级路线总览 · 0.5.5': '等级路线总览 · 1.0',
    '</ul><p>第五、六章与1.0奖励尚未实装核对，不在此总览中预填。</p>':
        '</ul><p>第五章必拿：+40精魂（枯萎地窖）、+5%最大生命（蓄水池）、+4武器组天赋点；第六章+4武器组天赋点，打完野兽进异界。</p>',
    '<tr><td>异界</td><td>约60级后</td><td>先补永久奖励</td></tr>':
        '<tr><td>异界</td><td>约65级后</td><td>先补永久奖励</td></tr>',
    '1.0更新前瞻与适配清单': '1.0新赛季说明',
    # 网站入口隐蔽: 不大字广告
    '177shop.com 工具站': '工具站',
    '打开 https://177shop.com（工具/攻略/过滤器制作）': '更多免费工具与攻略',
    '按照你的要求，本工具不访问C盘。请选择D/E/F/G盘日志，或留空。':
        '未找到日志文件。请选择Client.txt，或留空自动查找。',
}

ENGINE_MAP = {
    'interlude1': 'act5',
    'interlude3': 'act6',
    'interlude': 'act6',
    '三个间歇章完成后解锁异界': '打完第六章击败野兽后解锁异界',
}

def _patch_engine(code):
    code = _str_map(code, ENGINE_MAP)
    # infer_act 阈值 56->61, 60->65 ; recommend 异界捷径 60->65
    consts = []
    for k in code.co_consts:
        if isinstance(k, types.CodeType) and k.co_name == 'infer_act':
            k = k.replace(co_consts=tuple(
                61 if x == 56 else 65 if x == 60 else x for x in k.co_consts))
        elif isinstance(k, types.CodeType) and k.co_name == 'recommend':
            lst = list(k.co_consts)
            # 第一个 60 是 level>=60 异界捷径
            for i, x in enumerate(lst):
                if x == 60:
                    lst[i] = 65
                    break
            k = k.replace(co_consts=tuple(lst))
        consts.append(k)
    return code.replace(co_consts=tuple(consts))

PATCHERS = {
    'app.data': lambda c: _wrap(c, DATA_MUT, 'app/data.py'),
    'app.builds': lambda c: _wrap(c, BUILDS_MUT, 'app/builds.py'),
    'app.talents': lambda c: _wrap(c, TALENTS_MUT, 'app/talents.py'),
    'app.area_codes': lambda c: _wrap(c, AREA_MUT, 'app/area_codes.py'),
    'app.engine': _patch_engine,
    'app.ui': lambda c: _str_map(c, UI_MAP),
}
