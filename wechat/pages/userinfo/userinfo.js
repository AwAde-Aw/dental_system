const defaultAvatarUrl = 'https://mmbiz.qpic.cn/mmbiz/icTdbqWNOwNRna42FI242Lcia07jQodd2FJGIYQfG0LAJGFxM4FbnQP6yfMxBgJ0F3YRqJCJ1aPAK2dQagdusBZg/0'
const app = getApp()
const request = require('../../utils/request')

Page({
    data: {
        avatarUrl: defaultAvatarUrl,
        nickname: '',
        phone: ''
    },

    onChooseAvatar(e) {
        const { avatarUrl } = e.detail
        this.setData({ avatarUrl })
    },

    onNicknameInput(e) {
        this.setData({ nickname: e.detail.value })
    },

    onPhoneInput(e) {
        this.setData({ phone: e.detail.value })
    },

    onSubmit() {
        const { nickname, phone, avatarUrl } = this.data

        if (!nickname) {
            wx.showToast({ title: '请输入昵称', icon: 'none' })
            return
        }
        if (!phone || phone.length !== 11) {
            wx.showToast({ title: '请输入正确的手机号', icon: 'none' })
            return
        }

        wx.showLoading({ title: '登录中...' })

        wx.login({
            success: (res) => {
                if (res.code) {
                    request.post('/user/login', {
                        code: res.code,
                        userInfo: {
                            nickName: nickname,
                            avatarUrl: avatarUrl,
                            phone: phone
                        }
                    })
                        .then((result) => {
                            wx.hideLoading()
                            const userData = result.data
                            wx.setStorageSync('token', userData.token)
                            if (userData.openid) {
                                wx.setStorageSync('openid', userData.openid)
                            }
                            wx.setStorageSync('userInfo', {
                                userId: userData.user_id,
                                nickName: nickname,
                                avatarUrl: avatarUrl,
                                phone: phone
                            })

                            wx.showToast({ title: '登录成功', icon: 'success' })
                            setTimeout(() => {
                                wx.navigateBack({ delta: 2 })
                            }, 1500)
                        })
                        .catch(() => {
                            wx.hideLoading()
                        })
                }
            }
        })
    },

    onSkip() {
        wx.navigateBack()
    }
})
