const { request, toMessage } = require('../../utils/request')

Page({
  data: {
    mode: 'login', // login | register
    username: '',
    password: '',
    nickname: '',
    loading: false,
    error: '',
    cardOpacity: 0.95
  },

  onShow() {
    const app = getApp()
    this.setData({ cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
  },

  switchMode() {
    this.setData({ mode: this.data.mode === 'login' ? 'register' : 'login', error: '' })
  },

  onInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [field]: e.detail.value })
  },

  async submit() {
    const { mode, username, password, nickname } = this.data

    // 前端先做一轮体验校验，真正的兜底校验在后端（Pydantic）
    if (!username.trim()) return this.setData({ error: '请输入用户名' })
    if (!password) return this.setData({ error: '请输入密码' })
    if (mode === 'register' && password.length < 6) {
      return this.setData({ error: '密码至少 6 位' })
    }

    this.setData({ loading: true, error: '' })
    try {
      const path = mode === 'register' ? '/api/auth/register' : '/api/auth/login'
      const payload = { username: username.trim(), password }
      if (mode === 'register') payload.nickname = nickname.trim()

      const res = await request({ url: path, method: 'POST', data: payload, needAuth: false })

      // 登录态落地：本地存储 + 全局变量，重启后由 app.js 读回
      wx.setStorageSync('token', res.token)
      wx.setStorageSync('user', res.user)
      getApp().globalData.token = res.token
      getApp().globalData.user = res.user

      wx.reLaunch({ url: '/pages/index/index' })
    } catch (err) {
      this.setData({ error: toMessage(err) })
    } finally {
      this.setData({ loading: false })
    }
  }
})
