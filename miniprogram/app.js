App({
  globalData: {
    token: '',
    user: null,
    bgTheme: 'none',
    bgMask: 30,
    // 相册背景：图片路径 + 裁剪页保存的位置(x/y)与缩放(scale)，以及铺满尺寸(w/h)
    bgPhoto: { path: '', x: 0, y: 0, scale: 1, w: 0, h: 0 },
    // 选图后待裁剪的临时路径，只在进入裁剪页的会话中传递
    pendingPhotoPath: ''
  },

  onLaunch() {
    // 重启小程序时把本地 token 读回来，避免每次都要重新登录
    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
    }

    // 读取外观偏好：主题 key、遮罩浓度、相册背景，只存本地，不跟账号走
    this.globalData.bgTheme = wx.getStorageSync('bgTheme') || 'none'
    this.globalData.bgMask = Number(wx.getStorageSync('bgMask')) || 30
    this.globalData.bgPhoto = wx.getStorageSync('bgPhoto') || {
      path: '', x: 0, y: 0, scale: 1, w: 0, h: 0
    }
  },

  // 统一写入主题与滑条；不传的参数保留原值，避免切换主题时清掉已选图片
  setBgPref(theme, mask) {
    this.globalData.bgTheme = theme
    if (typeof mask === 'number') {
      this.globalData.bgMask = mask
    }
    wx.setStorageSync('bgTheme', this.globalData.bgTheme)
    wx.setStorageSync('bgMask', this.globalData.bgMask)
  },

  // 保存裁剪后的相册背景（路径 + 位置 + 缩放 + 铺满尺寸）
  setBgPhoto(photo) {
    this.globalData.bgPhoto = photo
    wx.setStorageSync('bgPhoto', photo)
  },

  // 清除相册背景：主题回到无背景，清空图片与裁剪参数；遮罩浓度保留
  clearBgPhoto() {
    const empty = { path: '', x: 0, y: 0, scale: 1, w: 0, h: 0 }
    this.globalData.bgTheme = 'none'
    this.globalData.bgPhoto = empty
    wx.setStorageSync('bgTheme', 'none')
    wx.setStorageSync('bgPhoto', empty)
  },

  // 滑条 0–100 映射成两套界面参数：
  // 数值越高 = 背景越可见：卡片越透、背景上的白色遮罩越淡
  prefMetrics() {
    const v = Number(this.globalData.bgMask) || 0
    const t = Math.min(1, Math.max(0, v / 100))
    return {
      cardOpacity: +(0.95 - 0.40 * t).toFixed(2),
      maskOpacity: +(0.34 - 0.28 * t).toFixed(2)
    }
  }
})
