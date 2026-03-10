const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        keyword: '',
        title: '商品列表',
        products: [],
        displayProducts: [],
        sortType: 'default', // default | sales | price
        priceOrder: 'asc', // asc | desc
        loading: false
    },

    onLoad(options) {
        const keyword = options.keyword ? decodeURIComponent(options.keyword) : ''
        const title = options.title ? decodeURIComponent(options.title) : '商品列表'

        this.setData({ keyword, title })
        wx.setNavigationBarTitle({ title })
        this.loadProducts()
    },

    loadProducts() {
        this.setData({ loading: true })

        const params = {}
        if (this.data.keyword) {
            params.keyword = this.data.keyword
        }

        request.get('/shop/products', params)
            .then((res) => {
                const products = (res.data || []).map((p) => ({
                    ...p,
                    cover_img: app.globalData.serverUrl + p.cover_img
                }))
                this.setData({ products })
                this.applySort()
            })
            .finally(() => {
                this.setData({ loading: false })
            })
    },

    applySort() {
        const { products, sortType, priceOrder } = this.data
        const list = [...products]

        if (sortType === 'sales') {
            list.sort((a, b) => (b.sales || 0) - (a.sales || 0))
        } else if (sortType === 'price') {
            list.sort((a, b) => {
                const pa = Number(a.price) || 0
                const pb = Number(b.price) || 0
                return priceOrder === 'asc' ? pa - pb : pb - pa
            })
        }
        // sortType=default 时保持后端返回顺序（综合）

        this.setData({ displayProducts: list })
    },

    switchSort(e) {
        const type = e.currentTarget.dataset.type
        const nextData = {}

        if (type === 'price') {
            if (this.data.sortType === 'price') {
                nextData.priceOrder = this.data.priceOrder === 'asc' ? 'desc' : 'asc'
            } else {
                nextData.sortType = 'price'
                nextData.priceOrder = 'asc'
            }
            nextData.sortType = 'price'
        } else {
            nextData.sortType = type
        }

        this.setData(nextData)
        this.applySort()
    },

    goToProductDetail(e) {
        const productId = e.currentTarget.dataset.id
        wx.navigateTo({ url: '/pages/product-detail/product-detail?id=' + productId })
    },

    addToCart(e) {
        const productId = e.currentTarget.dataset.id
        const openid = wx.getStorageSync('openid')

        if (!openid) {
            wx.showToast({ title: '请先登录', icon: 'none' })
            return
        }

        request.post('/shop/cart/add', { openid, product_id: productId, quantity: 1 })
            .then(() => {
                wx.showToast({ title: '已加入购物车', icon: 'success' })
            })
    }
})
