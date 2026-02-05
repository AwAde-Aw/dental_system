const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        patients: [],
        selectedPatient: 0,
        orderItems: [],
        totalAmount: 0,
        remark: '',
        cartIds: []
    },

    onLoad(options) {
        this.loadPatients()

        if (options.cart_ids) {
            // 从购物车过来
            this.setData({ cartIds: options.cart_ids.split(',') })
            this.loadCartItems(options.cart_ids)
        } else if (options.product_id) {
            // 立即购买
            this.loadProduct(options.product_id, options.quantity || 1)
        }
    },

    loadPatients() {
        const openid = wx.getStorageSync('openid')
        if (!openid) return

        request.get('/patient/list', { openid })
            .then((res) => {
                const patients = res.data
                this.setData({
                    patients,
                    selectedPatient: patients.length > 0 ? patients[0].id : 0
                })
            })
    },

    loadCartItems(cartIds) {
        const openid = wx.getStorageSync('openid')
        request.get('/shop/cart/list', { openid })
            .then((res) => {
                const idList = cartIds.split(',').map(Number)
                const orderItems = res.data
                    .filter(item => idList.includes(item.id))
                    .map(item => ({
                        ...item,
                        cover_img: app.globalData.serverUrl + item.cover_img
                    }))

                const totalAmount = orderItems.reduce((sum, item) => sum + item.price * item.quantity, 0)
                this.setData({ orderItems, totalAmount: totalAmount.toFixed(2) })
            })
    },

    loadProduct(productId, quantity) {
        request.get('/shop/product/' + productId)
            .then((res) => {
                const product = res.data
                const orderItems = [{
                    id: 0,
                    product_id: product.id,
                    name: product.name,
                    cover_img: app.globalData.serverUrl + product.cover_img,
                    price: product.price,
                    quantity: parseInt(quantity)
                }]
                const totalAmount = product.price * parseInt(quantity)
                this.setData({ orderItems, totalAmount: totalAmount.toFixed(2) })
            })
    },

    selectPatient(e) {
        this.setData({ selectedPatient: e.currentTarget.dataset.id })
    },

    goToAddPatient() {
        wx.navigateTo({ url: '/pages/patient-form/patient-form' })
    },

    onRemarkInput(e) {
        this.setData({ remark: e.detail.value })
    },

    submitOrder() {
        if (!this.data.selectedPatient) {
            wx.showToast({ title: '请选择就诊人', icon: 'none' })
            return
        }

        const openid = wx.getStorageSync('openid')

        // 从购物车下单
        if (this.data.cartIds.length > 0) {
            request.post('/shop/order/submit', {
                openid,
                patient_id: this.data.selectedPatient,
                cart_ids: this.data.cartIds.map(Number),
                remark: this.data.remark
            })
                .then(() => {
                    wx.showToast({ title: '下单成功', icon: 'success' })
                    setTimeout(() => {
                        wx.redirectTo({ url: '/pages/my-orders/my-orders' })
                    }, 1500)
                })
        } else {
            // 立即购买
            const item = this.data.orderItems[0]
            request.post('/shop/cart/add', { openid, product_id: item.product_id, quantity: item.quantity })
                .then(() => {
                    return request.get('/shop/cart/list', { openid })
                })
                .then((cartRes) => {
                    const cartItem = cartRes.data.find(c => c.product_id === item.product_id)
                    if (!cartItem) return
                    return request.post('/shop/order/submit', {
                        openid,
                        patient_id: this.data.selectedPatient,
                        cart_ids: [cartItem.id],
                        remark: this.data.remark
                    })
                })
                .then(() => {
                    wx.showToast({ title: '下单成功', icon: 'success' })
                    setTimeout(() => {
                        wx.redirectTo({ url: '/pages/my-orders/my-orders' })
                    }, 1500)
                })
        }
    }
})
