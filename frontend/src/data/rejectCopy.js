// Keep in sync with backend/ai/reject_copy.py. Diagnose keys off `reason`
// so each rejection has its own title.
export const REJECT_COPY = {
  not_plant: {
    title: '这张图看起来不是植物叶片',
    message: '请对准单片叶子重拍',
  },
  other_class: {
    title: '暂无法识别这类图片',
    message: '请上传常见作物叶片',
  },
  low_confidence: {
    title: '把握不够',
    message: '请换一张更清晰、背景更干净的近距离叶片图',
  },
  small_gap: {
    title: '把握不够',
    message: '请换一张更清晰、背景更干净的近距离叶片图',
  },
  high_entropy: {
    title: '把握不够',
    message: '请换一张更清晰、背景更干净的近距离叶片图',
  },
  flat_distribution: {
    title: '把握不够',
    message: '请换一张更清晰、背景更干净的近距离叶片图',
  },
}

export function rejectCopy(reason, apiMessage) {
  const known = REJECT_COPY[reason]
  if (known) return known
  if (apiMessage) return { title: '这次结果不可靠', message: apiMessage }
  return { title: '这次结果不可靠', message: '请换一张更清晰的作物叶片再试' }
}
