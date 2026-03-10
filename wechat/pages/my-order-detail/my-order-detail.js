const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        orderId: '',
        order: null,
        items: [],
        statusText: ''
    },

    onLoad(options) {
        if (options.id) {
            this.setData({ orderId: options.id })
            this.loadOrderDetail(options.id)
        }
    },

    loadOrderDetail(orderId) {
        request.get('/shop/order/detail/' + orderId)
            .then((res) => {
                const order = res.data
                const items = (order.items || []).map(item => ({
                    ...item,
                    cover_img: item.cover_img ? app.globalData.serverUrl + item.cover_img : ''
                }))
                this.setData({
                    order,
                    items,
                    statusText: order.status_text || ''
                })
            })
    }
})
