const app = getApp()

Page({
  data: {
    themes: [
      { key: 'none', name: '无背景' },
      { key: 'sky', name: '雾蓝' },
      { key: 'cream', name: '米白' },
      { key: 'mint', name: '淡绿' },
      { key: 'photo', name: '相册图片' }
    ],
    current: 'none',
    mask: 30,
    photoPath: '',
    cardOpacity: 0.95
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
      mask: Number(app.globalData.bgMask) || 0,
      photoPath: (app.globalData.bgPhoto && app.globalData.bgPhoto.path) || '',
      cardOpacity: app.prefMetrics().cardOpacity
    })
  },

  onPickTheme(e) {
    const key = e.currentTarget.dataset.key
    // 相册图片先走选图 → 裁剪页，不直接套用渐变主题
    if (key === 'photo') {
      this.choosePhoto()
      return
    }
    app.setBgPref(key)
    this.applyPref(key)
  },

  choosePhoto() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album'],
      sizeType: ['original'],
      success: (res) => {
        const tempPath = res.tempFiles[0].tempFilePath
        // 替换前清理上一张已保存的图片
        this.removeSavedFile(app.globalData.bgPhoto && app.globalData.bgPhoto.path)
        // 把临时路径交给裁剪页，裁剪确认后再持久化
        app.globalData.pendingPhotoPath = tempPath
        wx.navigateTo({ url: '/pages/crop/crop' })
      },
      fail: (err) => {
        const msg = (err && err.errMsg) || ''
        // 取消选图不打扰；拒绝授权才提示去设置里打开
        if (/auth|deny|authorize|permission/i.test(msg)) {
          wx.showToast({ title: '请在设置中允许访问相册', icon: 'none' })
        }
        this.syncPref()
      }
    })
  },

  clearPhoto() {
    this.removeSavedFile(app.globalData.bgPhoto && app.globalData.bgPhoto.path)
    app.clearBgPhoto()
    this.applyPref('none')
    wx.showToast({ title: '已恢复默认背景', icon: 'none' })
  },

  // 已保存文件路径特征为 /usr/ 开头；清理失败不影响主流程
  removeSavedFile(path) {
    if (path && path.indexOf('/usr/') > -1) {
      wx.removeSavedFile({ filePath: path, fail: () => {} })
    }
  },

  onMaskChange(e) {
    const mask = Number(e.detail.value)
    app.setBgPref(app.globalData.bgTheme, mask)
    this.setData({ mask, cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  applyPref(theme) {
    this.setData({
      current: theme,
      photoPath: (app.globalData.bgPhoto && app.globalData.bgPhoto.path) || ''
    })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  goGoals() {
    wx.navigateTo({ url: '/pages/goals/goals' })
  },

  logout() {
    wx.showModal({
      title: '退出登录',
      content: '确定退出当前账号并返回登录界面吗？',
      confirmColor: '#b3382c',
      success: (res) => {
        if (!res.confirm) return
        wx.removeStorageSync('token')
        wx.removeStorageSync('user')
        app.globalData.token = ''
        app.globalData.user = null
        wx.reLaunch({ url: '/pages/login/login' })
      }
    })
  }
})
