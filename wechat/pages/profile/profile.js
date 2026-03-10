const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        hasUserInfo: false,
        userInfo: null,
        patients: [],
        showSwitchModal: false,
        currentPatientIndex: 0
    },

    onShow() {
        // 1. 检查用户登录信息
        const userInfo = wx.getStorageSync('userInfo')
        if (userInfo) {
            this.setData({
                hasUserInfo: true,
                userInfo: userInfo
            })
            // 2. 实时获取就诊人列表
            this.loadPatients()
        } else {
            this.setData({
                hasUserInfo: false,
                userInfo: null,
                patients: [],
                currentPatientIndex: 0
            })
        }
    },

    loadPatients() {
        request.get('/patient/list')
            .then(res => {
                const patients = res.data || []
                this.setData({ patients })

                // 更新缓存（可选，保持兼容）
                wx.setStorageSync('patients', patients)

                // 智能选择默认展示的就诊人
                // 优先选默认就诊人，否则选第一个
                let index = 0
                if (patients.length > 0) {
                    const defaultIndex = patients.findIndex(p => p.is_default)
                    if (defaultIndex !== -1) {
                        index = defaultIndex
                    }
                }

                // 如果之前有过手动选择（存了index），且范围合法，也可以保持
                // 但为了避免错位，这里简化为“总是显示默认就诊人”更稳妥
                // 或者我们可以存 selectedPatientId 而不是 index

                this.setData({ currentPatientIndex: index })
            })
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

    goToAddressManage() {
        if (!this.data.hasUserInfo) {
            wx.navigateTo({ url: '/pages/auth/auth' })
            return
        }
        wx.navigateTo({
            url: '/pages/address/address',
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
