const request = require('../../utils/request')

Page({
    data: {
        addresses: [],
    },

    onShow() {
        this.loadAddresses()
    },

    loadAddresses() {
        request.get('/address/list')
            .then((res) => {
                this.setData({
                    addresses: res.data || []
                })
            })
    },

    createAddress() {
        wx.navigateTo({ url: '/pages/address-form/address-form' })
    },

    editAddress(e) {
        const id = e.currentTarget.dataset.id
        wx.navigateTo({ url: `/pages/address-form/address-form?id=${id}` })
    },

    setDefault(e) {
        const id = e.currentTarget.dataset.id
        request.post('/address/set_default', { id })
            .then(() => {
                wx.showToast({ title: '已设为默认', icon: 'success' })
                this.loadAddresses()
            })
    },

    deleteAddress(e) {
        const id = e.currentTarget.dataset.id
        wx.showModal({
            title: '提示',
            content: '确定删除该地址吗？',
            success: (res) => {
                if (!res.confirm) return
                request.post('/address/delete', { id })
                    .then(() => {
                        wx.showToast({ title: '删除成功', icon: 'success' })
                        this.loadAddresses()
                    })
            }
        })
    },
})
