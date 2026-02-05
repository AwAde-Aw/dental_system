// pages/profile/profile.js
Page({
    data: {
        hasUserInfo: false,
        userInfo: null,
        patients: [],
        showSwitchModal: false,
        currentPatientIndex: 0
    },

    onShow() {
        // 每次显示页面时检查登录状态
        const userInfo = wx.getStorageSync('userInfo')
        const patients = wx.getStorageSync('patients') || []
        const currentPatientIndex = wx.getStorageSync('currentPatientIndex') || 0
        if (userInfo) {
            this.setData({
                hasUserInfo: true,
                userInfo: userInfo,
                patients: patients,
                currentPatientIndex: currentPatientIndex
            })
        } else {
            this.setData({
                hasUserInfo: false,
                userInfo: null,
                patients: [],
                currentPatientIndex: 0
            })
        }
    },

    // 点击登录/注册区域
    goToLogin() {
        if (!this.data.hasUserInfo) {
            wx.navigateTo({
                url: '/pages/auth/auth',
            })
        }
    },

    goToPatientPage() {
        wx.navigateTo({
            url: '/pages/patient/patient',
        })
    },

    goToMyAppointment() {
        wx.navigateTo({
            url: '/pages/my-appointment/my-appointment',
        })
    },

    goToMyOrder(e) {
        const status = e.currentTarget.dataset.status
        let url = '/pages/my-orders/my-orders'
        if (status !== undefined) {
            url += '?status=' + status
        }
        wx.navigateTo({ url })
    },

    // 打开切换就诊人弹窗
    openSwitchModal() {
        this.setData({ showSwitchModal: true })
    },

    // 关闭弹窗
    closeSwitchModal() {
        this.setData({ showSwitchModal: false })
    },

    // 选择就诊人
    selectPatient(e) {
        const index = e.currentTarget.dataset.index
        this.setData({ currentPatientIndex: index })
        wx.setStorageSync('currentPatientIndex', index)
        wx.showToast({
            title: '已切换到 ' + this.data.patients[index].name,
            icon: 'success'
        })
        setTimeout(() => {
            this.closeSwitchModal()
        }, 1000)
    }
})
