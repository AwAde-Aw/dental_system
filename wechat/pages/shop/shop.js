const app = getApp()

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
        wx.request({
            url: app.globalData.baseUrl + '/shop/categories',
            success: (res) => {
                if (res.data.code === 200) {
                    const allCategories = res.data.data
                    // 一级分类
                    const mainCategories = allCategories.filter(c => c.parent_id === 0)
                    this.setData({ categories: mainCategories })

                    if (mainCategories.length > 0) {
                        this.selectCategory({ currentTarget: { dataset: { id: mainCategories[0].id } } })
                    }
                }
            }
        })
    },

    loadRecommendProducts() {
        wx.request({
            url: app.globalData.baseUrl + '/shop/recommend',
            success: (res) => {
                if (res.data.code === 200) {
                    const products = res.data.data.map(p => ({
                        ...p,
                        cover_img: app.globalData.serverUrl + p.cover_img
                    }))
                    this.setData({ recommendProducts: products })
                }
            }
        })
    },

    selectCategory(e) {
        const categoryId = e.currentTarget.dataset.id
        this.setData({ currentCategory: categoryId, currentSubCategory: 0 })

        // 加载二级分类
        wx.request({
            url: app.globalData.baseUrl + '/shop/categories',
            success: (res) => {
                if (res.data.code === 200) {
                    const subCategories = res.data.data.filter(c => c.parent_id === categoryId)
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
                }
            }
        })
    },

    selectSubCategory(e) {
        const subCategoryId = e.currentTarget.dataset.id
        this.setData({ currentSubCategory: subCategoryId })
        this.loadProducts(subCategoryId)
    },

    loadProducts(categoryId) {
        wx.request({
            url: app.globalData.baseUrl + '/shop/products',
            data: { category_id: categoryId },
            success: (res) => {
                if (res.data.code === 200) {
                    const products = res.data.data.map(p => ({
                        ...p,
                        cover_img: app.globalData.serverUrl + p.cover_img
                    }))
                    this.setData({ products })
                }
            }
        })
    },

    onSearchInput(e) {
        this.setData({ keyword: e.detail.value })
    },

    onSearch() {
        const keyword = this.data.keyword
        if (!keyword) return

        wx.request({
            url: app.globalData.baseUrl + '/shop/products',
            data: { keyword },
            success: (res) => {
                if (res.data.code === 200) {
                    const products = res.data.data.map(p => ({
                        ...p,
                        cover_img: app.globalData.serverUrl + p.cover_img
                    }))
                    this.setData({ products })
                }
            }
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

        wx.request({
            url: app.globalData.baseUrl + '/shop/cart/add',
            method: 'POST',
            data: { openid, product_id: productId, quantity: 1 },
            success: (res) => {
                if (res.data.code === 200) {
                    wx.showToast({ title: '已加入购物车', icon: 'success' })
                } else {
                    wx.showToast({ title: res.data.message, icon: 'none' })
                }
            }
        })
    }
})
