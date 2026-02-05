const app = getApp()
const env = require('../config/env.js')

/**
 * 封装 wx.request
 * @param {string} url 请求地址（相对路径）
 * @param {string} method 请求方法 GET/POST/PUT/DELETE
 * @param {object} data 请求参数
 * @param {string} contentType 内容类型
 */
const request = (url, method = 'GET', data = {}, contentType = 'application/json') => {
    return new Promise((resolve, reject) => {
        // 获取 Token
        const token = wx.getStorageSync('token')

        // 拼接完整 URL
        const fullUrl = url.startsWith('http') ? url : (env.baseUrl + url)

        const header = {
            'content-type': contentType
        }

        // 如果有 Token，自动携带
        if (token) {
            header['Authorization'] = token
        }

        wx.request({
            url: fullUrl,
            method: method,
            data: data,
            header: header,
            success: (res) => {
                const { code, msg } = res.data

                if (code === 200) {
                    // 业务成功
                    resolve(res.data)
                } else if (code === 401) {
                    // Token 过期或无效
                    wx.showToast({ title: '登录已过期，请重新登录', icon: 'none' })
                    // 清除过期 Token
                    wx.removeStorageSync('token')
                    wx.removeStorageSync('userInfo')
                    wx.removeStorageSync('openid')

                    // 延迟跳转到登录页
                    setTimeout(() => {
                        wx.navigateTo({ url: '/pages/auth/auth' })
                    }, 1500)
                    reject(res.data)
                } else {
                    // 其他业务错误
                    wx.showToast({ title: msg || '请求失败', icon: 'none' })
                    reject(res.data)
                }
            },
            fail: (err) => {
                wx.showToast({ title: '网络连接失败', icon: 'none' })
                reject(err)
            }
        })
    })
}

/**
 * 便捷方法
 */
const get = (url, data) => request(url, 'GET', data)
const post = (url, data) => request(url, 'POST', data)
const put = (url, data) => request(url, 'PUT', data)
const del = (url, data) => request(url, 'DELETE', data)

module.exports = {
    request,
    get,
    post,
    put,
    del
}
