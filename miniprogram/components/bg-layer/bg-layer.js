// 全局背景层组件：负责铺底层渐变背景和白色柔化遮罩
// 主题和遮罩值存在本地缓存，由 app.js 读进 globalData，组件 onShow 时刷新
Component({
  data: {
    theme: 'none',
    maskOpacity: 0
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
      const mask = Number(app.globalData.bgMask) || 0
      // 遮罩浓度 0–100 映射到白色遮罩不透明度 0–0.55，保证再浅的背景上卡片缝隙文字也不刺眼
      const maskOpacity = Math.min(0.55, (mask / 100) * 0.55)
      this.setData({ theme, maskOpacity })
    }
  }
})
