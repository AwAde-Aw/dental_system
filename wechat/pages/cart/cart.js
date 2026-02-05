const app = getApp()

Page({
    data: {
        cartItems: [],
        allChecked: false,
        totalPrice: 0,
        selectedCount: 0
    },

    onShow() {
        this.loadCart()
    },

    loadCart() {
        const openid = wx.getStorageSync('openid')
        if (!openid) {
            wx.showToast({ title: '请先登录', icon: 'none' })
            return
        }

        wx.request({
            url: app.globalData.baseUrl + '/shop/cart/list',
            data: { openid },
            success: (res) => {
                if (res.data.code === 200) {
                    const cartItems = res.data.data.map(item => ({
                        ...item,
                        cover_img: app.globalData.serverUrl + item.cover_img,
                        checked: true
                    }))
                    this.setData({ cartItems })
                    this.updateTotal()
                }
            }
        })
    },

    toggleItem(e) {
        const index = e.currentTarget.dataset.index
        const key = `cartItems[${index}].checked`
        this.setData({ [key]: !this.data.cartItems[index].checked })
        this.updateTotal()
    },

    toggleAll() {
        const allChecked = !this.data.allChecked
        const cartItems = this.data.cartItems.map(item => ({ ...item, checked: allChecked }))
        this.setData({ cartItems, allChecked })
        this.updateTotal()
    },

    updateTotal() {
        const { cartItems } = this.data
        let totalPrice = 0
        let selectedCount = 0
        let allChecked = cartItems.length > 0

        cartItems.forEach(item => {
            if (item.checked) {
                totalPrice += item.price * item.quantity
                selectedCount++
            } else {
                allChecked = false
            }
        })

        this.setData({
            totalPrice: totalPrice.toFixed(2),
            selectedCount,
            allChecked
        })
    },

    changeQuantity(e) {
        const { index, delta } = e.currentTarget.dataset
        const item = this.data.cartItems[index]
        const newQty = item.quantity + parseInt(delta)

        if (newQty < 1) return
        if (newQty > item.stock) {
            wx.showToast({ title: '库存不足', icon: 'none' })
            return
        }

        wx.request({
            url: app.globalData.baseUrl + '/shop/cart/update',
            method: 'POST',
            data: { cart_id: item.id, quantity: newQty },
            success: (res) => {
                if (res.data.code === 200) {
                    const key = `cartItems[${index}].quantity`
                    this.setData({ [key]: newQty })
                    this.updateTotal()
                }
            }
        })
    },

    deleteItem(e) {
        const index = e.currentTarget.dataset.index
        const item = this.data.cartItems[index]

        wx.showModal({
            title: '提示',
            content: '确定删除该商品吗？',
            success: (res) => {
                if (res.confirm) {
                    wx.request({
                        url: app.globalData.baseUrl + '/shop/cart/remove',
                        method: 'POST',
                        data: { cart_id: item.id },
                        success: () => {
                            this.loadCart()
                        }
                    })
                }
            }
        })
    },

    goToShop() {
        wx.switchTab({ url: '/pages/shop/shop' })
    },

    goToCheckout() {
        const selectedItems = this.data.cartItems.filter(item => item.checked)
        if (selectedItems.length === 0) return

        const cartIds = selectedItems.map(item => item.id).join(',')
        wx.navigateTo({ url: '/pages/order-confirm/order-confirm?cart_ids=' + cartIds })
    }
})
