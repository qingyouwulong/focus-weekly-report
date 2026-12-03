const { request, toMessage } = require('../../utils/request')

Page({
  data: {
    loading: true,
    generating: false,
    report: null,
    displayContent: '',
    error: '',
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
    this.loadLatest()
  },

  async loadLatest() {
    this.setData({ loading: true, error: '' })
    try {
      const res = await request({ url: '/api/reports/latest' })
      this.setData({ report: res, displayContent: this.cleanMarkdown(res && res.content) })
    } catch (err) {
      this.setData({ error: toMessage(err) })
    } finally {
      this.setData({ loading: false })
    }
  },

  async generate() {
    this.setData({ generating: true, error: '' })
    try {
      const res = await request({ url: '/api/reports/generate', method: 'POST' })
      this.setData({ report: res, displayContent: this.cleanMarkdown(res.content) })
    } catch (err) {
      this.setData({ error: toMessage(err) })
    } finally {
      this.setData({ generating: false })
    }
  },

  // 大模型返回里的 ** 是 markdown 加粗标记，纯文本展示下去掉星号即可
  cleanMarkdown(content) {
    return (content || '').replace(/\*\*/g, '')
  }
})
