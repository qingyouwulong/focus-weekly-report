const { BASE_URL } = require('../config')

/**
 * 统一的请求封装。做三件事：
 * 1. 自动拼 BASE_URL，页面里只写 /api/xxx
 * 2. 自动带上 token（登录后写进本地存储）
 * 3. 把 wx.request 的回调式 API 包成 Promise，页面里能用 async/await 写
 *    —— 这点在答辩被问"为什么用 Promise"时可以直接答
 */
function request({ url, method = 'GET', data = {}, timeout = 12000, needAuth = true }) {
  return new Promise((resolve, reject) => {
    const header = { 'content-type': 'application/json' }

    if (needAuth) {
      const token = wx.getStorageSync('token')
      if (token) header.Authorization = `Bearer ${token}`
    }

    wx.request({
      url: `${BASE_URL}${url}`,
      method,
      data,
      header,
      timeout,
      success(res) {
        const code = res.statusCode
        if (code >= 200 && code < 300) {
          resolve(res.data)
          return
        }
        // 401 统一在这里处理：清掉过期 token，让用户重新登录
        if (code === 401) {
          wx.removeStorageSync('token')
        }
        reject({ statusCode: code, data: res.data })
      },
      fail(err) {
        // statusCode 为 0 表示请求根本没发出去（断网、后端没启动、域名不合法）
        reject({ statusCode: 0, data: err })
      }
    })
  })
}

/** 把后端错误翻译成人能看懂的一句话，供页面直接展示 */
function toMessage(err) {
  if (!err) return '未知错误'
  if (err.statusCode === 0) return '网络连接失败，请检查后端是否已启动'
  if (err.statusCode === 401) return '登录已过期，请重新登录'
  if (err.statusCode === 422) return '填写内容不符合要求'
  if (err.statusCode === 504) return '生成超时，请稍后重试'
  if (err.statusCode >= 500) return '服务暂时不可用，请稍后重试'
  const detail = err.data && err.data.detail
  return typeof detail === 'string' ? detail : '请求失败'
}

module.exports = { request, toMessage }
