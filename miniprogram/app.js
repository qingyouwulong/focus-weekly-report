App({
  globalData: {
    token: '',
    user: null
  },

  onLaunch() {
    // 重启小程序时把本地 token 读回来，避免每次都要重新登录
    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
    }
  }
})
