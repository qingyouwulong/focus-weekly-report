App({
  globalData: {
    token: '',
    user: null,
    bgTheme: 'none',
    bgMask: 30
  },

  onLaunch() {
    // 重启小程序时把本地 token 读回来，避免每次都要重新登录
    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
    }

    // 读取外观偏好：主题 key 与遮罩浓度，只存本地，不跟账号走
    this.globalData.bgTheme = wx.getStorageSync('bgTheme') || 'none'
    this.globalData.bgMask = Number(wx.getStorageSync('bgMask')) || 30
  },

  // 统一写入外观偏好：更新内存 + 落本地缓存，供背景层组件读取
  setBgPref(theme, mask) {
    this.globalData.bgTheme = theme
    if (typeof mask === 'number') {
      this.globalData.bgMask = mask
    }
    wx.setStorageSync('bgTheme', this.globalData.bgTheme)
    wx.setStorageSync('bgMask', this.globalData.bgMask)
  }
})
