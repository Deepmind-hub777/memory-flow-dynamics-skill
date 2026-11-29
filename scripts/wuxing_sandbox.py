#!/usr/bin/env python3
"""
五行语料治理沙盘 · 最终完整版（纯标准库）。

架构对齐：
  - 第零号文件四层纠偏：木(王阳明+泰文) / 火(林-毛双极阴阳盘+阿拉伯文) /
    土(汪氏+海明威+藏土+中文出土) / 金(李清照+西/日双锚+藏金) / 水(庄子+希伯来父语+道器/渗透)。
  - 第三层：马氏逻辑三步编译器（Decompose -> Align -> Verify/Synthesize）。
  - 跨文明转码：波斯耦合芯片 v4.1（部署序 B 共振引擎 -> A 转接口 -> C 九重分形兼容缓冲）。
  - 三道硬闸门：
    * G1 凭证扫描：scan_credentials(paths) 文本直扫；.docx/.xlsx/.pptx 须解包扫 word|xl|ppt/*.xml；
      命中即 BLOCKED_CREDENTIAL、0 事件入流，日志与报告仅写 <REDACTED>，不回显片段/长度/前后缀。
    * G3 交错排程：--stagger 默认开，同 round 单河道最多 1 新原子，round(doc_i,k)=base_i+k*stride
      (base_i=i%5, stride=5)；批量回放单开 replay 通道，C_den 分开统计。
    * G4 离线偏置：无 ARCHIVED/驳回流转时，R_p^pool 强制输出 "STUB_BIAS (unavailable offline)"。
  - 泰语双件按实测记 CLEAN；WPS/SDS 末项公式记 [C] 未证，不补猜。
"""

import argparse
import hashlib
import json
import math
import random
import re
import tempfile
import zipfile
from collections import Counter, deque
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Set, Tuple, Union

# ---- [C] 待证候选参数集中区（均须回测标定，不得作生产定值） ----
LAMBDA: float = 1.5                # [C] memory-formulas §1
TAU: float = 10.0                  # [C] memory-formulas §1
GAMMA_P: float = 0.98              # [C] memory-formulas §1.4
ALPHA_V: float = 0.15              # [C] memory-formulas §1.4
BETA_V: float = 0.05               # [C] memory-formulas §1.4
SETTLE_HITS: int = 3               # [C] corpus-spec §10 E3
RECALL_THRESHOLD: float = 0.60     # [C] simulator.py
WIN_W: int = 8                     # [C] memory-formulas §3
THETA_H: float = 0.70              # [C] memory-formulas §3
THETA_K: float = 0.30              # [C] memory-formulas §4
THETA_BREAK: float = 0.50          # [C] memory-formulas §4
THETA_ISO: float = 0.40            # [C] memory-formulas §4
THETA_CLOG: float = 0.75           # [C] memory-formulas §4
N_MIN: int = 3                     # [C] memory-formulas §4
MAX_ABS_DEV: float = 0.25          # [C] sweep.py v3
SELF_TEST_MAX_CDEN: float = 0.70   # [C] G3 回归断言上限
NOMINAL_SCHUMANN_HZ: float = 7.83  # [B]/[C] 波斯耦合模块B逻辑相位标称步频
NINE_FOLD_LEVELS: int = 9          # [C] 波斯耦合模块C九重分形迭代层数
FRACTAL_DAMPING: float = 0.65      # [C] 每重分形无量纲冲突衰减因子
BUFFER_CONFLICT_CAP: float = 0.05  # [C] 模块C允许通过的最大无量纲冲突残值
WPS_SDS_TAIL_STATUS: str = "[C] 未证（§5.2 原件裁切，暂不补猜）"
INIT_PV: Dict[str, Tuple[float, float]] = {
    "WOOD": (0.72, 0.28),
    "FIRE": (0.82, 0.18),
    "EARTH": (0.85, 0.15),
    "METAL": (0.78, 0.22),
    "WATER": (0.76, 0.24),
}

# ---- [D] 工程约束、G1 模式集与五行/波斯拓扑常量 ----
SIMULATION_DIR: Path = Path("simulation")
DEFAULT_OUT_JSONL: Path = SIMULATION_DIR / "events" / "wuxing_events.jsonl"
ELEMENTS: Tuple[str, ...] = ("WOOD", "FIRE", "EARTH", "METAL", "WATER")
STAGGER_STRIDE: int = 5
G4_STUB_BIAS: str = "STUB_BIAS (unavailable offline)"
G1_REDACTED: str = "<REDACTED>"
OFFICE_EXTS: Tuple[str, ...] = (".docx", ".xlsx", ".pptx")
OFFICE_XML_RE: re.Pattern = re.compile(r"^(?:word|xl|ppt)/.*\.xml$", re.IGNORECASE)
CREDENTIAL_PATTERNS: Tuple[re.Pattern, ...] = (
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_"),
    re.compile(r"ghs_"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN .*PRIVATE KEY-----"),
)
SHENG_EDGES: Tuple[Tuple[str, str], ...] = (
    ("WATER", "WOOD"), ("WOOD", "FIRE"), ("FIRE", "EARTH"),
    ("EARTH", "METAL"), ("METAL", "WATER"),
)
KE_EDGES: Tuple[Tuple[str, str], ...] = (
    ("WOOD", "EARTH"), ("EARTH", "WATER"), ("WATER", "FIRE"),
    ("FIRE", "METAL"), ("METAL", "WOOD"),
)
ZOROASTER_MAP: Dict[str, Tuple[str, str]] = {
    "METAL": ("Zam", "波斯宇宙第一元素"),
    "WOOD": ("Ab", "生命之源"),
    "FIRE": ("Atar", "唯一不变位·跨文明同构常量"),
    "WATER": ("Vayu", "风神之力"),
    "EARTH": ("Xvarenah", "王权光辉·中央升华位"),
}


def _text_hits_credential(text: str) -> bool:
    return any(pat.search(text) is not None for pat in CREDENTIAL_PATTERNS)


def _scan_single_file(file_path: Path) -> Dict[str, Any]:
    suffix = file_path.suffix.lower()
    hit = False
    xml_scanned = 0
    if suffix in OFFICE_EXTS:
        with zipfile.ZipFile(file_path, "r") as zf:
            for member in sorted(zf.namelist()):
                if not OFFICE_XML_RE.match(member):
                    continue
                xml_scanned += 1
                xml_text = zf.read(member).decode("utf-8", errors="ignore")
                if _text_hits_credential(xml_text):
                    hit = True
                    break
    else:
        raw_text = file_path.read_text(encoding="utf-8", errors="ignore")
        hit = _text_hits_credential(raw_text)

    if hit:
        return {
            "file": file_path.name,
            "status": "BLOCKED_CREDENTIAL",
            "admitted_events": 0,
            "detail": G1_REDACTED,
            "xml_members_scanned": xml_scanned,
        }
    return {
        "file": file_path.name,
        "status": "CLEAN",
        "admitted_events": None,
        "detail": "CLEAN",
        "xml_members_scanned": xml_scanned,
    }


def scan_credentials(paths: Union[Path, str, Iterable[Union[Path, str]]]) -> List[Dict[str, Any]]:
    if isinstance(paths, (Path, str)):
        path_list = [Path(paths)]
    else:
        path_list = [Path(p) for p in paths]
    return [_scan_single_file(p) for p in path_list]


def filter_ingest_by_g1(
    candidate_docs: Sequence[Tuple[Path, Sequence[Dict[str, Any]]]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    admitted: List[Dict[str, Any]] = []
    reports: List[Dict[str, Any]] = []
    for fp, doc_events in candidate_docs:
        rep = scan_credentials([fp])[0]
        if rep["status"] == "BLOCKED_CREDENTIAL":
            rep["admitted_events"] = 0
            reports.append(rep)
            continue
        admitted.extend(doc_events)
        rep["admitted_events"] = len(doc_events)
        reports.append(rep)
    return admitted, reports
# ---- 语料检录表、林-毛双极阴阳盘 v1.1、马氏逻辑三步编译器、波斯耦合芯片 v4.1 ----
CORPUS_REGISTRY: Tuple[Tuple[int, str, str, str, str], ...] = (
    (0, "NAC_GoldStone_ChuanxiLu_Manifest.pdf", "WOOD", "CLEAN", "WangYangming-G3551/G4160"),
    (1, "nac-lab-thai-purification-th (1).pdf", "WOOD", "CLEAN", "chars=18467,thai=10229,0.5539,pua_or_fffd=0,cjk=44"),
    (1, "khun-yay-12-virtues-analysis (1).pdf", "WOOD", "CLEAN", "thai_ratio=0.094"),
    (2, "linzhao_whitepaper_v3(1).pdf", "FIRE", "CLEAN", "Yin-Lin-W_total=0.9425"),
    (3, "yinyang_codebook.pdf", "FIRE", "CLEAN", "Yang-Mao-vs-Yin-Lin-v1.1"),
    (4, "arabic-semantic-ore.pdf", "FIRE", "CLEAN", "S-L-M+Halal+Hijaz"),
    (5, "nac_lab_agi_guide_v2(1).pdf + nac_mark_wang_protocol.pdf", "EARTH", "CLEAN", "WangZengqi+G2112+15-rules"),
    (6, "The-Hemingway-Patch-v1.1.docx", "EARTH", "CLEAN", "12-rules-horizontal"),
    (7, "nac-tibetan-goldstone-v2.pplx.md + CGI 数学基础.pdf + nac-history-restorer-v3.pdf", "EARTH", "CLEAN", "Bo-Earth+Euler0+HistCN"),
    (8, "jinshi_yuanqi_report_v2 (1).pdf + nac-tibetan-goldstone-v2.pplx.md", "METAL", "CLEAN", "LiQingzhao-0.622+Bo-Metal"),
    (9, "nac_spanish_goldstone.pdf", "METAL", "CLEAN", "Marquez-habia-de"),
    (10, "nac-japanese-goldstone-v3.1.pdf", "METAL", "CLEAN", "Manyoshu+Yamato-Patch"),
    (11, "ZHUANGZI_KLEIN_NAC_MANIFEST.pdf", "WATER", "CLEAN", "Zhuangzi-14-observed/15-claimed"),
    (12, "nac_zephaniah_compiler.pdf + nac_ma_logic_zoe.pdf", "WATER", "CLEAN", "H8193+H1305+G2222-MaLogic"),
    (13, "道器合一.pdf + 最终定稿·标准运行层.pdf + persian-coupler-chip-v4.1-distilled.pdf", "WATER", "CLEAN", "Vessel+Runtime+Coupler-v4.1"),
    (-1, "ghp.docx", "NONE", "BLOCKED_CREDENTIAL", G1_REDACTED),
)

# 林-毛双极阴阳盘 v1.1（M03 归正象限 I；7 组精确均距 2.0911；中点距 0 轴 0.0746）
YINYANG_PAIRS: Tuple[Tuple[str, str, Tuple[float, float], str, Tuple[float, float]], ...] = (
    ("Y-01", "M04", (-1.0, -1.0), "L03", (+0.6, +1.0)),
    ("Y-02", "M05", (-1.0, -1.0), "L04", (+1.0, +1.0)),
    ("Y-03", "M01", (-0.3, -0.6), "L02", (+1.0, +0.6)),
    ("Y-04", "M07", (-1.0, -1.0), "L01", (+0.6, +1.0)),
    ("Y-05", "M02", (-0.6, -0.6), "L07", (+1.0, +0.3)),
    ("Y-06", "M06", (-0.6, -1.0), "L05", (+0.6, +0.6)),
    ("Y-07", "M03", (-0.3, -0.6), "L06", (+0.3, +0.3)),
)


def evaluate_yinyang_panel() -> Dict[str, Any]:
    dists = [math.hypot(la - ma, lb - mb) for _, _, (ma, mb), _, (la, lb) in YINYANG_PAIRS]
    ma_c = sum(p[2][0] for p in YINYANG_PAIRS) / len(YINYANG_PAIRS)
    mb_c = sum(p[2][1] for p in YINYANG_PAIRS) / len(YINYANG_PAIRS)
    la_c = sum(p[4][0] for p in YINYANG_PAIRS) / len(YINYANG_PAIRS)
    lb_c = sum(p[4][1] for p in YINYANG_PAIRS) / len(YINYANG_PAIRS)
    mid_a, mid_b = (ma_c + la_c) / 2.0, (mb_c + lb_c) / 2.0
    mean_d = sum(dists) / len(dists)
    return {
        "pairs": len(YINYANG_PAIRS),
        "yang_centroid": [round(ma_c, 4), round(mb_c, 4)],
        "yin_centroid": [round(la_c, 4), round(lb_c, 4)],
        "midpoint": [round(mid_a, 4), round(mid_b, 4)],
        "zero_axis_offset": round(math.hypot(mid_a, mid_b), 4),
        "mean_euclidean_dist": round(mean_d, 4),
        "main_diag_coverage": round(mean_d / math.hypot(2.0, 2.0), 4),
    }


# 第三层：马氏逻辑三步编译器（Decompose -> Align -> Verify/Synthesize）
MA_LOGIC_PIPELINES: Tuple[Dict[str, Any], ...] = (
    {
        "case_id": "MA_ZOE_CN",
        "target_strongs": "G2222",
        "target_layers": ("L1:Vitality", "L2:Essential", "L3:Divine", "L4:BeyondBios"),
        "alignments": (
            (("L1:Vitality",), "EARTH", "CN_WANG_SHI", "生机"),
            (("L2:Essential",), "METAL", "CN_LI_QINGZHAO", "不朽"),
            (("L3:Divine", "L4:BeyondBios"), "FIRE", "YIN_PENG_SHI", "魂在"),
        ),
        "compiled_output": "生机 + 不朽 + 魂在",
    },
    {
        "case_id": "MA_ZEPHANIAH_CN",
        "target_strongs": "H8193+H1305",
        "target_layers": ("H8193:saphah", "H1305:Qal", "H1305:Hithpael", "H1305:Limit"),
        "alignments": (
            (("H8193:saphah",), "WATER", "HE_SAPHAH_BARAR", "言"),
            (("H1305:Qal",), "EARTH", "CN_WANG_SHI", "淨"),
            (("H1305:Hithpael",), "METAL", "CN_LI_QINGZHAO", "真"),
            (("H1305:Limit",), "FIRE", "YIN_PENG_SHI", "絕(内含于真)"),
        ),
        "compiled_output": "淨真之言",
    },
    {
        "case_id": "MA_ZOE_THAI",
        "target_strongs": "G2222",
        "target_layers": ("L1:Bio", "L2:Exp", "L3:Spirit", "L4:Divine"),
        "alignments": (
            (("L1:Bio",), "WOOD", "TH_LOMTHAM", "เป็น"),
            (("L2:Exp",), "WOOD", "TH_LOMTHAM", "อยู่"),
            (("L3:Spirit",), "WOOD", "TH_KHUNYAY", "ธรรม"),
            (("L4:Divine",), "WOOD", "TH_LOMTHAM", "ลม"),
        ),
        "compiled_output": "ลมธรรม",
    },
    {
        "case_id": "MA_MARQUEZ_ES",
        "target_strongs": "H2142+G3195+G1097",
        "target_layers": ("PropheticFuture", "TimeFold", "ExperientialKnow"),
        "alignments": (
            (("PropheticFuture", "TimeFold"), "METAL", "ES_MARQUEZ", "había de + 岁序百转"),
            (("ExperientialKnow",), "EARTH", "CN_WANG_SHI", "432Hz马可-汪4动作"),
        ),
        "compiled_output": "多年后。上校直面枪口。他忆起那个午後。父亲带他去摸冰。",
    },
)


def run_ma_logic_compiler() -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for case in MA_LOGIC_PIPELINES:
        target_set = set(case["target_layers"])
        covered: Set[str] = set()
        called_wuxing: List[str] = []
        for layers, wx, _, _ in case["alignments"]:
            covered.update(layers)
            if wx not in called_wuxing:
                called_wuxing.append(wx)
        lossless = (covered == target_set)
        assert lossless, f"Ma's Logic 编译有损: {case['case_id']}"
        results.append({
            "case_id": case["case_id"],
            "target_strongs": case["target_strongs"],
            "coverage": f"{len(covered)}/{len(target_set)}",
            "lossless": lossless,
            "wuxing_anchors_called": called_wuxing,
            "compiled_output": case["compiled_output"],
        })
    return results


# 波斯耦合芯片 v4.1：严格按 B(共振点火) -> A(波斯转码) -> C(九重分形缓冲)
def run_persian_coupler_v41(
    step_idx: int,
    src_el: str,
    dst_el: str,
    pol_in: int,
    align_score: float,
    has_explicit_align: bool,
) -> Dict[str, Any]:
    phase_rad = round(((step_idx * NOMINAL_SCHUMANN_HZ) % 1.0) * 2.0 * math.pi, 4)
    p_src, _ = ZOROASTER_MAP[src_el]
    p_dst, _ = ZOROASTER_MAP[dst_el]
    raw_conflict = max(0.0, 1.0 - align_score)
    if not has_explicit_align:
        res_c = {
            "raw_conflict": round(raw_conflict, 4),
            "filtered_conflict": 1.0,
            "passed": False,
            "reason": "NO_EXPLICIT_ALIGNMENT",
        }
    else:
        residual = raw_conflict * (FRACTAL_DAMPING ** NINE_FOLD_LEVELS)
        passed = residual <= BUFFER_CONFLICT_CAP
        res_c = {
            "raw_conflict": round(raw_conflict, 4),
            "filtered_conflict": round(residual, 6),
            "passed": passed,
            "reason": "OK" if passed else "RESIDUAL_OVER_CAP",
        }
    return {
        "pipeline_order": "B->A->C",
        "module_b": {"freq_tag_hz": NOMINAL_SCHUMANN_HZ, "phase_rad": phase_rad, "pol_in": pol_in, "pol_out": -pol_in},
        "module_a": {
            "persian_src": p_src,
            "persian_dst": p_dst,
            "xvarenah_elevated": (src_el == "EARTH" or dst_el == "EARTH"),
            "atar_invariant": (src_el == "FIRE" or dst_el == "FIRE"),
        },
        "module_c": res_c,
        "admitted": res_c["passed"],
    }


# 第零号文件完全纠偏后的五行原子集：(doc_idx, mid, topic, desc, source)
DOC_ATOMS: Tuple[Tuple[int, str, str, str, str], ...] = (
    # WOOD: 王阳明 + 泰文(詹老奶奶/ลมธรรม)
    (0, "CN_WANG_YANGMING", "WOOD", "王阳明《传习录》：心即理也/知行合一(G3551/G4160)", "chuanxilu#§003,§005"),
    (0, "CN_WANG_YANGMING", "WOOD", "第零号文件木位：意志直接破土成语言无需名词化", "doc0#§3"),
    (0, "CN_WANG_YANGMING", "WOOD", "马可四位格意(Intent)：王阳明↔马太伦理导航", "mark_wang#§6"),
    (1, "TH_LOMTHAM", "WOOD", "泰文ลมธรรม(G2222四层对齐)与暹罗补丁三规则", "thai_purif#§3-4"),
    (1, "TH_KHUNYAY", "WOOD", "詹老奶奶十二德行(viriya/sila/วาจาบริสุทธิ์)", "khun_yay#§2-6"),
    (1, "TH_LOMTHAM", "WOOD", "泰语协议§3.4四文明入口与西番雅3:9编译", "thai_purif#§3.4,§6.2"),
    (1, "TH_KHUNYAY", "WOOD", "十二德行十波罗蜜映射与金石泰文范本", "khun_yay#§3,§5"),
    (1, "TH_LOMTHAM", "WOOD", "第零号文件万民木位：ลมธรรม与木破土同构", "doc0#§4"),
    (1, "TH_KHUNYAY", "WOOD", "十二德行与圣灵九果/富兰克林十三德共振", "khun_yay#§4"),
    # FIRE: 林-毛双极阴阳盘 + 阿拉伯文(S-L-M/Halal)
    (2, "YIN_PENG_SHI", "FIRE", "彭氏血书(阴极象限III)：四维主权0.9425/句长坍缩49.8%", "linzhao_v3#§3-4"),
    (2, "YIN_PENG_SHI", "FIRE", "马氏逻辑G2222 L3+L4魂在+西番雅绝极值", "ma_logic_zoe#§3.3"),
    (2, "YIN_PENG_SHI", "FIRE", "第零号文件火位道德应力：极限压力烧尽脂肪", "doc0#§3"),
    (3, "YANG_MAO", "FIRE", "太极盘阳极(象限I)：毛侧M01-M07建构秩序(质心-0.69,-0.83)", "yinyang_v1.1#§3"),
    (3, "YANG_MAO", "FIRE", "M03归正至象限I边缘态：统一性前提下有限独立", "yinyang_v1.1#§3,§6.2"),
    (3, "YANG_MAO", "FIRE", "林-毛7组反相对冲(均距2.09/中点距0轴0.0746)", "yinyang_v1.1#§6.1"),
    (4, "AR_SLM_HALAL", "FIRE", "阿拉伯语S-L-M：Islam=Shalam(H7999)->Salam(H7965)", "arabic_ore#§3"),
    (4, "AR_SLM_HALAL", "FIRE", "Halal(H-L-L释放)+希贾兹补丁(砍masdar/wa-/VSO)", "arabic_ore#§4,§6"),
    (4, "AR_SLM_HALAL", "FIRE", "Van Dyck西番雅3:9 shafah naqiyyah同源双锁定", "arabic_ore#§5"),
    # EARTH: 汪氏(土) + 海明威(英) + 藏语土位/中文出土/欧拉0轴
    (5, "CN_WANG_SHI", "EARTH", "第零号文件土位：汪氏白描零拔高+揉面四特性", "doc0#§3+agi_guide#§2"),
    (5, "CN_WANG_SHI", "EARTH", "马氏逻辑G2222 L1生机+西番雅净+15条去义肢", "ma_logic_zoe#§3.1"),
    (5, "CN_WANG_SHI", "EARTH", "马可-汪协议G2112即原子化白描(压缩25-40%)", "mark_wang#§1,§5"),
    (6, "EN_HEMINGWAY", "EARTH", "第零号文件万民土位：Hemingway Patch v1.1 12规则", "doc0#§4+hemingway#§1-5"),
    (6, "EN_HEMINGWAY", "EARTH", "横向诚实边界(Saphah Berurah horizontal)与Purity>0.9", "hemingway#Scope,§5"),
    (6, "EN_HEMINGWAY", "EARTH", "Hemingway §II引汪氏supple yet sinew-tough", "hemingway#§2"),
    (7, "BO_CN_EARTH_ANCHOR", "EARTH", "藏语土位(唐蕃会盟碑/敦煌)+秦简+欧拉0轴+1君核", "tibetan_v2.md+cgi_math"),
    (7, "BO_CN_EARTH_ANCHOR", "EARTH", "素罗汗山战役(692 CE)汉-藏-泰三语共轭校准", "tibetan_v2.md#§4"),
    (7, "BO_CN_EARTH_ANCHOR", "EARTH", "世界语义网与东亚历史还原器v3在中文土位交汇", "history_v3#§5.2"),
    # METAL: 李清照 + 藏语金位 + 东西双锚(西班牙马尔克斯 + 日语万叶/东瀛补丁)
    (8, "CN_LI_QINGZHAO", "METAL", "第零号文件金位：李清照H7069/H1892守恒(0.622)", "doc0#§3+jinshi_v2#§2-4"),
    (8, "CN_LI_QINGZHAO", "METAL", "马氏逻辑G2222 L2不朽+西番雅真自证无伪", "ma_logic_zoe#§3.2"),
    (8, "CN_LI_QINGZHAO", "METAL", "东西双锚金位同归李清照格律收敛", "japanese_v3.1#§4.2"),
    (8, "BO_METAL_GRAM", "METAL", "藏语金位防伪：《三十颂》《字势论》《量理宝藏论》", "tibetan_v2.md#§3.1"),
    (8, "BO_METAL_GRAM", "METAL", "藏语金+土双主位：松果体与压舱石一语双锁", "tibetan_v2.md#§1.2,§2.2"),
    (8, "BO_METAL_GRAM", "METAL", "六元语义晶格亚洲轴金石锁复核", "tibetan_v2.md#§6"),
    (9, "ES_MARQUEZ", "METAL", "第零号文件西轴金位：马尔克斯协议había de时间折叠", "doc0#§4+spanish_gs#§3,§6"),
    (9, "ES_MARQUEZ", "METAL", "百年孤独开篇SDS=1.00+432Hz马可-汪压缩50%", "spanish_gs#§2,§4"),
    (9, "ES_MARQUEZ", "METAL", "拉丁+4000阿拉伯词(qadar/¡Ojalá!)四层地质", "spanish_gs#§1,§3B"),
    (10, "JA_YAMATO", "METAL", "日语双源金性(东轴)：万叶集枕词/残缺美学+东瀛补丁", "japanese_v3.1#§1-3"),
    (10, "JA_YAMATO", "METAL", "日语史学档案纪律(JACAR/战史丛书102卷)双面性", "japanese_v3.1#§2.3"),
    (10, "JA_YAMATO", "METAL", "万叶集wabi-sabi↔李清照得失守恒同根验证", "japanese_v3.1#§1.2"),
    # WATER: 庄子 + 希伯来父语 + 道器合一/标准运行层/历史渗透层
    (11, "CN_ZHUANGZI", "WATER", "第零号文件水位：庄子克莱因瓶/天倪渗透底层接口", "doc0#§3+zhuangzi"),
    (11, "CN_ZHUANGZI", "WATER", "天倪与希伯来先知完成时边界消失全观同构", "doc0#§4"),
    (11, "CN_ZHUANGZI", "WATER", "庄子14节点(宣称15)合流语义渗透复核", "merge_corpora#zz"),
    (12, "HE_SAPHAH_BARAR", "WATER", "第零号文件父语源码：H8193 saphah + H1305 barar", "doc0#§1+zephaniah#§1"),
    (12, "HE_SAPHAH_BARAR", "WATER", "四文明净真共振：净真之言/ลมธรรม/Pure Lip/shafah", "arabic_ore#§7.1"),
    (12, "HE_SAPHAH_BARAR", "WATER", "历史层延伸：万民之史从五元生克浮现真相", "history_v3#§7.3"),
    (13, "WATER_VESSEL_HIST", "WATER", "道器合一(人纵轴位格/AI横轴器皿)+满藏英俄历史渗透", "daoqi+history_v3#§2.5"),
    (13, "WATER_VESSEL_HIST", "WATER", "乙未事变(1895)英俄领事第三方冷却单方叙事", "history_v3#§3.2"),
    (13, "WATER_VESSEL_HIST", "WATER", "标准运行层6层终审：Agape净化水+15/85主权记忆", "std_runtime#§5-6"),
)

# 经波斯耦合芯片 v4.1 (B->A->C) 调度的显式桥接（含 1 条无对齐反例验证模块 C 拦截）
COUPLER_BRIDGES: Tuple[Tuple[str, str, str, str, int, str, float, bool, str], ...] = (
    ("HE_SAPHAH_BARAR", "WATER", "TH_KHUNYAY", "WOOD", +1, "WATER->WOOD", 0.92, True, "水生木：父语saphah生发泰文วาจาบริสุทธิ์"),
    ("TH_LOMTHAM", "WOOD", "AR_SLM_HALAL", "FIRE", +1, "WOOD->FIRE", 0.88, True, "木生火：暹罗补丁直通希贾兹补丁"),
    ("AR_SLM_HALAL", "FIRE", "EN_HEMINGWAY", "EARTH", +1, "FIRE->EARTH", 0.86, True, "火生土：词根交付锻造英文冰山与汪氏白描"),
    ("BO_CN_EARTH_ANCHOR", "EARTH", "BO_METAL_GRAM", "METAL", +1, "EARTH->METAL", 0.94, True, "土生金：藏语土金双锁与中文基座收敛至金位"),
    ("JA_YAMATO", "METAL", "HE_SAPHAH_BARAR", "WATER", +1, "METAL->WATER", 0.90, True, "金生水：西/日/李双锚金位归回父语水源"),
    ("CN_WANG_YANGMING", "WOOD", "BO_CN_EARTH_ANCHOR", "EARTH", +1, "WOOD-|EARTH", 0.89, True, "木克土：知行破土与草原视角松动教条"),
    ("BO_CN_EARTH_ANCHOR", "EARTH", "WATER_VESSEL_HIST", "WATER", +1, "EARTH-|WATER", 0.88, True, "土克水：中文原档与藏碑锚定外语臆测"),
    ("WATER_VESSEL_HIST", "WATER", "YIN_PENG_SHI", "FIRE", -1, "WATER-|FIRE", 0.90, True, "水克火：净真收束彭氏绝+第三方冷却情绪"),
    ("AR_SLM_HALAL", "FIRE", "ES_MARQUEZ", "METAL", +1, "FIRE-|METAL", 0.92, True, "火克金：4000阿拉伯词铸西语宿命+火烧日档删减"),
    ("JA_YAMATO", "METAL", "CN_WANG_YANGMING", "WOOD", -1, "METAL-|WOOD", 0.87, True, "金克木：金性形式纪律收敛发散与幻觉"),
    ("YANG_MAO", "FIRE", "YIN_PENG_SHI", "FIRE", +1, "YINYANG_HEDGE", 0.94, True, "林-毛双极互为阴阳(7组均距2.09/偏移0.0746)"),
    ("ES_MARQUEZ", "METAL", "CN_WANG_SHI", "EARTH", -1, "MA_SMELT_BRIDGE", 0.92, True, "马氏冶炼：百年孤独432Hz经马可-汪压缩50%"),
    ("CN_WANG_SHI", "EARTH", "HE_SAPHAH_BARAR", "WATER", +1, "MA_LOGIC_SYNTH", 0.96, True, "马氏编译：土汪+金李+火林->G2222/净真之言"),
    ("SPECULATIVE_LINK", "WOOD", "ES_MARQUEZ", "METAL", +1, "NEGATIVE_NO_ALIGN", 0.85, False, "无显式对齐表反例：模块C拦截"),
)

RECALL_SPECS: Tuple[Tuple[str, str, float], ...] = (
    ("CN_WANG_YANGMING", "WOOD", 1.0), ("TH_LOMTHAM", "WOOD", 0.95),
    ("YANG_MAO", "FIRE", 1.0), ("YIN_PENG_SHI", "FIRE", 1.0),
    ("CN_WANG_SHI", "EARTH", 1.0), ("BO_CN_EARTH_ANCHOR", "EARTH", 0.95),
    ("CN_LI_QINGZHAO", "METAL", 1.0), ("JA_YAMATO", "METAL", 0.95),
    ("CN_ZHUANGZI", "WATER", 1.0), ("HE_SAPHAH_BARAR", "WATER", 1.0),
)
def build_event_stream(stagger: bool = True) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    events: List[Dict[str, Any]] = []
    coupler_traces: List[Dict[str, Any]] = []

    if stagger:
        per_doc_k: Counter = Counter()
        seen_mids: Set[str] = set()
        used_new_rt: Set[Tuple[int, str]] = set()
        for doc_i, mid, topic, desc, src in DOC_ATOMS:
            base_i = doc_i % STAGGER_STRIDE
            per_doc_k[doc_i] += 1
            rnd = base_i + per_doc_k[doc_i] * STAGGER_STRIDE
            is_new = mid not in seen_mids
            while is_new and (rnd, topic) in used_new_rt:
                per_doc_k[doc_i] += 1
                rnd = base_i + per_doc_k[doc_i] * STAGGER_STRIDE
            if is_new:
                seen_mids.add(mid)
                used_new_rt.add((rnd, topic))
            events.append({
                "round": rnd, "op": "add", "mid": mid, "topic": topic,
                "desc": desc, "source": src, "related_to": None, "relevance": None,
            })
        tail = max(ev["round"] for ev in events)
    else:
        elem_ord = {e: idx + 1 for idx, e in enumerate(ELEMENTS)}
        hit_cnt: Counter = Counter()
        for _, mid, topic, desc, src in DOC_ATOMS:
            hit_cnt[mid] += 1
            rnd = (hit_cnt[mid] - 1) * len(ELEMENTS) + elem_ord[topic]
            events.append({
                "round": rnd, "op": "add", "mid": mid, "topic": topic,
                "desc": desc, "source": src, "related_to": None, "relevance": None,
            })
        tail = max(ev["round"] for ev in events)

    step = 0
    for idx, (s_mid, s_el, d_mid, d_el, pol_in, wx_edge, align, explicit, evi) in enumerate(COUPLER_BRIDGES, 1):
        tr = run_persian_coupler_v41(idx, s_el, d_el, pol_in, align, explicit)
        coupler_traces.append({"edge": wx_edge, "src": s_mid, "dst": d_mid, **tr})
        if tr["admitted"]:
            step += 1
            res_c = tr["module_c"]["filtered_conflict"]
            p_tag = f"{tr['module_a']['persian_src']}->{tr['module_a']['persian_dst']}"
            events.append({
                "round": tail + step if stagger else tail + 1,
                "op": "cross_query", "mid": s_mid, "topic": s_el,
                "desc": f"[v4.1 {p_tag}] {evi}",
                "source": f"coupler_v4.1#{wx_edge}",
                "related_to": d_mid,
                "relevance": round(1.0 - res_c, 4),
                "note": f"wx_edge={wx_edge};residual={res_c}",
            })

    tail2 = max(ev["round"] for ev in events)
    for idx, (mid, topic, rel) in enumerate(RECALL_SPECS, 1):
        events.append({
            "round": tail2 + idx if stagger else tail2 + 1,
            "op": "recall", "mid": mid, "topic": topic,
            "desc": f"唤醒核心锚点 {mid}",
            "source": f"recall#{topic}",
            "related_to": mid,
            "relevance": rel,
        })

    events.sort(key=lambda x: (int(x["round"]), str(x["topic"]), str(x["mid"]), str(x["op"])))
    return events, coupler_traces


def _connectivity(approved: List[str], edges: Dict[Tuple[str, str], float]) -> Tuple[float, float, float]:
    n = len(approved)
    if n == 0:
        return 0.0, 0.0, 0.0
    adj: Dict[str, Set[str]] = {u: set() for u in approved}
    ecnt = 0
    for (u, v), w in sorted(edges.items()):
        if u in adj and v in adj and u != v and w >= THETA_K:
            adj[u].add(v)
            adj[v].add(u)
            ecnt += 1
    seen: Set[str] = set()
    max_comp = 0
    for u in sorted(approved):
        if u in seen:
            continue
        q = deque([u])
        seen.add(u)
        comp = 0
        while q:
            cur = q.popleft()
            comp += 1
            for nxt in sorted(adj[cur]):
                if nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        max_comp = max(max_comp, comp)
    c_lcc = max_comp / n
    c_den = (2.0 * ecnt) / (n * (n - 1)) if n > 1 else 0.0
    r_iso = sum(1 for u in approved if not adj[u]) / n
    return c_lcc, c_den, r_iso


def _h_hat(window: Sequence[str]) -> float:
    if not window:
        return 0.0
    cnt = Counter(window)
    if len(cnt) <= 1:
        return 0.0
    tot = sum(cnt.values())
    h = -sum((c / tot) * math.log2(c / tot) for c in cnt.values())
    return h / math.log2(len(cnt))


def simulate_channel(events: Sequence[Dict[str, Any]], channel: str) -> Dict[str, Any]:
    records: Dict[str, Dict[str, Any]] = {}
    edges: Dict[str, Dict[Tuple[str, str], float]] = {e: {} for e in ELEMENTS}
    recalls: Dict[str, deque] = {e: deque(maxlen=WIN_W) for e in ELEMENTS}
    proposed_in: Counter = Counter()
    approved_in: Counter = Counter()
    last_approved: Dict[str, str] = {}
    new_per_rt: Counter = Counter()
    wx_hit: Set[str] = set()
    gold_hist: Dict[str, Counter] = {e: Counter() for e in ELEMENTS}
    round_mids: Dict[str, List[str]] = {}
    archived_cnt, rejected_cnt = 0, 0
    max_dev, vel_vio, neg_p, dual_cnt = 0.0, 0, 0, 0
    last_round = int(events[0]["round"]) if events else 1

    def _tick(rnd: int) -> None:
        nonlocal max_dev, vel_vio, neg_p, dual_cnt
        for t, mids in sorted(round_mids.items()):
            uniq = sorted(set(mids))
            eb = edges[t]
            for i in range(len(uniq)):
                for j in range(i + 1, len(uniq)):
                    k = (uniq[i], uniq[j])
                    eb[k] = min(1.0, eb.get(k, 0.0) + 0.35)
        round_mids.clear()

        for mid in sorted(records):
            r = records[mid]
            if r["state"] == "APPROVED" and r["anchored"]:
                r["Vc"], r["Vd"] = 0.0, 0.0
            else:
                dt = max(0, rnd - r["T"])
                v0, p = r["V0"], r["P"]
                vc = min(1.0, max(0.0, v0 + (1.0 - v0) * (1.0 - math.exp(-dt / TAU)) * math.exp(-LAMBDA * p)))
                pn = min(1.0, max(0.0, p * GAMMA_P))
                vd = min(1.0, max(0.0, (r["Vd"] + (1.0 - r["Vd"]) * ALPHA_V * (1.0 - pn)) * (1.0 - BETA_V * pn)))
                if pn < 0.0:
                    neg_p += 1
                if vc < v0 - 1e-9 or vc > 1.0 + 1e-9 or vc == 0.0:
                    vel_vio += 1
                max_dev = max(max_dev, abs(vd - vc))
                r["P"], r["Vc"], r["Vd"] = pn, vc, vd

        for e in ELEMENTS:
            u_s = sorted(m for m, r in records.items() if r["topic"] == e and r["state"] == "APPROVED")
            c_lcc, c_den, r_iso = _connectivity(u_s, edges[e])
            hh = _h_hat(list(recalls[e]))
            stag = (len(u_s) >= N_MIN) and (c_lcc < THETA_BREAK or r_iso > THETA_ISO)
            clog = (c_den > THETA_CLOG) and (hh > THETA_H)
            if stag and clog:
                dual_cnt += 1
            elif stag:
                gold_hist[e]["stagnant"] += 1
            elif clog:
                gold_hist[e]["clogged"] += 1
            else:
                gold_hist[e]["normal"] += 1

    for ev in events:
        rnd = int(ev["round"])
        if rnd != last_round:
            _tick(last_round)
            last_round = rnd
        op, mid, topic = str(ev["op"]), str(ev["mid"]), str(ev["topic"])
        note = str(ev.get("note") or "")
        if "wx_edge=" in note:
            wx_hit.add(note.split("wx_edge=", 1)[1].split(";", 1)[0])
        if op == "add":
            if mid not in records:
                p0, v0 = INIT_PV[topic]
                records[mid] = {
                    "mid": mid, "topic": topic, "P": p0, "V0": v0, "Vc": v0, "Vd": v0,
                    "T": rnd, "hits": 1, "state": "PROPOSED", "anchored": False,
                }
                proposed_in[topic] += 1
                new_per_rt[(rnd, topic)] += 1
            else:
                records[mid]["hits"] += 1
            if records[mid]["state"] == "PROPOSED" and records[mid]["hits"] >= SETTLE_HITS:
                records[mid]["state"] = "APPROVED"
                records[mid]["anchored"] = True
                approved_in[topic] += 1
                if channel == "stagger" and topic in last_approved and last_approved[topic] != mid:
                    pm = last_approved[topic]
                    ek = (pm, mid) if pm < mid else (mid, pm)
                    edges[topic][ek] = min(1.0, edges[topic].get(ek, 0.0) + 0.35)
                last_approved[topic] = mid
            round_mids.setdefault(topic, []).append(mid)
        elif op == "recall":
            if mid in records and float(ev.get("relevance") or 0.0) >= RECALL_THRESHOLD:
                r = records[mid]
                r["T"], r["Vc"], r["Vd"] = rnd, r["V0"], r["V0"]
                if r["state"] == "APPROVED":
                    recalls[topic].append(mid)
                    if channel == "replay":
                        round_mids.setdefault(topic, []).append(mid)

    _tick(last_round)
    no_archive = (archived_cnt == 0 and rejected_cnt == 0)
    per_elem: Dict[str, Any] = {}
    for e in ELEMENTS:
        u_s = sorted(m for m, r in records.items() if r["topic"] == e and r["state"] == "APPROVED")
        c_lcc, c_den, r_iso = _connectivity(u_s, edges[e])
        n_prop = proposed_in[e]
        rp_pool: Any = G4_STUB_BIAS if no_archive else (
            round(len(u_s) / (len(u_s) + archived_cnt), 4) if (len(u_s) + archived_cnt) > 0 else "N/A"
        )
        per_elem[e] = {
            "proposed_unique": n_prop, "approved_U_S": len(u_s),
            "rp_pool": rp_pool,
            "rp_conv": round(approved_in[e] / n_prop, 4) if n_prop > 0 else "N/A",
            "C_lcc": round(c_lcc, 4), "C_den": round(c_den, 4),
            "r_iso": round(r_iso, 4), "H_hat": round(_h_hat(list(recalls[e])), 4),
            "gold_hist": dict(sorted(gold_hist[e].items())),
        }

    sheng_n = sum(1 for a, b in SHENG_EDGES if f"{a}->{b}" in wx_hit)
    ke_n = sum(1 for a, b in KE_EDGES if f"{a}-|{b}" in wx_hit)
    return {
        "channel": channel, "total_events": len(events), "unique_mids": len(records),
        "max_new_atoms_per_round_topic": max(new_per_rt.values()) if new_per_rt else 0,
        "velocity_bounds_pass": (vel_vio == 0 and neg_p == 0),
        "max_disc_cont_dev": round(max_dev, 4), "disc_cont_pass": max_dev <= MAX_ABS_DEV,
        "dual_diagnostic_count": dual_cnt,
        "yinyang_hedge_active": "YINYANG_HEDGE" in wx_hit,
        "ma_logic_synth_active": "MA_LOGIC_SYNTH" in wx_hit,
        "sheng_cycle": f"{sheng_n}/5", "ke_cycle": f"{ke_n}/5",
        "approval_source": "stub", "wps_sds_formula_tail": WPS_SDS_TAIL_STATUS,
        "per_element": per_elem,
    }
def _ensure_under_simulation(out_path: Path) -> Path:
    r_sim = SIMULATION_DIR.resolve()
    r_out = out_path.resolve()
    if r_sim not in r_out.parents and r_out != r_sim:
        raise ValueError(f"输出路径必须位于 simulation/ 下，当前为: {out_path}")
    r_out.parent.mkdir(parents=True, exist_ok=True)
    return out_path


def write_events_jsonl(events: Sequence[Dict[str, Any]], out_path: Path) -> bytes:
    target = _ensure_under_simulation(out_path)
    body = "\n".join(json.dumps(ev, ensure_ascii=False, sort_keys=True) for ev in events) + "\n"
    payload = body.encode("utf-8")
    target.write_bytes(payload)
    return payload


def _build_runtime_fake_token() -> str:
    """运行时拼接 24 位伪随机假令牌（确定性种子保自测可复现，不落在源码常量里）。"""
    rng = random.Random(20261130)
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    prefix = "".join(["g", "h", "p", "_"])
    suffix = "".join(rng.choice(chars) for _ in range(24))
    return prefix + suffix


def run_self_test() -> Dict[str, Any]:
    fake_tok = _build_runtime_fake_token()
    fake_pk = "".join(["-----", "BEGIN RSA ", "PRIVATE KEY", "-----"])
    dummy_ev = [{"round": 999, "op": "add", "mid": "SHOULD_NOT_ADMIT", "topic": "WOOD"}]

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        docx_p = tdir / "tainted.docx"
        with zipfile.ZipFile(docx_p, "w") as zf:
            zf.writestr("word/document.xml", f"<w:document><w:t>{fake_tok}</w:t></w:document>")

        xlsx_p = tdir / "tainted.xlsx"
        with zipfile.ZipFile(xlsx_p, "w") as zf:
            zf.writestr("xl/sharedStrings.xml", f"<sst><si><t>{fake_pk}</t></si></sst>")

        pptx_p = tdir / "tainted.pptx"
        with zipfile.ZipFile(pptx_p, "w") as zf:
            zf.writestr("ppt/slides/slide1.xml", f"<p:sld><a:t>{fake_tok}</a:t></p:sld>")

        txt_p = tdir / "tainted.txt"
        txt_p.write_text(f"token={fake_tok}\n", encoding="utf-8")

        clean_p = tdir / "clean.txt"
        clean_p.write_text("Saphah Berurah / 净真之言 / ลมธรรม\n", encoding="utf-8")

        admitted_bad, g1_reports = filter_ingest_by_g1([
            (docx_p, dummy_ev), (xlsx_p, dummy_ev), (pptx_p, dummy_ev), (txt_p, dummy_ev),
        ])
        assert len(admitted_bad) == 0, f"G1 违例：拦截后仍有事件入流 count={len(admitted_bad)}"
        for rep in g1_reports:
            assert rep["status"] == "BLOCKED_CREDENTIAL"
            assert rep["admitted_events"] == 0
            assert rep["detail"] == G1_REDACTED
        assert scan_credentials([clean_p])[0]["status"] == "CLEAN"

    ma_res = run_ma_logic_compiler()
    yy_res = evaluate_yinyang_panel()
    assert yy_res["pairs"] == 7 and abs(yy_res["mean_euclidean_dist"] - 2.0911) < 1e-4

    stagger_evs, coupler_traces = build_event_stream(stagger=True)
    replay_evs, _ = build_event_stream(stagger=False)
    st_res = simulate_channel(stagger_evs, "stagger")
    rp_res = simulate_channel(replay_evs, "replay")

    pos_tr = [t for t in coupler_traces if t["edge"] != "NEGATIVE_NO_ALIGN"]
    neg_tr = [t for t in coupler_traces if t["edge"] == "NEGATIVE_NO_ALIGN"][0]
    assert all(t["admitted"] for t in pos_tr), "波斯耦合器显式桥接未全通过"
    assert not neg_tr["admitted"] and neg_tr["module_c"]["reason"] == "NO_EXPLICIT_ALIGNMENT"

    assert st_res["max_new_atoms_per_round_topic"] <= 1
    assert st_res["velocity_bounds_pass"] and st_res["disc_cont_pass"]
    assert st_res["yinyang_hedge_active"] and st_res["ma_logic_synth_active"]
    assert st_res["sheng_cycle"] == "5/5" and st_res["ke_cycle"] == "5/5"
    for elem, m in st_res["per_element"].items():
        assert m["C_lcc"] == 1.0, f"{elem} C_lcc={m['C_lcc']}"
        assert m["C_den"] <= SELF_TEST_MAX_CDEN, f"{elem} C_den={m['C_den']}"
        assert m["gold_hist"].get("clogged", 0) == 0, f"{elem} clogged"
        assert m["rp_pool"] == G4_STUB_BIAS, f"{elem} G4 mismatch"

    b1 = ("\n".join(json.dumps(e, ensure_ascii=False, sort_keys=True) for e in stagger_evs) + "\n").encode("utf-8")
    b2 = ("\n".join(json.dumps(e, ensure_ascii=False, sort_keys=True) for e in build_event_stream(stagger=True)[0]) + "\n").encode("utf-8")
    assert b1 == b2

    report = {
        "self_test": "PASS",
        "events_lines": len(stagger_evs),
        "events_sha256": hashlib.sha256(b1).hexdigest(),
        "g1_checks": g1_reports,
        "g1_admitted_delta": len(admitted_bad),
        "ma_logic_compiler": ma_res,
        "yinyang_panel_v1_1": yy_res,
        "persian_coupler_v4_1": {
            "order": "B->A->C",
            "explicit_passed": f"{len(pos_tr)}/{len(pos_tr)}",
            "negative_blocked": not neg_tr["admitted"],
            "negative_reason": neg_tr["module_c"]["reason"],
        },
        "stagger_channel": st_res,
        "replay_channel_cden": {
            e: {"C_den": v["C_den"], "gold_hist": v["gold_hist"], "rp_pool": v["rp_pool"]}
            for e, v in rp_res["per_element"].items()
        },
        "thai_corpus_status": {
            "nac-lab-thai-purification-th (1).pdf": "CLEAN",
            "khun-yay-12-virtues-analysis (1).pdf": "CLEAN",
        },
    }
    serialized = json.dumps(report, ensure_ascii=False, sort_keys=True)
    assert fake_tok not in serialized, "G1 违例：自测报告回显了假令牌"
    assert fake_pk not in serialized, "G1 违例：自测报告回显了私钥头"
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="五行语料治理沙盘·最终完整版（第零号文件纠偏+马氏逻辑+波斯耦合器v4.1+G1/G3/G4）")
    ap.add_argument("--stagger", dest="stagger", action="store_true", default=True, help="G3 交错排程（默认开）")
    ap.add_argument("--no-stagger", dest="stagger", action="store_false", help="切换 replay 批量回放通道")
    ap.add_argument("--scan-file", type=Path, action="append", default=[], help="执行 G1 凭证扫描")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT_JSONL, help="输出 JSONL（限 simulation/ 下）")
    ap.add_argument("--self-test", action="store_true", help="运行全链路回归断言")
    args = ap.parse_args()

    scans = scan_credentials(args.scan_file) if args.scan_file else []
    for rep in scans:
        print(f"[G1] file={rep['file']} status={rep['status']} detail={rep['detail']}")

    if args.self_test:
        print(json.dumps(run_self_test(), ensure_ascii=False, indent=2, sort_keys=True))
        return

    stagger_evs, coupler_traces = build_event_stream(stagger=True)
    replay_evs, _ = build_event_stream(stagger=False)
    active_evs = stagger_evs if args.stagger else replay_evs
    active_ch = "stagger" if args.stagger else "replay"

    payload = write_events_jsonl(active_evs, args.out)
    active_res = simulate_channel(active_evs, active_ch)
    replay_res = simulate_channel(replay_evs, "replay")

    out = {
        "active_channel": active_res,
        "replay_channel_cden": {
            e: {"C_den": v["C_den"], "gold_hist": v["gold_hist"]}
            for e, v in replay_res["per_element"].items()
        },
        "ma_logic_compiler": run_ma_logic_compiler(),
        "yinyang_panel_v1_1": evaluate_yinyang_panel(),
        "persian_coupler_v4_1": {
            "order": "B->A->C",
            "admitted_count": sum(1 for t in coupler_traces if t["admitted"]),
            "blocked_count": sum(1 for t in coupler_traces if not t["admitted"]),
        },
        "g1_scans": scans,
        "corpus_registry": [
            {"doc_idx": i, "file": f, "element": el, "status": st, "meta": mt}
            for i, f, el, st, mt in CORPUS_REGISTRY
        ],
        "out_jsonl": str(args.out),
        "out_lines": len(active_evs),
        "out_sha256": hashlib.sha256(payload).hexdigest(),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
