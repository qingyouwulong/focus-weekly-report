// 全局背景层组件：负责铺底层渐变/相册图片和白色柔化遮罩
// 主题、遮罩值、相册背景存在本地缓存，由 app.js 读进 globalData，页面 onShow 时刷新
Component({
  data: {
    theme: 'none',
    maskOpacity: 0,
    photo: { path: '', x: 0, y: 0, scale: 1, w: 0, h: 0 }
  },

  lifetimes: {
    attached() {
      this.refresh()
    }
  },

  methods: {
    refresh() {
      const app = getApp()
      const theme = app.globalData.bgTheme || 'none'
      const photo = app.globalData.bgPhoto || { path: '', x: 0, y: 0, scale: 1, w: 0, h: 0 }
      const { maskOpacity } = app.prefMetrics()
      this.setData({ theme, photo, maskOpacity })
    },

    // 图片路径失效（文件被清理/损坏）时清掉残留，回退到默认背景
    onPhotoError() {
      getApp().clearBgPhoto()
      this.refresh()
    }
  }
})
