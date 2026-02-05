const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        videoUrl: '',
        videoPoster: '',
        doctors: [],
        honors: [],
        groupIntroImage: '',
    },

    onLoad() {
        this.loadIntroContent()
    },

    loadIntroContent() {
        request.get('/common/intro_content')
            .then((res) => {
                const data = res.data || {}
                const withPrefix = (url) => (url ? app.globalData.serverUrl + url : '')

                const doctors = (data.doctor_team || []).map(item => ({
                    id: item.id,
                    name: item.name || '',
                    image: withPrefix(item.image_url),
                    detail: withPrefix(item.detail_url || item.image_url),
                }))

                const honors = (data.honors || []).map(item => ({
                    id: item.id,
                    image: withPrefix(item.image_url),
                }))

                this.setData({
                    videoUrl: withPrefix(data.video_url),
                    videoPoster: withPrefix(data.poster_url),
                    doctors,
                    honors,
                    groupIntroImage: withPrefix(data.group_intro_image),
                })
            })
    },

    makePhoneCall() {
        wx.makePhoneCall({
            phoneNumber: '0571-00000000',
        })
    },

    // 医师卡片点击后预览详情图（一张）
    previewDoctorDetail(e) {
        const src = e.currentTarget.dataset.src
        if (!src) return
        wx.previewImage({
            urls: [src],
            current: src,
        })
    },

    previewImage(e) {
        const src = e.currentTarget.dataset.src
        if (!src) return
        wx.previewImage({
            urls: [src],
            current: src,
        })
    }
})
