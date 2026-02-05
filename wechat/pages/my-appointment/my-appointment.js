const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        appointments: [],
        currentTab: 'all', // 'all', '0', '1', '2'
    },

    onShow() {
        this.loadAppointments()
    },

    switchTab(e) {
        const status = e.currentTarget.dataset.status
        this.setData({ currentTab: status })
        this.loadAppointments()
    },

    loadAppointments() {
        const params = {}
        if (this.data.currentTab !== 'all') {
            params.status = this.data.currentTab
        }

        request.get('/appointment/my_list', params)
            .then((res) => {
                const appointments = res.data
                this.setData({ appointments })
            })
    },

    cancelAppointment(e) {
        const orderId = e.currentTarget.dataset.id
        wx.showModal({
            title: '取消预约',
            content: '确定要取消这次预约吗？',
            success: (res) => {
                if (res.confirm) {
                    wx.showLoading({ title: '处理中' })
                    request.post('/appointment/cancel', { order_id: orderId })
                        .then(() => {
                            wx.hideLoading()
                            wx.showToast({ title: '已取消', icon: 'success' })
                            this.loadAppointments()
                        })
                        .catch(() => {
                            wx.hideLoading()
                        })
                }
            }
        })
    }
})
