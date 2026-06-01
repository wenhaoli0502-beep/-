"""覆盖率基线测试：用 高中必背 75 首古诗 的代表性句子衡量翻译质量"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.poem_translator import translate_imagery

# 代表性句子（覆盖各类意象）
CORPUS = [
    # 山水自然
    ("床前明月光", ["明月", "月光"]),
    ("疑是地上霜", ["霜"]),
    ("举头望明月", ["明月", "望"]),
    ("低头思故乡", ["故乡"]),
    ("白日依山尽", ["白日", "山"]),
    ("黄河入海流", ["黄河", "海", "流"]),
    ("欲穷千里目", ["千里目", "远"]),
    ("更上一层楼", ["楼"]),
    ("两个黄鹂鸣翠柳", ["黄鹂", "翠柳", "鸣"]),
    ("一行白鹭上青天", ["白鹭", "青天"]),
    ("窗含西岭千秋雪", ["窗", "雪"]),
    ("门泊东吴万里船", ["门", "船"]),
    # 古风意境
    ("空山新雨后", ["空山", "雨"]),
    ("天气晚来秋", ["秋"]),
    ("明月松间照", ["明月", "松"]),
    ("清泉石上流", ["清泉", "石", "流"]),
    ("竹喧归浣女", ["竹", "归"]),
    ("莲动下渔舟", ["莲", "渔舟"]),
    # 边塞 / 苍凉
    ("大漠孤烟直", ["大漠", "孤烟", "烟"]),
    ("长河落日圆", ["长河", "落日"]),
    ("羌笛何须怨杨柳", ["羌笛", "笛", "杨柳"]),
    ("春风不度玉门关", ["春风", "玉门"]),
    # 思乡 / 离别
    ("烽火连三月", ["烽火"]),
    ("家书抵万金", ["家书"]),
    ("白头搔更短", ["白头"]),
    ("浑欲不胜簪", []),  # 难翻译
    ("枯藤老树昏鸦", ["枯藤", "老树", "昏鸦"]),
    ("小桥流水人家", ["小桥", "流水", "人家"]),
    ("古道西风瘦马", ["古道", "西风", "瘦马"]),
    ("夕阳西下", ["夕阳"]),
    ("断肠人在天涯", ["断肠", "天涯"]),
    # 春景
    ("春眠不觉晓", ["春"]),
    ("处处闻啼鸟", ["啼鸟", "啼", "鸟"]),
    ("夜来风雨声", ["风", "雨", "夜"]),
    ("花落知多少", ["花落"]),
    # 月色
    ("海上生明月", ["海", "明月"]),
    ("天涯共此时", ["天涯"]),
    ("举杯邀明月", ["举杯", "明月"]),
    ("对影成三人", []),
    # 苏轼
    ("明月几时有", ["明月"]),
    ("把酒问青天", ["把酒", "青天"]),
    ("但愿人长久", []),  # 抽象情感
    ("千里共婵娟", ["千里", "婵娟"]),
    # 王之涣 / 王翰
    ("葡萄美酒夜光杯", ["葡萄", "美酒", "夜光杯"]),
    ("欲饮琵琶马上催", ["琵琶", "马"]),
    # 杜甫 / 李白
    ("两岸青山相对出", ["两岸", "青山"]),
    ("孤帆一片日边来", ["孤帆", "日"]),
    ("故人西辞黄鹤楼", ["故人", "黄鹤楼"]),
    ("烟花三月下扬州", ["烟花", "扬州"]),
    # 自然类
    ("接天莲叶无穷碧", ["接天", "莲叶", "碧"]),
    ("映日荷花别样红", ["映日", "荷花", "红"]),
]


def main():
    total_keywords = 0
    matched_keywords = 0
    untranslated_total = 0
    sentence_results = []

    for sentence, expected_keys in CORPUS:
        out, untranslated = translate_imagery(sentence)
        out_lower = out.lower()
        n_expected = len(expected_keys)
        n_matched = sum(1 for k in expected_keys if any(part in out_lower for part in [k.lower(), k]))
        total_keywords += n_expected
        matched_keywords += n_matched if n_expected else 0
        untranslated_total += len(untranslated)
        coverage = (n_matched / n_expected * 100) if n_expected else 100
        sentence_results.append((sentence, out, expected_keys, n_matched, n_expected, untranslated))

    print(f"{'='*80}")
    print(f"{'句子':<26} {'命中/期望':<10} {'未识别':<8} 输出")
    print(f"{'='*80}")
    for sent, out, expected, n_m, n_e, untr in sentence_results:
        ratio = f"{n_m}/{n_e}" if n_e else "—"
        untr_str = "".join(untr) if untr else "—"
        print(f"{sent:<26} {ratio:<10} {untr_str:<8} {out}")

    overall_kw = (matched_keywords / total_keywords * 100) if total_keywords else 0
    untr_avg = untranslated_total / len(CORPUS) if CORPUS else 0
    print(f"{'='*80}")
    print(f"关键词覆盖率: {matched_keywords}/{total_keywords} = {overall_kw:.1f}%")
    print(f"平均每句未识别字数: {untr_avg:.2f}")


if __name__ == "__main__":
    main()
