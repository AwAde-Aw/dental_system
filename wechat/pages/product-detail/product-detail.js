const app = getApp()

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
        wx.request({
            url: app.globalData.baseUrl + '/shop/product/' + id,
            success: (res) => {
                if (res.data.code === 200) {
                    const product = res.data.data
                    product.cover_img = app.globalData.serverUrl + product.cover_img
                    product.images = (product.images || []).map(img => app.globalData.serverUrl + img)
                    this.setData({ product })
                }
            }
        })
    },

    loadCartCount() {
        const openid = wx.getStorageSync('openid')
        if (!openid) return

        wx.request({
            url: app.globalData.baseUrl + '/shop/cart/list',
            data: { openid },
            success: (res) => {
                if (res.data.code === 200) {
                    this.setData({ cartCount: res.data.data.length })
                }
            }
        })
    },

    addToCart() {
        const openid = wx.getStorageSync('openid')
        if (!openid) {
            wx.showToast({ title: '请先登录', icon: 'none' })
            return
        }

        wx.request({
            url: app.globalData.baseUrl + '/shop/cart/add',
            method: 'POST',
            data: { openid, product_id: this.data.product.id, quantity: 1 },
            success: (res) => {
                if (res.data.code === 200) {
                    wx.showToast({ title: '已加入购物车', icon: 'success' })
                    this.loadCartCount()
                } else {
                    wx.showToast({ title: res.data.message, icon: 'none' })
                }
            }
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
