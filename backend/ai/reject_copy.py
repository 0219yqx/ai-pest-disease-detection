"""User-facing copy for diagnose rejections.

The API keeps a distinct ``reason`` for each check. Titles must not all
collapse to 「未识别到作物」 or 「非农作物」 — low-confidence leaves are not
the same outcome as a non-plant photo or the YOLO ``other`` class.
"""

REJECT_COPY = {
    "not_plant": {
        "title": "这张图看起来不是植物叶片",
        "message": "请对准单片叶子重拍",
    },
    "other_class": {
        "title": "暂无法识别这类图片",
        "message": "请上传常见作物叶片",
    },
    "low_confidence": {
        "title": "把握不够",
        "message": "请换一张更清晰、背景更干净的近距离叶片图",
    },
    "small_gap": {
        "title": "把握不够",
        "message": "请换一张更清晰、背景更干净的近距离叶片图",
    },
    "high_entropy": {
        "title": "把握不够",
        "message": "请换一张更清晰、背景更干净的近距离叶片图",
    },
    "flat_distribution": {
        "title": "把握不够",
        "message": "请换一张更清晰、背景更干净的近距离叶片图",
    },
}


def reject_text(reason):
    item = REJECT_COPY.get(reason) or {
        "title": "这次结果不可靠",
        "message": "请换一张更清晰的作物叶片再试",
    }
    return {
        "title": item["title"],
        "message": item["message"],
        "full": "%s，%s" % (item["title"], item["message"]),
    }
