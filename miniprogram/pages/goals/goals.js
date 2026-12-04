const { request, toMessage } = require('../../utils/request')

Page({
  data: {
    loading: true,
    error: '',
    list: [],
    options: [],
    editing: false,
    goalId: null,
    subject: '',
    minutes: '',
    content: '',
    cardOpacity: 0.95
  },

  onShow() {
    const app = getApp()
    this.setData({ cardOpacity: app.prefMetrics().cardOpacity })
    const bg = this.selectComponent('#bg')
    if (bg) bg.refresh()
    if (!wx.getStorageSync('token')) {
      wx.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.loadAll()
  },

  async loadAll() {
    this.setData({ loading: true, error: '' })
    try {
      const [goalRes, optionRes] = await Promise.all([
        request({ url: '/api/goals' }),
        request({ url: '/api/goals/options' })
      ])
      this.setData({
        list: goalRes.items || [],
        options: optionRes.items || [],
        loading: false
      })
    } catch (err) {
      this.setData({ loading: false, error: toMessage(err) })
    }
  },

  onInput(e) {
    this.setData({ [e.currentTarget.dataset.field]: e.detail.value })
  },

  onPickSubject(e) {
    this.setData({ subject: e.currentTarget.dataset.subject })
  },

  openAdd() {
    this.setData({
      editing: false,
      goalId: null,
      subject: '',
      minutes: '',
      content: ''
    })
  },

  openEdit(e) {
    const id = Number(e.currentTarget.dataset.id)
    const item = this.data.list.find((x) => x.id === id)
    if (!item) return
    this.setData({
      editing: true,
      goalId: item.id,
      subject: item.subject,
      minutes: String(item.goal_minutes),
      content: item.target_content || ''
    })
  },

  cancelForm() {
    this.setData({ editing: false, goalId: null, subject: '', minutes: '', content: '' })
  },

  async save() {
    const subject = this.data.subject.trim()
    const minutesText = this.data.minutes.trim()
    const min = Number(minutesText)
    const content = this.data.content.trim()

    if (!subject) return this.setData({ error: '请填写科目' })
    if (!minutesText || !Number.isInteger(min) || min < 1 || min > 1440) {
      return this.setData({ error: '目标时长需为 1–1440 的整数分钟' })
    }

    const body = { subject, target_minutes: min, target_content: content }
    this.setData({ error: '' })
    try {
      if (this.data.editing) {
        await request({ url: `/api/goals/${this.data.goalId}`, method: 'PUT', data: body })
        wx.showToast({ title: '目标已更新', icon: 'none' })
      } else {
        await request({ url: '/api/goals', method: 'POST', data: body })
        wx.showToast({ title: '目标已保存', icon: 'none' })
      }
      this.cancelForm()
      this.loadAll()
    } catch (err) {
      this.setData({ error: toMessage(err) })
    }
  },

  onDelete(e) {
    const { id, subject } = e.currentTarget.dataset
    wx.showModal({
      title: '删除目标',
      content: `确定删除「${subject}」的周目标吗？`,
      success: async (res) => {
        if (!res.confirm) return
        try {
          await request({ url: `/api/goals/${id}`, method: 'DELETE' })
          this.loadAll()
        } catch (err) {
          this.setData({ error: toMessage(err) })
        }
      }
    })
  }
})
