const { request, toMessage } = require('../../utils/request')

Page({
  data: {
    loading: true,
    error: '',
    totalMinutes: 0,
    totalRecords: 0,
    activeDays: 0,
    totalText: '',
    bySubject: [],
    byDays: [],
    cardOpacity: 0.95
  },

  onShow() {
    const app = getApp()
    this.setData({ cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
    if (!wx.getStorageSync('token')) {
      wx.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.loadStats()
  },

  async loadStats() {
    this.setData({ loading: true, error: '' })
    try {
      const res = await request({ url: '/api/stats/summary' })

      // 科目条形宽度：按最长科目折算百分比，最长的一条占满
      const maxSubject = Math.max(1, ...res.by_subject.map((s) => s.minutes))
      const bySubject = res.by_subject.map((s) => ({
        ...s,
        width: Math.round((s.minutes / maxSubject) * 100)
      }))

      // 每日柱高：按当天最高时长折算百分比；0 分钟不画柱子
      const maxDay = Math.max(1, ...res.by_days.map((d) => d.minutes))
      const byDays = res.by_days.map((d, i) => ({
        ...d,
        label: d.date.slice(5), // YYYY-MM-DD 取 MM-DD
        // 隔一天显示一个标签；有打卡记录的天一定显示，避免当天日期漏掉
        showLabel: i % 2 === 0 || d.minutes > 0,
        height: d.minutes > 0 ? Math.round((d.minutes / maxDay) * 100) : 0
      }))

      this.setData({
        loading: false,
        totalMinutes: res.total_minutes,
        totalRecords: res.total_records,
        activeDays: res.active_days,
        totalText: this.formatMinutes(res.total_minutes),
        bySubject,
        byDays
      })
    } catch (err) {
      this.setData({ loading: false, error: toMessage(err) })
    }
  },

  // 分钟换算成“X小时Y分”，不足 1 小时直接显示分钟；卡片窄，文案尽量短
  formatMinutes(min) {
    if (min < 60) return `${min} 分钟`
    const h = Math.floor(min / 60)
    const m = min % 60
    return m === 0 ? `${h} 小时` : `${h}小时${m}分`
  }
})
