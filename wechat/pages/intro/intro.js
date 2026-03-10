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
                const buildPosterPath = (item) => {
                    if (item.poster_url) return item.poster_url
                    const base = item.image_url || item.detail_url || ''
                    if (!base) return ''
                    return base.replace(/(\.[a-zA-Z0-9]+)$/, '_poster$1')
                }

                const doctors = (data.doctor_team || []).map(item => ({
                    id: item.id,
                    name: item.name || '',
                    image: withPrefix(item.image_url),
                    poster: withPrefix(buildPosterPath(item) || item.detail_url || item.image_url),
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

    // 医师卡片点击后跳转海报页（不放大预览）
    openDoctorPoster(e) {
        const name = e.currentTarget.dataset.name || ''
        const poster = e.currentTarget.dataset.poster || ''
        if (!poster) return
        wx.navigateTo({
            url: `/pages/doctor-poster/doctor-poster?name=${encodeURIComponent(name)}&poster=${encodeURIComponent(poster)}`,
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
