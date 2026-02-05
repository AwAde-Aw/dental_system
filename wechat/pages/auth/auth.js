// pages/auth/auth.js
Page({
    goToUserInfo() {
        wx.navigateTo({
            url: '/pages/userinfo/userinfo',
        })
    },

    goBack() {
        wx.navigateBack()
    }
})
