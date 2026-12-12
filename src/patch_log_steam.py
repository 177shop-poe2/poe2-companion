# poe2-companion v2.6 补丁：在 v2.5 打包字节码上注入 Steam 国际服日志自动查找
# - candidate_log_paths: 注册表 SteamPath/InstallPath + libraryfolders.vdf 解析所有 Steam 库
#   + C-H 盘常见 Steam/SteamLibrary 位置（含 C 盘默认安装）+ 独立版/WeGame/文档目录兜底
# - find_log_file: 多个候选存在时取最近修改的（正在玩的那个安装）
# - 解除原「禁止 C 盘」限制（readers.LogReader / ui.SettingsDialog.apply / state 保留 log_path）
# - OCR 兜底不变；只读 Client.txt，不注入、不读内存
import types

NEW_FUNCS_SRC = r'''
def candidate_log_paths():
    roots = []
    seen = set()

    def add(p):
        s = str(p)
        k = s.lower()
        if s and k not in seen:
            seen.add(k)
            roots.append(Path(s))

    steam_dirs = []
    try:
        import winreg
        for hive, sub, val in (
            (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath"),
        ):
            try:
                with winreg.OpenKey(hive, sub) as key:
                    v, _ = winreg.QueryValueEx(key, val)
                if v:
                    steam_dirs.append(str(v).replace("/", "\\"))
            except OSError:
                pass
    except Exception:
        pass
    for var in ("ProgramFiles(x86)", "ProgramFiles"):
        base = os.environ.get(var)
        if base:
            steam_dirs.append(str(Path(base) / "Steam"))
    for drive in "CDEFGH":
        for rel in (r"Program Files (x86)\Steam", r"Program Files\Steam",
                    "Steam", "SteamLibrary", r"Games\Steam", r"Games\SteamLibrary"):
            steam_dirs.append(drive + ":\\" + rel)
    libraries = []
    for sd in steam_dirs:
        if sd not in libraries:
            libraries.append(sd)
        try:
            text = (Path(sd) / "steamapps" / "libraryfolders.vdf").read_text(
                encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in re.finditer(r'"path"\s+"([^"]+)"', text):
            lib = m.group(1).replace("\\\\", "\\")
            if lib not in libraries:
                libraries.append(lib)
    for lib in libraries:
        add(Path(lib) / "steamapps" / "common" / "Path of Exile 2" / "logs" / "Client.txt")
        add(Path(lib) / "steamapps" / "common" / "Path of Exile 2" / "Client.txt")
    for drive in "CDEFGH":
        add(Path(drive + r":\Grinding Gear Games\Path of Exile 2\logs\Client.txt"))
        add(Path(drive + r":\Program Files (x86)\Grinding Gear Games\Path of Exile 2\logs\Client.txt"))
        add(Path(drive + r":\WeGameApps\rail_apps\流放之路2\logs\Client.txt"))
        add(Path(drive + r":\WeGameApps\rail_apps\Path of Exile 2\logs\Client.txt"))
    home = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    add(Path(home) / "Documents" / "My Games" / "Path of Exile 2" / "logs" / "Client.txt")
    return roots


def find_log_file():
    found = []
    for path in candidate_log_paths():
        try:
            if path.is_file():
                found.append((path.stat().st_mtime, str(path)))
        except OSError:
            continue
    if not found:
        return ""
    found.sort()
    return found[-1][1]
'''

# 永不匹配的盘符前缀，用来解除原 C 盘封锁而不动字节码结构
NEVER = "\x00:"

TEXT_MAP = {
    "未设置非C盘 Client.txt；仅使用OCR": "未找到 Client.txt；仅使用OCR（设置里点「自动查找」可重试）",
    "非C盘常见目录未找到Client.txt，请手动选择；留空也能使用OCR。":
        "Steam 常见目录未找到 Client.txt，请手动选择；留空也能使用 OCR。",
    "信息来源：游戏升级日志自动同步 + 屏幕OCR补充识别。禁止C盘路径；不会注入、读写内存或修改游戏。":
        "信息来源：Steam 国际服日志自动查找（含 C 盘）同步升级/地图 + 屏幕 OCR 补充识别；不会注入、读写内存或修改游戏。",
    "例如 E:\\SteamLibrary\\...\\Path of Exile 2\\logs\\Client.txt":
        "留空自动查找 Steam 国际服 Client.txt（含 C 盘默认安装）",
    "Client.txt（可留空，仅使用OCR）": "Client.txt（留空自动查找 Steam 国际服日志）",
}


def _new_func_codes():
    mod = compile(NEW_FUNCS_SRC, "app/readers.py", "exec")
    out = {}
    for k in mod.co_consts:
        if isinstance(k, types.CodeType):
            out[k.co_name] = k
    return out


def patch_readers(code):
    new = _new_func_codes()

    def rec(c):
        consts = []
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                if k.co_name in new and c.co_name == "<module>":
                    consts.append(new[k.co_name])
                else:
                    consts.append(rec(k))
            elif isinstance(k, str):
                if k == "C:":
                    k = NEVER
                elif k in TEXT_MAP:
                    k = TEXT_MAP[k]
                consts.append(k)
            elif isinstance(k, int) and k == 750 and c.co_name == "run":
                consts.append(500)  # 日志轮询 750ms -> 500ms，升级/换图同步更快
            else:
                consts.append(k)
        return c.replace(co_consts=tuple(consts))

    return rec(code)


def patch_ui(code):
    def rec(c):
        consts = []
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                consts.append(rec(k))
            elif isinstance(k, str):
                if k == "C:" and c.co_name == "apply":
                    k = NEVER
                elif k == "E:\\" and c.co_name == "choose_log":
                    k = ""
                elif k in TEXT_MAP:
                    k = TEXT_MAP[k]
                consts.append(k)
            else:
                consts.append(k)
        return c.replace(co_consts=tuple(consts))

    return rec(code)


def patch_state(code):
    def rec(c):
        consts = []
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                consts.append(rec(k))
            elif isinstance(k, str) and k == "C:" and c.co_name == "__init__":
                consts.append(NEVER)  # 不再清空 C 盘 log_path；data_directory 逻辑保持原样
            else:
                consts.append(k)
        return c.replace(co_consts=tuple(consts))

    return rec(code)


def patch_builds(code):
    # 武器提示补充（助手 OCR 不读武器，明确告诉用户怎么自己比，避免等识别）
    monk_weapon_add = (" 武器对比：商店/掉落长杖优先看物理+冰冷/闪电点伤与攻速，"
                       "面板 DPS 高约 10% 以上再换；本助手不识别武器，悬停武器自己看词缀即可。")

    def rec(c):
        consts = []
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                consts.append(rec(k))
            elif isinstance(k, str) and k.startswith("长杖：物理／闪电点伤") and "武器对比" not in k:
                consts.append(k + monk_weapon_add)
            else:
                consts.append(k)
        return c.replace(co_consts=tuple(consts))

    return rec(code)


PATCHERS = {"app.readers": patch_readers, "app.ui": patch_ui,
            "app.state": patch_state, "app.builds": patch_builds}
