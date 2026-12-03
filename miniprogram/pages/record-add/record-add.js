const { request, toMessage } = require('../../utils/request')

// 生成今天的 YYYY-MM-DD，作为日期选择器的默认值
function today() {
  const d = new Date()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

Page({
  data: {
    subject: '',
    minutes: '',
    studyDate: today(),
    note: '',
    loading: false,
    error: '',
    cardOpacity: 0.95
  },

  onShow() {
    const app = getApp()
    this.setData({ cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  onInput(e) {
    this.setData({ [e.currentTarget.dataset.field]: e.detail.value })
  },

  onDateChange(e) {
    this.setData({ studyDate: e.detail.value })
  },

  async submit() {
    const { subject, minutes, studyDate, note } = this.data

    // 前端体验校验；后端 Pydantic 是最后一道兜底
    if (!subject.trim()) return this.setData({ error: '请填写科目' })
    const min = Number(minutes)
    if (!minutes || !Number.isInteger(min) || min < 1 || min > 1440) {
      return this.setData({ error: '时长需为 1–1440 的整数分钟' })
    }
    if (!studyDate) return this.setData({ error: '请选择日期' })

    this.setData({ loading: true, error: '' })
    try {
      await request({
        url: '/api/records',
        method: 'POST',
        data: {
          subject: subject.trim(),
          minutes: min,
          study_date: studyDate,
          note: note.trim()
        }
      })
      // 保存成功返回列表页，列表的 onShow 会自动重新拉取
      wx.navigateBack()
    } catch (err) {
      this.setData({ error: toMessage(err) })
    } finally {
      this.setData({ loading: false })
    }
  }
})
