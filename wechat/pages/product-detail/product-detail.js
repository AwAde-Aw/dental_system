const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        product: {},
        cartCount: 0
    },

    onLoad(options) {
        if (options.id) {
            this.loadProduct(options.id)
        }
    },

    onShow() {
        this.loadCartCount()
    },

    loadProduct(id) {
        request.get('/shop/product/' + id)
            .then((res) => {
                const product = res.data
                product.cover_img = app.globalData.serverUrl + product.cover_img
                product.images = (product.images || []).map(img => app.globalData.serverUrl + img)
                this.setData({ product })
            })
    },

    loadCartCount() {
        const openid = wx.getStorageSync('openid')
        if (!openid) return

        request.get('/shop/cart/list', { openid })
            .then((res) => {
                this.setData({ cartCount: res.data.length })
            })
    },

    addToCart() {
        const openid = wx.getStorageSync('openid')
        if (!openid) {
            wx.showToast({ title: '请先登录', icon: 'none' })
            return
        }

        request.post('/shop/cart/add', { openid, product_id: this.data.product.id, quantity: 1 })
            .then(() => {
                wx.showToast({ title: '已加入购物车', icon: 'success' })
                this.loadCartCount()
            })
    },

    buyNow() {
        const openid = wx.getStorageSync('openid')
        if (!openid) {
            wx.showToast({ title: '请先登录', icon: 'none' })
            return
        }
        // 直接跳转订单确认页，带上商品信息
        wx.navigateTo({
            url: '/pages/order-confirm/order-confirm?product_id=' + this.data.product.id + '&quantity=1'
        })
    },

    goToCart() {
        wx.navigateTo({ url: '/pages/cart/cart' })
    }
})
