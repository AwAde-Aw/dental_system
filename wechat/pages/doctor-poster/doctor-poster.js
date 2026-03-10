Page({
    data: {
        name: '医生海报',
        poster: '',
    },

    onLoad(options = {}) {
        let name = '医生海报'
        let poster = ''
        try {
            name = options.name ? decodeURIComponent(options.name) : '医生海报'
            poster = options.poster ? decodeURIComponent(options.poster) : ''
        } catch (e) {
            name = options.name || '医生海报'
            poster = options.poster || ''
        }
        this.setData({ name, poster })
        wx.setNavigationBarTitle({ title: name || '医生海报' })
    },
})
