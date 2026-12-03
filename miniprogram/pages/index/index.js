const { request, toMessage } = require('../../utils/request')

Page({
  data: {
    loading: true, // 加载态：要求里"加载态齐全"就是这一条
    ok: false,
    version: '',
    message: '',
    user: null,
    cardOpacity: 0.95
  },

  onLoad() {
    this.setData({ user: wx.getStorageSync('user') || null })
    this.checkHealth()
  },

  onShow() {
    // 从设置页返回时刷新背景层主题/遮罩与卡片透明度
    const app = getApp()
    this.setData({ cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  async checkHealth() {
    this.setData({ loading: true, message: '' })
    try {
      const res = await request({ url: '/api/health', needAuth: false })
      this.setData({
        loading: false,
        ok: res.status === 'ok',
        version: res.version,
        message: res.status === 'ok' ? '后端与数据库连接正常' : '数据库连接异常'
      })
    } catch (err) {
      // 网络失败 / 后端没启动都会走到这里，界面上给出可操作提示而不是白屏
      this.setData({ loading: false, ok: false, message: toMessage(err) })
    }
  },

  goLogin() {
    wx.navigateTo({ url: '/pages/login/login' })
  },

  goRecords() {
    wx.navigateTo({ url: '/pages/records/records' })
  },

  goStats() {
    wx.navigateTo({ url: '/pages/stats/stats' })
  },

  goReport() {
    wx.navigateTo({ url: '/pages/report/report' })
  },

  goSettings() {
    wx.navigateTo({ url: '/pages/settings/settings' })
  }
})
