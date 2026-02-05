const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        userInfo: {},
        patients: []
    },

    onLoad() {
        const userInfo = wx.getStorageSync('userInfo')
        if (userInfo) {
            this.setData({ userInfo })
        }
    },

    onShow() {
        this.loadPatients()
    },

    loadPatients() {
        request.get('/patient/list')
            .then((res) => {
                this.setData({ patients: res.data })
            })
    },

    deletePatient(e) {
        const id = e.currentTarget.dataset.id
        wx.showModal({
            title: '提示',
            content: '确定删除该就诊人吗？',
            success: (res) => {
                if (res.confirm) {
                    request.post('/patient/delete', { id })
                        .then(() => {
                            wx.showToast({ title: '删除成功', icon: 'success' })
                            this.loadPatients()
                        })
                }
            }
        })
    },

    setDefault(e) {
        const id = e.currentTarget.dataset.id
        request.post('/patient/set_default', { id })
            .then(() => {
                wx.showToast({ title: '设置成功', icon: 'success' })
                this.loadPatients()
            })
    },

    handleLogout() {
        wx.showModal({
            title: '提示',
            content: '确定要退出登录吗？',
            success: (res) => {
                if (res.confirm) {
                    wx.removeStorageSync('userInfo')
                    wx.removeStorageSync('token')
                    wx.navigateBack()
                }
            }
        })
    },

    createNew() {
        wx.navigateTo({ url: '/pages/patient-form/patient-form' })
    }
})
