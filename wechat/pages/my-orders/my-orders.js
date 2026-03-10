const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        orders: [],
        currentTab: 'all', // 'all', '0', '1', '2', '4'
        statusMap: {
            0: '待付款',
            1: '待核销',
            2: '已完成',
            3: '已取消',
            4: '售后中'
        }
    },

    onLoad(options) {
        const status = options && options.status !== undefined ? String(options.status) : 'all'
        const allowedStatus = ['all', '0', '1', '2', '3', '4']
        if (allowedStatus.includes(status)) {
            this.setData({ currentTab: status })
        }
    },

    onShow() {
        this.loadOrders()
    },

    switchTab(e) {
        const status = e.currentTarget.dataset.status
        this.setData({ currentTab: status })
        this.loadOrders()
    },

    loadOrders() {
        const openid = wx.getStorageSync('openid')
        if (!openid) return

        const params = { openid }
        if (this.data.currentTab !== 'all') {
            params.status = this.data.currentTab
        }

        request.get('/shop/order/list', params)
            .then((res) => {
                const orders = res.data.map(item => ({
                    ...item,
                    status_text: this.data.statusMap[item.status]
                }))
                this.setData({ orders })
            })
    },

    goToDetail(e) {
        const orderId = e.currentTarget.dataset.id
        wx.navigateTo({ url: '/pages/my-order-detail/my-order-detail?id=' + orderId })
    },

    // 模拟操作：修改订单状态
    updateOrderStatus(orderId, status, successMsg) {
        request.post('/shop/order/admin_update_status', { order_id: orderId, status: status })
            .then(() => {
                wx.showToast({ title: successMsg, icon: 'success' })
                setTimeout(() => {
                    this.loadOrders()
                }, 500)
            })
    },

    payOrder(e) {
        // 模拟支付: 0 -> 1 (待核销)
        const orderId = e.currentTarget.dataset.id
        this.updateOrderStatus(orderId, 1, '支付成功')
    },

    consumeOrder(e) {
        // 模拟核销: 1 -> 2 (已完成)
        const orderId = e.currentTarget.dataset.id
        wx.showModal({
            title: '模拟核销',
            content: '确认核销此订单？',
            success: (res) => {
                if (res.confirm) {
                    this.updateOrderStatus(orderId, 2, '核销成功')
                }
            }
        })
    },

    refundOrder(e) {
        // 申请售后: 2 -> 4 (售后中)
        const orderId = e.currentTarget.dataset.id
        wx.showModal({
            title: '申请售后',
            content: '确认申请退款/售后？',
            success: (res) => {
                if (res.confirm) {
                    this.updateOrderStatus(orderId, 4, '已提交申请')
                }
            }
        })
    },

    cancelOrder(e) {
        const orderId = e.currentTarget.dataset.id
        wx.showModal({
            title: '提示',
            content: '确定取消订单？',
            success: (res) => {
                if (res.confirm) {
                    request.post('/shop/order/cancel', { order_id: orderId })
                        .then(() => {
                            wx.showToast({ title: '已取消', icon: 'success' })
                            this.loadOrders()
                        })
                }
            }
        })
    }
})
