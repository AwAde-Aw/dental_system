const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        categories: [],
        subCategories: [],
        products: [],
        recommendProducts: [],
        currentCategory: 0,
        currentSubCategory: 0,
        keyword: ''
    },

    onLoad() {
        this.loadCategories()
        this.loadRecommendProducts()
    },

    loadCategories() {
        request.get('/shop/categories')
            .then((res) => {
                const allCategories = res.data
                // 一级分类
                const mainCategories = allCategories.filter(c => c.parent_id === 0)
                this.setData({ categories: mainCategories })

                if (mainCategories.length > 0) {
                    this.selectCategory({ currentTarget: { dataset: { id: mainCategories[0].id } } })
                }
            })
    },

    loadRecommendProducts() {
        request.get('/shop/recommend')
            .then((res) => {
                const products = res.data.map(p => ({
                    ...p,
                    cover_img: app.globalData.serverUrl + p.cover_img
                }))
                this.setData({ recommendProducts: products })
            })
    },

    selectCategory(e) {
        const categoryId = e.currentTarget.dataset.id
        this.setData({ currentCategory: categoryId, currentSubCategory: 0 })

        // 加载二级分类
        request.get('/shop/categories')
            .then((res) => {
                const subCategories = res.data.filter(c => c.parent_id === categoryId)
                this.setData({ subCategories })

                if (subCategories.length > 0) {
                    // 自动选中第一个二级分类
                    const firstSubId = subCategories[0].id
                    this.setData({ currentSubCategory: firstSubId })
                    this.loadProducts(firstSubId)
                } else {
                    // 无二级分类，加载一级分类商品
                    this.loadProducts(categoryId)
                }
            })
    },

    selectSubCategory(e) {
        const subCategoryId = e.currentTarget.dataset.id
        this.setData({ currentSubCategory: subCategoryId })
        this.loadProducts(subCategoryId)
    },

    loadProducts(categoryId) {
        request.get('/shop/products', { category_id: categoryId })
            .then((res) => {
                const products = res.data.map(p => ({
                    ...p,
                    cover_img: app.globalData.serverUrl + p.cover_img
                }))
                this.setData({ products })
            })
    },

    onSearchInput(e) {
        this.setData({ keyword: e.detail.value })
    },

    onSearch() {
        const keyword = this.data.keyword
        if (!keyword) return

        request.get('/shop/products', { keyword })
            .then((res) => {
                const products = res.data.map(p => ({
                    ...p,
                    cover_img: app.globalData.serverUrl + p.cover_img
                }))
                this.setData({ products })
            })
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
