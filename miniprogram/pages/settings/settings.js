const app = getApp()

Page({
  data: {
    themes: [
      { key: 'none', name: '无背景' },
      { key: 'sky', name: '雾蓝' },
      { key: 'cream', name: '米白' },
      { key: 'mint', name: '淡绿' }
    ],
    current: 'none',
    mask: 30
  },

  onLoad() {
    this.syncPref()
  },

  onShow() {
    this.syncPref()
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  syncPref() {
    this.setData({
      current: app.globalData.bgTheme,
      mask: Number(app.globalData.bgMask) || 0
    })
  },

  onMaskChange(e) {
    const mask = Number(e.detail.value)
    app.setBgPref(app.globalData.bgTheme, mask)
    this.setData({ mask })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  onPickTheme(e) {
    const theme = e.currentTarget.dataset.key
    app.setBgPref(theme)
    this.setData({ current: theme })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  }
})
