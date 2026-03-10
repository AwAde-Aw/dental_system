const request = require('../../utils/request')

Page({
    data: {
        id: '',
        receiver_name: '',
        phone: '',
        province: '',
        city: '',
        district: '',
        detail: '',
        tag: '',
        is_default: false,
    },

    onLoad(options = {}) {
        const id = options.id || ''
        if (id) {
            this.setData({ id })
            wx.setNavigationBarTitle({ title: '编辑地址' })
            this.loadDetail(id)
        } else {
            wx.setNavigationBarTitle({ title: '新增地址' })
        }
    },

    loadDetail(id) {
        request.get('/address/detail', { id })
            .then((res) => {
                const item = res.data || {}
                this.setData({
                    id: item.id || '',
                    receiver_name: item.receiver_name || '',
                    phone: item.phone || '',
                    province: item.province || '',
                    city: item.city || '',
                    district: item.district || '',
                    detail: item.detail || '',
                    tag: item.tag || '',
                    is_default: !!item.is_default,
                })
            })
    },

    onInput(e) {
        const field = e.currentTarget.dataset.field
        if (!field) return
        this.setData({ [field]: e.detail.value })
    },

    onDefaultChange(e) {
        this.setData({ is_default: !!e.detail.value })
    },

    submit() {
        const payload = {
            receiver_name: (this.data.receiver_name || '').trim(),
            phone: (this.data.phone || '').trim(),
            province: (this.data.province || '').trim(),
            city: (this.data.city || '').trim(),
            district: (this.data.district || '').trim(),
            detail: (this.data.detail || '').trim(),
            tag: (this.data.tag || '').trim(),
            is_default: !!this.data.is_default,
        }

        if (!payload.receiver_name) {
            wx.showToast({ title: '请输入收货人', icon: 'none' })
            return
        }
        if (!payload.phone || payload.phone.length !== 11) {
            wx.showToast({ title: '请输入正确的手机号', icon: 'none' })
            return
        }
        if (!payload.detail) {
            wx.showToast({ title: '请输入详细地址', icon: 'none' })
            return
        }

        const id = this.data.id
        const url = id ? '/address/update' : '/address/create'
        const data = id ? { id, ...payload } : payload

        request.post(url, data)
            .then(() => {
                wx.showToast({ title: id ? '更新成功' : '创建成功', icon: 'success' })
                setTimeout(() => wx.navigateBack(), 300)
            })
    },
})
