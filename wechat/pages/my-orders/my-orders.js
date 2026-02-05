const app = getApp()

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

        let url = app.globalData.baseUrl + '/shop/order/list?openid=' + openid
        if (this.data.currentTab !== 'all') {
            url += '&status=' + this.data.currentTab
        }

        wx.request({
            url,
            success: (res) => {
                if (res.data.code === 200) {
                    const orders = res.data.data.map(item => ({
                        ...item,
                        status_text: this.data.statusMap[item.status]
                    }))
                    this.setData({ orders })
                }
            }
        })
    },

    goToDetail(e) {
        // 暂无详情页
    },

    // 模拟操作：修改订单状态
    updateOrderStatus(orderId, status, successMsg) {
        wx.request({
            url: app.globalData.baseUrl + '/shop/order/admin_update_status',
            method: 'POST',
            data: { order_id: orderId, status: status },
            success: (res) => {
                if (res.data.code === 200) {
                    wx.showToast({ title: successMsg, icon: 'success' })
                    setTimeout(() => {
                        this.loadOrders()
                    }, 500)
                }
            }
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
                    wx.request({
                        url: app.globalData.baseUrl + '/shop/order/cancel',
                        method: 'POST',
                        data: { order_id: orderId },
                        success: (res) => {
                            if (res.data.code === 200) {
                                wx.showToast({ title: '已取消', icon: 'success' })
                                this.loadOrders()
                            }
                        }
                    })
                }
            }
        })
    }
})
