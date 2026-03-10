const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        banners: [],
        serviceList: [],
        videoUrl: '',
        videoPoster: ''
    },

    onLoad() {
        this.loadBanners()
        this.loadDepartments()
        this.loadVideo()
    },

    loadBanners() {
        app.get('/common/banners').then(res => {
            // 拼接完整图片URL（使用serverUrl，不带/api）
            const banners = res.data.map(item => ({
                ...item,
                img_url: app.globalData.serverUrl + item.img_url
            }))
            this.setData({ banners })
        })
    },

    loadDepartments() {
        // 固定诊疗项目数据
        const serviceList = [
            { id: 1, name: '儿童齿科', keyword: '儿童', icon: app.globalData.serverUrl + '/static/images/icon_kids.png' },
            { id: 2, name: '牙齿矫正', keyword: '矫正', icon: app.globalData.serverUrl + '/static/images/icon_ortho.png' },
            { id: 3, name: '口腔种植', keyword: '种植', icon: app.globalData.serverUrl + '/static/images/icon_implant.png' },
            { id: 4, name: '牙周治疗', keyword: '洁牙', icon: app.globalData.serverUrl + '/static/images/icon_perio.png' },
            { id: 5, name: '牙齿美白', keyword: '美白', icon: app.globalData.serverUrl + '/static/images/icon_white.png' },
            { id: 6, name: '美学修复', keyword: '贴面', icon: app.globalData.serverUrl + '/static/images/icon_beauty.png' },
            { id: 7, name: '舒适补牙', keyword: '补牙', icon: app.globalData.serverUrl + '/static/images/icon_fill.png' },
            { id: 8, name: '舒适拔牙', keyword: '拔牙', icon: app.globalData.serverUrl + '/static/images/icon_pull.png' },
            { id: 9, name: '口腔检查', keyword: '检查', icon: app.globalData.serverUrl + '/static/images/icon_check.png' }
        ]
        this.setData({ serviceList })
    },

    loadVideo() {
        request.get('/common/home_video')
            .then((res) => {
                const videoUrl = res.data.video_url ? app.globalData.serverUrl + res.data.video_url : ''
                const videoPoster = res.data.poster_url ? app.globalData.serverUrl + res.data.poster_url : ''
                this.setData({
                    videoUrl,
                    videoPoster
                })
            })
    },

    goToAppointment() {
        wx.navigateTo({ url: '/pages/dept-select/dept-select' })
    },

    goToConsult() {
        wx.navigateTo({ url: '/pages/consult/consult' })
    },

    goToProductList(e) {
        const keyword = e.currentTarget.dataset.keyword
        const title = e.currentTarget.dataset.title
        wx.navigateTo({
            url: `/pages/product-list/product-list?keyword=${encodeURIComponent(keyword)}&title=${encodeURIComponent(title)}`
        })
    }
})
