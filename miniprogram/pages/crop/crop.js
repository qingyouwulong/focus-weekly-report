Page({
  data: {
    path: '',
    w: 0,
    h: 0,
    x: 0,
    y: 0,
    scale: 1
  },

  onLoad() {
    const app = getApp()
    const path = app.globalData.pendingPhotoPath
    if (!path) {
      wx.navigateBack()
      return
    }
    this.setData({ path })
    // _pos 只在页面实例上记录拖动/缩放的最终结果，不连续写 data，避免每帧 setData 卡顿
    this._pos = { x: 0, y: 0, scale: 1 }

    // 先按“铺满屏幕”算出图片初始尺寸和居中位置，作为拖动/缩放的起点
    wx.getImageInfo({
      src: path,
      success: (info) => {
        const win = wx.getWindowInfo()
        const W = win.windowWidth
        const H = win.windowHeight
        const cover = Math.max(W / info.width, H / info.height)
        const w = info.width * cover
        const h = info.height * cover
        const x = (W - w) / 2
        const y = (H - h) / 2
        this.setData({ w, h, x, y })
        this._pos = { x, y, scale: 1 }
      },
      fail: () => {
        wx.showToast({ title: '图片读取失败', icon: 'none' })
        setTimeout(() => wx.navigateBack(), 800)
      }
    })
  },

  onMove(e) {
    this._pos = {
      x: e.detail.x,
      y: e.detail.y,
      scale: this._pos ? this._pos.scale : 1
    }
  },

  onScale(e) {
    this._pos = {
      x: e.detail.x,
      y: e.detail.y,
      scale: e.detail.scale
    }
  },

  confirm() {
    const app = getApp()
    const { path, w, h } = this.data
    const pos = this._pos || {}
    const x = pos.x != null ? pos.x : this.data.x
    const y = pos.y != null ? pos.y : this.data.y
    const scale = pos.scale != null ? pos.scale : this.data.scale

    const finish = (savedPath) => {
      app.setBgPhoto({ path: savedPath, w, h, x, y, scale })
      app.setBgPref('photo')
      app.globalData.pendingPhotoPath = ''
      wx.navigateBack()
    }

    // 优先存入本地文件系统，重启不丢；失败时本次会话先用临时路径
    wx.saveFile({
      tempFilePath: path,
      success: (save) => finish(save.savedFilePath),
      fail: () => finish(path)
    })
  },

  cancel() {
    getApp().globalData.pendingPhotoPath = ''
    wx.navigateBack()
  }
})
