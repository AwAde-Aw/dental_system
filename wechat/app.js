const env = require('./config/env.js')
const { request, get, post } = require('./utils/request.js')


App({
    onLaunch() {
        console.log('小程序启动')
    },
    globalData: {
        userInfo: null,
        serverUrl: env.serverUrl,
        baseUrl: env.baseUrl,
        appId: env.appId
    },
    // 挂载全局请求方法
    request,
    get,
    post
})
