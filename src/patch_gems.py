# 在原 poe2-companion v2.4 打包字节码上注入前期技能/辅助宝石推荐（僧侣优先）
# 保持原读屏 OCR / 地图日志识别不变，仅替换 builds/ui 中的文案常量。
import types
MONK_SKILLS = (
 "前期宝石这样点（僧侣·冰川之刺）："
 "①技能宝石：开局长杖打击过渡，第一颗技能宝石选冰川之刺（Glacial Cascade）作主攻；"
 "随后补冰凌座（丢进怪群，退半步用冰川之刺末端打爆它）与寒霜爆弹打Boss；22级左右再转风暴之波＋虹吸打击。"
 "②辅助宝石顺序：第一颗冰冷同调、第二颗集中范围，都插冰川之刺；之后有武技加速/冰冷穿透类再往上加。"
 "③千万别插：连击终结不要插主攻——它要先攒够连击才能放，会把主攻锁住，先放仓库。"
 "④属性：主敏捷、副智力（够穿装备开光环），力量别点。"
 "选错不用怕：技能/辅助宝石能随时拆换，属性点可用金币洗。"
)
ADD = {
 "爆炸榴弹（Explosive Grenade）主力": " 前期辅助宝石优先给主力榴弹上增伤/范围类，控制技能不抢辅助位。",
 "翻滚猛击（Rolling Slam）": " 前期辅助宝石优先给主力上近战增伤/攻速类，碎骨作收尾不抢辅助位。",
 "闪电箭（Lightning Arrow）": " 前期辅助宝石优先给闪电箭上投射物/闪电增伤类，闪电杖作单体补充。",
 "瘟疫（Contagion）": " 前期辅助宝石优先给灵魂汲取上混沌增伤/持续时间类，瘟疫保证扩散即可。",
 "电球（Spark）": " 前期辅助宝石优先给电球上投射物速度/闪电增伤类，注意蓝耗别一次上满。",
 "回旋斩（Whirling Slash）": " 前期辅助宝石优先给旋风上投射物/范围类，回旋斩只负责启动不抢辅助位。",
 "纠缠（Entangle）": " 前期辅助宝石优先给主力上法术增伤/范围类，寒霜爆弹留给Boss。",
}
def patch_code(code):
    consts=[]
    for k in code.co_consts:
        if isinstance(k, types.CodeType):
            consts.append(patch_code(k))
        elif isinstance(k, str):
            if k.startswith("前期冰川之刺（Glacial Cascade）"):
                k = MONK_SKILLS
            elif k == "<h3>技能方向</h3><p>":
                k = "<h3>技能与前期宝石推荐（技能/辅助点什么）</h3><p>"
            elif "摘要不替代完整BD" in k:
                k = "<p><small>前期宝石推荐为开荒通用顺序，选错可随时拆换；完整BD天赋与后期辅助以来源页面与游戏实际文本为准。</small></p>"
            else:
                for key, add in ADD.items():
                    if key in k and "前期辅助宝石" not in k:
                        k = k + add; break
            consts.append(k)
        else:
            consts.append(k)
    return code.replace(co_consts=tuple(consts))
