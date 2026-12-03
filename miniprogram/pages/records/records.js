const { request, toMessage } = require('../../utils/request')

Page({
  data: {
    loading: true,
    list: [],
    total: 0,
    error: '',
    cardOpacity: 0.95
  },

  // onShow：每次从新增页返回都会重新加载，保证刚保存的记录立刻出现
  onShow() {
    const app = getApp()
    this.setData({ cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
    if (!wx.getStorageSync('token')) {
      wx.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.loadList()
  },

  async loadList() {
    this.setData({ loading: true, error: '' })
    try {
      const res = await request({ url: '/api/records' })
      this.setData({ list: res.items, total: res.total, loading: false })
    } catch (err) {
      this.setData({ loading: false, error: toMessage(err) })
    }
  },

  goAdd() {
    wx.navigateTo({ url: '/pages/record-add/record-add' })
  },

  // 下拉刷新：重新拉取记录，结束后收起刷新动画
  onPullDownRefresh() {
    this.loadList().finally(() => wx.stopPullDownRefresh())
  },

  onDelete(e) {
    const { id, subject } = e.currentTarget.dataset
    wx.showModal({
      title: '删除这条记录？',
      content: `将删除「${subject}」的专注记录，删除后不可恢复`,
      confirmColor: '#b3382c',
      success: async (res) => {
        if (!res.confirm) return
        try {
          await request({ url: `/api/records/${id}`, method: 'DELETE' })
          this.loadList()
        } catch (err) {
          wx.showToast({ title: toMessage(err), icon: 'none' })
        }
      }
    })
  }
})
